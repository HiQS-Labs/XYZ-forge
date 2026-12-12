from __future__ import annotations

import json
import hashlib
import re
import shutil
import sqlite3
import tempfile
import time
from datetime import datetime
from dataclasses import replace
from pathlib import Path
from typing import Any, Callable, Sequence
from urllib.parse import urlsplit
from utils.py.releases_cycle import read_work_status

from .contract import (
    MAX_RECORDS,
    ConnectorConfig,
    bounded_text,
    deadline_guard,
    empty_batch,
    parse_time,
    repo_key,
    repo_name,
    safe_path,
    utc_now,
)

Connector = Callable[[ConnectorConfig, float], dict[str, Any]]


def canonical_github_key(stored_name: Any, html_url: Any = None) -> str | None:
    """Prefer GitHub's item URL when a cached repo slug predates a rename."""
    if isinstance(html_url, str):
        parts = [part for part in urlsplit(html_url).path.split("/") if part]
        if len(parts) >= 2:
            key = repo_key("/".join(parts[:2]))
            if key:
                return key
    return repo_key(stored_name)


def native_item_identity(row: dict[str, Any]) -> bool:
    """An item URL cannot lend a foreign repository, type or number to this row."""
    try:
        url = urlsplit(str(row.get("html_url") or ""))
        path = url.path.strip("/").split("/")
        kind = "pull" if row.get("item_type") == "pull_request" else "issues"
        return (url.scheme == "https" and url.netloc.lower() == "github.com"
                and not url.query and not url.fragment and len(path) == 4
                and path[2] == kind and path[3] == str(row.get("number"))
                and repo_key("/".join(path[:2])) == repo_key(row.get("repo_full_name"))
                and str(repo_key(row.get("repo_full_name"))).startswith("github.com/"))
    except ValueError:
        return False


def read_xyz_work(config: ConnectorConfig, deadline: float) -> dict[str, Any]:
    batch = empty_batch("xyz_work", ("established_work",), "unavailable")
    roots = sorted(set(root.expanduser().resolve() for root in config.xyz_roots))
    sources = []
    window = min(deadline, time.monotonic() + 2)
    for root in roots[:4]:
        root_id = hashlib.sha256(str(root).encode()).hexdigest()[:16]
        at = utc_now()
        report = read_work_status(Path(__file__).resolve().parents[2], root, window, at)
        source = {"id": root_id, "read_at": at, "generation": report.get("generation"),
                  "schema_version": report.get("schema_version"),
                  "supported": report.get("status_label_supported") is True,
                  "error": report.get("error_code"), "excluded_rows": 0}
        sources.append(source)
        if not report.get("schema_ready"):
            continue
        ordered = sorted(report["issues"], key=lambda row: not (isinstance(row, dict) and row.get("status_label") == "in-progress" and row.get("recent_start")))
        for row in ordered[:2000]:
            if not isinstance(row, dict):
                source["excluded_rows"] += 1
                continue
            key, number = repo_key(row.get("repo")), row.get("number")
            if not key or not key.startswith("github.com/") or type(number) is not int or number <= 0:
                source["excluded_rows"] += 1
                continue
            start = row.get("recent_start")
            start = {name: start.get(name) for name in ("at", "event", "freshness")} if isinstance(start, dict) else None
            lifecycle = row.get("latest_lifecycle")
            lifecycle = {name: lifecycle.get(name) for name in ("at", "event")} if isinstance(lifecycle, dict) else None
            evidence = {**source, "status_label": row.get("status_label"),
                        "supported": row.get("status_label_supported") is True,
                        "start": start, "lifecycle": lifecycle}
            evidence.pop("excluded_rows")  # Root diagnostic, not order-dependent issue evidence.
            if row.get("identity_valid") is not True:
                # The helper owns this identity, but this row cannot establish work.
                # Preserve a per-issue gap; unrelated qualified rows stay usable.
                evidence.update(error="unqualified-ledger-row", status_label=None,
                                start=None, lifecycle=None)
            batch["issues"].append({"repo_id": key, "number": number,
                                    "work_evidence": [evidence], "source_ref": "xyz_work"})
            batch["repos"].append({"id": key, "source_refs": ["xyz_work"]})
        if len(report["issues"]) > 2000:
            source["error"] = "issue-cap"
    grouped = {}
    for row in batch["issues"]:
        key = (row["repo_id"], row["number"])
        if key not in grouped:
            grouped[key] = {**row, "work_evidence": []}
        grouped[key]["work_evidence"].extend(row["work_evidence"])
    batch["issues"] = sorted(grouped.values(), key=lambda row: (not any(e["status_label"] == "in-progress" and e["start"] for e in row["work_evidence"]), row["repo_id"], row["number"]))[:2000]
    incomplete = (len(roots) > 4 or len(grouped) > 2000 or not sources
                  or any(s["error"] or not s["supported"] for s in sources))
    finalized = {s["id"]: s for s in sources}
    for row in batch["issues"]:
        for evidence in row["work_evidence"]:
            evidence["root_error"] = finalized[evidence["id"]]["error"]
            evidence["error"] = evidence.get("error") or evidence["root_error"]
            evidence["roots_complete"] = not incomplete
    batch["repos"] = [{"id": key, "source_refs": ["xyz_work"]} for key in sorted({row["repo_id"] for row in batch["issues"]})]
    batch["source"].update({"availability": "ok" if any(s["supported"] and not s["error"] for s in sources) else "unavailable",
                            "coverage": "partial", "observed_through": None,
                            "roots": sources, "error": "issue-cap" if len(grouped) > 2000 else "root-cap" if len(roots) > 4 else
                            "source-unavailable-or-unsupported" if not sources or any(s["error"] or not s["supported"] for s in sources) else None})
    return batch


def work_references(text: str, repo: str | None = None) -> dict[str, list[int]]:
    """Keep issue and PR intent separate; qualified URLs must match this repo."""
    refs: dict[str, list[int]] = {"issues": [], "prs": []}
    pattern = r"https?://[^\s<>]+|(?:(?P<kind>PR|pull\s+request)\s*#?|(GH-|#|\bissue\s+))(?P<number>\d+)\b"
    for match in re.finditer(pattern, text, re.I):
        if match.group("number"):
            kind = "prs" if match.group("kind") else "issues"
            number = int(match.group("number"))
        else:
            try:
                url = urlsplit(match.group().rstrip(').,]'))
            except ValueError:
                continue
            parts = url.path.strip('/').split('/')
            if url.hostname != "github.com" or len(parts) < 4 or parts[2] not in {"issues", "pull"} or not parts[3].isdigit():
                continue
            target = repo_key('/'.join(parts[:2]))
            if repo and target != repo and not (repo.startswith('local/') and target.rsplit('/', 1)[-1] == repo.rsplit('/', 1)[-1]):
                continue
            kind, number = ("prs" if parts[2] == "pull" else "issues"), int(parts[3])
        if number > 0 and number not in refs[kind]:
            refs[kind].append(number)
    return refs


def issue_numbers(text: str, repo: str | None = None) -> list[int]:
    return work_references(text, repo)["issues"]


def _available(batch: dict[str, Any], observed: str | None, coverage: str = "partial") -> dict[str, Any]:
    batch["source"].update({"availability": "ok", "coverage": coverage, "observed_through": observed, "error": None})
    return batch


_TEMP_CHECKOUT_PREFIXES = ("/tmp/", "/private/tmp/", "/var/folders/", "/private/var/folders/")
_TEMP_CHECKOUT_MARKERS = ("/antigravity-tmp/", "/temp/")
_EPHEMERAL_REPO_RE = re.compile(r"^(?:rtl-wt\.|consult-wt-)", re.I)
_T3_WORKTREE_RE = re.compile(r"/\.t3/worktrees/([^/]+)/")


def _clio_repo_raw(row: dict[str, Any]) -> str | None:
    checkout = str(row.get("checkout") or "").strip()
    if checkout and (
        any(checkout.startswith(prefix) for prefix in _TEMP_CHECKOUT_PREFIXES)
        or any(marker in checkout for marker in _TEMP_CHECKOUT_MARKERS)
    ):
        return None
    slug = str(row.get("repo_slug") or "").strip()
    if slug:
        return slug
    if checkout:
        wt_match = _T3_WORKTREE_RE.search(checkout)
        if wt_match:
            return wt_match.group(1)
    raw = str(row.get("repo") or "").strip()
    if not raw or _EPHEMERAL_REPO_RE.match(raw):
        return None
    return raw


def read_clio(config: ConnectorConfig, deadline: float) -> dict[str, Any]:
    caps = ("agent_intent", "repo_attention")
    batch = empty_batch("clio", caps, "unavailable")
    if not config.clio_jsonl:
        return batch
    path = safe_path(config.clio_jsonl)
    if path.is_dir():
        files = sorted(path.glob("*/clio.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)[:20]
        if not files:
            raise FileNotFoundError("no clio.jsonl files found")
        sources = [safe_path(candidate, path) for candidate in files]
    else:
        sources = [path]
    newest: str | None = None
    repos: dict[str, dict[str, Any]] = {}
    lanes: dict[tuple[str, str], dict[str, Any]] = {}
    rows: list[str] = []
    per_file = max(250, MAX_RECORDS // max(1, len(sources)))
    for src in sources:
        deadline_guard(deadline)
        rows.extend(bounded_text(src).splitlines()[-per_file:])
    parsed = []
    for line in rows[-MAX_RECORDS:]:
        deadline_guard(deadline)
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(row, dict) and parse_time(row.get("timestamp")):
            parsed.append(row)
    for row in sorted(parsed, key=lambda row: datetime.fromisoformat(parse_time(row["timestamp"]).replace("Z", "+00:00")).timestamp()):
        deadline_guard(deadline)
        occurred = parse_time(row.get("timestamp"))
        raw_repo = _clio_repo_raw(row)
        key = repo_key(raw_repo)
        prompt_full = " ".join(str(row.get("prompt") or "").split())
        prompt = prompt_full[:240]
        if not occurred or not key or not prompt_full:
            continue
        newest = max(newest or occurred, occurred)
        repos.setdefault(key, {"id": key, "name": repo_name(key), "aliases": [str(raw_repo)], "source_refs": ["clio"]})
        refs = work_references(prompt_full, key)
        referenced_issues = refs["issues"]
        session = str(row.get("session_id") or row.get("id") or occurred)
        lane_key = (key, session)
        prior = lanes.get(lane_key, {})
        if prior:
            latest = datetime.fromisoformat(occurred.replace("Z", "+00:00")).timestamp()
            previous = datetime.fromisoformat(prior["last_prompt_at"].replace("Z", "+00:00")).timestamp()
            if (latest - previous) > 7200:
                prior = {}
        has_reference = bool(referenced_issues or refs["prs"])
        lane = {
            "id": f"clio:{key}:{session}",
            "repo_id": key, "issue": referenced_issues[0] if referenced_issues else None,
            "issues": referenced_issues if has_reference else prior.get("issues", []),
            "prs": refs["prs"] if has_reference else prior.get("prs", []),
            "agent": row.get("agent") or prior.get("agent") or "Agent", "session_id": row.get("session_id"),
            "branch": row.get("branch") or prior.get("branch"), "device": row.get("machine") or prior.get("device"),
            "task": prompt, "prompt_text": prompt_full[:800], "last_prompt_at": occurred, "last_progress_at": None,
            "confidence": "inferred", "source_ref": "clio",
            "issue_context_at": occurred if has_reference else prior.get("issue_context_at"),
        }
        lane["issue"] = next(iter(lane["issues"]), None)
        lanes[lane_key] = lane
    batch["repos"] = list(repos.values())
    batch["lanes"] = list(lanes.values())
    return _available(batch, newest, "partial")


def read_git_pulse(config: ConnectorConfig, deadline: float) -> dict[str, Any]:
    caps = ("commits", "device_coverage")
    batch = empty_batch("git_pulse", caps, "unavailable")
    if not config.git_pulse_dir:
        return batch
    root = safe_path(config.git_pulse_dir)
    files = sorted(root.glob("pulse-*.md"), key=lambda p: p.stat().st_mtime, reverse=True)[:50]
    repos: dict[str, dict[str, Any]] = {}
    newest: str | None = None
    for path in files:
        path = safe_path(path, root)
        for line in bounded_text(path).splitlines()[-MAX_RECORDS:]:
            deadline_guard(deadline)
            fields = line.strip().strip("`|").split("\t")
            if len(fields) != 6 or not fields[0].isdigit():
                continue
            epoch, timestamp, raw_repo, branch, sha, subject = fields
            occurred = parse_time(timestamp) or parse_time(epoch)
            key = repo_key(raw_repo)
            if not occurred or not key:
                continue
            newest = max(newest or occurred, occurred)
            repos.setdefault(key, {"id": key, "name": repo_name(key), "aliases": [raw_repo], "source_refs": ["git_pulse"]})
            batch["events"].append({
                "id": f"pulse:{path.name}:{epoch}:{sha}", "repo_id": key,
                "kind": "commit", "summary": subject[:240], "issues": issue_numbers(subject, key), "occurred_at": occurred,
                "observed_at": datetime_from_mtime(path), "sha": sha, "branch": branch,
                "source_ref": "git_pulse", "confidence": "attested",
            })
    batch["repos"] = list(repos.values())
    return _available(batch, newest, "partial")


def datetime_from_mtime(path: Path) -> str:
    from datetime import datetime, timezone
    return datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat().replace("+00:00", "Z")


def _sqlite_rows(conn: sqlite3.Connection, sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    conn.row_factory = sqlite3.Row
    return [dict(row) for row in conn.execute(sql, params).fetchall()]


def _connect_uri(uri: str, factory: type[sqlite3.Connection] = sqlite3.Connection) -> sqlite3.Connection:
    """The one place this module opens a SQLite file; callers pick the URI (mode=ro, immutable, snapshot copy)."""
    return sqlite3.connect(uri, uri=True, timeout=1, factory=factory)


def _arm_connection(conn: sqlite3.Connection, deadline: float, busy_ms: int) -> None:
    """Query-only, deadline-bound connection settings shared by every SQLite reader."""
    conn.execute("PRAGMA query_only=ON")
    remaining = max(0, int((deadline - time.monotonic()) * 1000))
    conn.execute(f"PRAGMA busy_timeout={min(busy_ms, remaining)}")
    conn.set_progress_handler(lambda: int(time.monotonic() >= deadline), 1000)
    deadline_guard(deadline)


class _SnapshotConnection(sqlite3.Connection):
    """Connection over a private copy; closing it removes the copy."""

    snapshot_dir: Path | None = None

    def close(self) -> None:
        try:
            super().close()
        finally:
            directory, self.snapshot_dir = self.snapshot_dir, None
            if directory is not None:
                shutil.rmtree(directory, ignore_errors=True)


def _wal_salt(path: Path) -> bytes:
    with path.open("rb") as handle:
        return handle.read(24)[16:24]


def _file_sig(path: Path) -> tuple[int, int] | None:
    try:
        stat = path.stat()
    except FileNotFoundError:
        return None
    return stat.st_size, stat.st_mtime_ns


def _open_sqlite_without_writes(path: Path, deadline: float) -> sqlite3.Connection:
    """Open a SQLite file another process owns without creating or touching any file beside it.

    `mode=ro` still lets SQLite create a missing `-shm`, so a live WAL database is read from a private
    copy of the main file and WAL instead. A database with no WAL, shared-memory or journal sidecar is
    quiescent and is opened `immutable=1`, which takes no locks and writes nothing.
    """
    resolved = path.resolve(strict=True)
    wal, shm, journal = (resolved.with_name(f"{resolved.name}{suffix}") for suffix in ("-wal", "-shm", "-journal"))
    wal_live = wal.exists() and wal.stat().st_size > 0
    if not (wal_live or shm.exists() or journal.exists()):
        conn = _connect_uri(f"{resolved.as_uri()}?mode=ro&immutable=1")
        try:
            _arm_connection(conn, deadline, 1000)
            return conn
        except BaseException:
            conn.set_progress_handler(None, 0)
            conn.close()
            raise

    directory = Path(tempfile.mkdtemp(prefix="flightdeck-snapshot-"))
    try:
        target = directory / resolved.name
        for _ in range(4):
            deadline_guard(deadline)
            main_before, wal_before = _file_sig(resolved), _file_sig(wal)
            salt_before = _wal_salt(wal) if wal_before else b""
            shutil.copyfile(resolved, target)
            if wal_before:
                shutil.copyfile(wal, directory / wal.name)
            # A checkpoint rewrites the main file or restarts the WAL (new salt); a plain append does not,
            # and SQLite ignores a torn trailing frame, so only those two signals void the copy.
            if _file_sig(resolved) == main_before and (not wal_before or _wal_salt(wal) == salt_before):
                break
        else:
            raise sqlite3.OperationalError("source changed while snapshotting")
        conn = _connect_uri(f"{target.as_uri()}?mode=ro", _SnapshotConnection)
        conn.snapshot_dir = directory
        try:
            _arm_connection(conn, deadline, 1000)
            return conn
        except BaseException:
            conn.set_progress_handler(None, 0)
            conn.close()
            raise
    except BaseException:
        shutil.rmtree(directory, ignore_errors=True)
        raise


def read_rebalance(config: ConnectorConfig, deadline: float) -> dict[str, Any]:
    caps = ("projects", "issues", "pull_requests", "checks", "next_actions", "commits")
    batch = empty_batch("rebalance", caps, "unavailable")
    if not config.rebalance_db:
        return batch
    path = safe_path(config.rebalance_db)
    conn = _connect_uri(f"{path.resolve().as_uri()}?mode=ro")
    try:
        _arm_connection(conn, deadline, 250)
        repos: dict[str, dict[str, Any]] = {}
        project_keys: dict[str, list[str]] = {}
        for row in _sqlite_rows(conn, "SELECT name, status, summary, repos_json FROM project_registry LIMIT 100"):
            try:
                aliases = json.loads(row.get("repos_json") or "[]")
            except json.JSONDecodeError:
                aliases = []
            for alias in aliases if isinstance(aliases, list) else []:
                raw = alias.get("repo") if isinstance(alias, dict) else alias
                key = repo_key(raw)
                if key:
                    repo_aliases = [str(raw)]
                    basename = key.rsplit("/", 1)[-1]
                    if basename and basename not in repo_aliases:
                        repo_aliases.append(basename)
                    repos.setdefault(key, {"id": key, "name": row["name"] or repo_name(key), "summary": row.get("summary"), "aliases": repo_aliases, "source_refs": ["rebalance"]})
                    project_keys.setdefault(str(row["name"]), []).append(key)
        action_rows = _sqlite_rows(conn, "SELECT computed_at,payload_json FROM ranked_next_actions ORDER BY computed_at DESC LIMIT 1")
        if action_rows:
            try:
                ranked = json.loads(action_rows[0]["payload_json"]).get("ranked", [])
            except (json.JSONDecodeError, AttributeError):
                ranked = []
            for action in ranked[:100] if isinstance(ranked, list) else []:
                keys = project_keys.get(str(action.get("project")), [])
                if len(keys) == 1:
                    repos[keys[0]].setdefault("next_actions", []).append({
                        "title": str(action.get("title") or "")[:240], "why": str(action.get("why") or "")[:240],
                        "person": action.get("person"), "computed_at": action_rows[0]["computed_at"], "source_ref": "rebalance",
                    })
        link_rows = _sqlite_rows(conn, """
            SELECT repo_full_name,source_number,target_number,link_kind
              FROM github_links
             WHERE source_type='pull_request' AND target_type='issue'
             ORDER BY CASE link_kind WHEN 'closes' THEN 0 ELSE 1 END, target_number
             LIMIT 5000
        """)
        pr_issues: dict[tuple[str, int], list[int]] = {}
        for link in link_rows:
            key = repo_key(link["repo_full_name"])
            if key and link["link_kind"] == "closes":
                pr_issues.setdefault((key, int(link["source_number"])), []).append(int(link["target_number"]))
        columns = {row[1] for row in conn.execute("PRAGMA table_info(github_items)")}
        optional = "," + ",".join(name if name in columns else f"NULL AS {name}" for name in ("labels_json", "state_reason"))
        select = """
            SELECT repo_full_name,item_type,number,title,state,is_draft,is_merged,head_sha,
                   mergeable_state,review_decision,check_status,html_url,updated_at,fetched_at
        """ + optional + " FROM github_items "
        established = []
        keys = config.established_issues[:2000]
        for offset in range(0, len(keys), 200):
            deadline_guard(deadline)
            chunk = keys[offset:offset + 200]
            predicates = " OR ".join("(lower(repo_full_name)=? AND number=?)" for _ in chunk)
            params = tuple(value for repo, number in chunk for value in (repo.removeprefix("github.com/"), number))
            established.extend(_sqlite_rows(conn, select + f" WHERE item_type='issue' AND ({predicates}) LIMIT 2000", params))
        items = established + _sqlite_rows(conn, select + """
             WHERE item_type='issue' OR state='open'
             ORDER BY COALESCE(updated_at,fetched_at) DESC LIMIT 2000
        """)
        deadline_guard(deadline)
        wanted = set(keys)
        # Exact lookup can return case-variant duplicate cache rows. Keep the
        # newest observation, while retaining quiet established work before caps.
        def observed(row):
            try:
                parsed = datetime.fromisoformat((row.get("fetched_at") or "").replace("Z", "+00:00"))
                return parsed.timestamp() if parsed.tzinfo else float("-inf")
            except (ValueError, TypeError, OverflowError):
                return float("-inf")
        items.sort(key=observed, reverse=True)
        items.sort(key=lambda row: (repo_key(row["repo_full_name"]), row["number"]) not in wanted)
        latest = {}
        conflicting = set()
        for row in items:
            identity = (repo_key(row["repo_full_name"]), row["item_type"], row["number"])
            signature = (row["state"], row.get("labels_json"), row.get("state_reason"), native_item_identity(row))
            prior = latest.setdefault(identity, (observed(row), signature))
            if observed(row) == prior[0] and signature != prior[1]:
                conflicting.add(identity)
        seen = set()
        for row in items:
            deadline_guard(deadline)
            key = repo_key(row["repo_full_name"])
            if not key:
                continue
            identity = (key, row["item_type"], row["number"])
            if identity in seen:
                continue
            seen.add(identity)
            repo = repos.setdefault(key, {"id": key, "name": repo_name(key), "aliases": [], "source_refs": ["rebalance"]})
            if row["repo_full_name"] not in repo["aliases"]:
                repo["aliases"].append(row["repo_full_name"])
            target = batch["prs"] if row["item_type"] == "pull_request" else batch["issues"]
            normalized = {"repo_id": key, "number": row["number"], "title": row["title"], "state": row["state"], "updated_at": row["updated_at"], "fetched_at": row["fetched_at"], "url": row["html_url"], "source_ref": "rebalance"}
            try:
                labels = json.loads(row["labels_json"]) if row["labels_json"] is not None else None
            except (ValueError, TypeError):
                labels = None
            normalized.update({"labels": labels if isinstance(labels, list) and all(isinstance(label, str) for label in labels) else None,
                               "native_conflict": identity in conflicting,
                               "state_reason": row["state_reason"], "native_identity_valid": native_item_identity(row),
                               "native_max_age_seconds": config.native_max_age_seconds})
            if row["item_type"] == "pull_request":
                normalized.update({k: row[k] for k in ("is_draft", "is_merged", "head_sha", "mergeable_state", "review_decision", "check_status")})
                title_issues = issue_numbers(row["title"] or "", key)
                closing_issues = pr_issues.get((repo_key(row["repo_full_name"]), int(row["number"])), [])
                normalized["issues"] = closing_issues or title_issues
                normalized["issue"] = next(iter(normalized["issues"]), None)
                normalized["issue_basis"] = "Cached closing link" if closing_issues else "PR title (inferred)"
            target.append(normalized)
        for row in _sqlite_rows(conn, "SELECT repo_full_name,sha,message,committed_at,html_url FROM github_direct_commits ORDER BY committed_at DESC LIMIT 2000"):
            key = canonical_github_key(row["repo_full_name"], row["html_url"])
            occurred = parse_time(row["committed_at"])
            if key and occurred:
                repo = repos.setdefault(key, {"id": key, "name": repo_name(key), "aliases": [], "source_refs": ["rebalance"]})
                if row["repo_full_name"] not in repo["aliases"]:
                    repo["aliases"].append(row["repo_full_name"])
                batch["events"].append({"id": f"rebalance:{key}:{row['sha']}", "repo_id": key, "kind": "commit", "summary": row["message"] or "Commit", "issues": issue_numbers((row["message"] or "").split("\n", 1)[0], key), "occurred_at": occurred, "observed_at": occurred, "sha": row["sha"], "url": row["html_url"], "source_ref": "rebalance", "confidence": "attested"})
        batch["repos"] = list(repos.values())
        observed = max((str(item.get("fetched_at") or "") for item in items), default=None) or utc_now()
        return _available(batch, observed, "partial")
    finally:
        conn.set_progress_handler(None, 0)
        conn.close()


def _read_json_source(connector_id: str, path: Path | None, capabilities: tuple[str, ...], deadline: float) -> dict[str, Any]:
    batch = empty_batch(connector_id, capabilities, "unavailable")
    if not path:
        return batch
    resolved = safe_path(path)
    deadline_guard(deadline)
    payload = json.loads(bounded_text(resolved))
    if not isinstance(payload, dict) or int(payload.get("schema_version", 0)) != 1:
        raise ValueError("unsupported or missing schema_version")
    truncated = False
    for field in ("repos", "checkouts", "issues", "prs", "lanes", "events"):
        value = payload.get(field, [])
        if not isinstance(value, list):
            raise ValueError(f"{field} must be a list")
        truncated = truncated or len(value) > MAX_RECORDS
        for item in value[:MAX_RECORDS]:
            if not isinstance(item, dict):
                raise ValueError(f"{field} record must be an object")
            identity = "id" if field == "repos" else "repo_id"
            if not isinstance(item.get(identity), str) or not item[identity]:
                raise ValueError(f"{field} record needs {identity}")
            for key, part in item.items():
                if key in {"aliases", "source_refs"}:
                    valid = isinstance(part, list) and all(isinstance(v, str) for v in part)
                elif key in {"issues", "prs"}:
                    valid = isinstance(part, list) and all(type(v) is int for v in part)
                elif key == "next_actions":
                    valid = isinstance(part, list) and all(isinstance(v, dict) and all(not isinstance(x, (dict, list)) for x in v.values()) for v in part)
                else:
                    valid = not isinstance(part, (dict, list))
                if not valid:
                    raise ValueError(f"invalid {field}.{key}")
        batch[field] = value[:MAX_RECORDS]
    observed = parse_time(payload.get("observed_through") or payload.get("generated_at"))
    return _available(batch, observed, "partial" if truncated else str(payload.get("coverage") or "partial"))


def read_topology(config: ConnectorConfig, deadline: float) -> dict[str, Any]:
    return _read_json_source("topology", config.topology_json, ("checkouts",), deadline)


def read_continuity(config: ConnectorConfig, deadline: float) -> dict[str, Any]:
    return _read_json_source("continuity", config.continuity_json, ("milestones", "handoffs"), deadline)


def _chunked_rows(
    conn: sqlite3.Connection,
    sql_template: str,
    values: list[str],
    deadline: float,
    chunk_size: int = 200,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for offset in range(0, len(values), chunk_size):
        deadline_guard(deadline)
        chunk = values[offset:offset + chunk_size]
        placeholders = ",".join("?" for _ in chunk)
        rows.extend(_sqlite_rows(conn, sql_template.format(placeholders=placeholders), tuple(chunk)))
    return rows


def _json_dict(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, str) or not raw:
        return {}
    try:
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, dict) else {}
    except json.JSONDecodeError:
        return {}


def _clean_text(value: Any, limit: int) -> str:
    return " ".join(str(value or "").split())[:limit]


def _format_native_ref(payload: dict[str, Any], session_id: Any) -> str | None:
    ref = payload.get("nativeThreadRef")
    if isinstance(ref, dict):
        native_id = str(ref.get("nativeId") or "").strip()
        driver = str(ref.get("driver") or "").strip()
        if native_id:
            return (f"{driver} · {native_id}" if driver else native_id)[:160]
    elif isinstance(ref, str) and ref.strip():
        return ref.strip()[:160]
    if isinstance(session_id, str) and session_id.strip():
        return session_id.strip()[:160]
    return None


def read_t3_code(config: ConnectorConfig, deadline: float) -> dict[str, Any]:
    caps = ("agent_intent", "repo_attention", "prompt_history")
    batch = empty_batch("t3_code", caps, "unavailable")
    if not config.t3_db:
        return batch
    path = safe_path(config.t3_db)
    conn = _open_sqlite_without_writes(path, deadline)
    try:

        # Schema guard: require thread-projections v2 and probe every required table/column.
        try:
            meta = _sqlite_rows(
                conn,
                "SELECT schema_version FROM orchestration_v2_projection_metadata WHERE projection_name = ?",
                ("thread-projections",),
            )
            if not meta or int(meta[0]["schema_version"]) != 2:
                return empty_batch("t3_code", caps, "unavailable", "t3-schema-drift: unsupported thread-projections version")
            for probe in (
                "SELECT project_id, title, workspace_root, deleted_at FROM projection_projects LIMIT 0",
                "SELECT thread_id, project_id, title, default_provider, active_provider_thread_id, created_at, updated_at, deleted_at, payload_json FROM orchestration_v2_projection_threads LIMIT 0",
                "SELECT provider_thread_id, thread_id, provider, provider_session_id, payload_json FROM orchestration_v2_projection_provider_threads LIMIT 0",
                "SELECT subagent_id, thread_id, run_id, child_thread_id FROM orchestration_v2_projection_subagents LIMIT 0",
                "SELECT run_id, thread_id, ordinal, provider, provider_thread_id, status, requested_at, completed_at, payload_json FROM orchestration_v2_projection_runs LIMIT 0",
                "SELECT message_id, thread_id, run_id, role, streaming, created_at, updated_at, payload_json FROM orchestration_v2_projection_messages LIMIT 0",
            ):
                conn.execute(probe)
        except (sqlite3.Error, ValueError, TypeError):
            return empty_batch("t3_code", caps, "unavailable", "t3-schema-drift: incompatible projection schema")

        deadline_guard(deadline)
        msg_rows = _sqlite_rows(
            conn,
            """
            SELECT message_id, thread_id, run_id, role, streaming, created_at, payload_json
              FROM orchestration_v2_projection_messages
             WHERE role IN ('user', 'assistant')
               AND length(trim(COALESCE(json_extract(payload_json, '$.text'), ''))) > 0
             ORDER BY created_at DESC, message_id DESC
             LIMIT ?
            """,
            (MAX_RECORDS + 1,),
        )
        capped = len(msg_rows) > MAX_RECORDS
        msg_rows = msg_rows[:MAX_RECORDS]
        if not msg_rows:
            return _available(batch, None, "partial")

        thread_ids = sorted({str(row["thread_id"]) for row in msg_rows if row.get("thread_id")})
        projects_by_id = {
            row["project_id"]: row
            for row in _sqlite_rows(
                conn,
                "SELECT project_id, title, workspace_root FROM projection_projects WHERE deleted_at IS NULL LIMIT 500",
            )
        }
        threads_by_id = {
            row["thread_id"]: row
            for row in _chunked_rows(
                conn,
                """
                SELECT thread_id, project_id, title, default_provider, active_provider_thread_id, created_at, updated_at, payload_json
                  FROM orchestration_v2_projection_threads
                 WHERE deleted_at IS NULL AND thread_id IN ({placeholders})
                """,
                thread_ids,
                deadline,
            )
        }
        if not threads_by_id:
            return _available(batch, None, "partial")

        active_thread_ids = sorted(threads_by_id)
        subagent_rows = _chunked_rows(
            conn,
            """
            SELECT subagent_id, thread_id, run_id, child_thread_id
              FROM orchestration_v2_projection_subagents
             WHERE child_thread_id IN ({placeholders})
            """,
            active_thread_ids,
            deadline,
        )
        run_rows = _chunked_rows(
            conn,
            """
            SELECT run_id, thread_id, ordinal, provider, provider_thread_id, status, requested_at, completed_at, payload_json
              FROM orchestration_v2_projection_runs
             WHERE thread_id IN ({placeholders})
            """,
            active_thread_ids,
            deadline,
        )
        extra_run_ids = sorted({
            str(row["run_id"])
            for row in subagent_rows
            if row.get("run_id") and str(row["run_id"]) not in {r["run_id"] for r in run_rows}
        })
        if extra_run_ids:
            run_rows.extend(_chunked_rows(
                conn,
                """
                SELECT run_id, thread_id, ordinal, provider, provider_thread_id, status, requested_at, completed_at, payload_json
                  FROM orchestration_v2_projection_runs
                 WHERE run_id IN ({placeholders})
                """,
                extra_run_ids,
                deadline,
            ))

        provider_thread_rows = _chunked_rows(
            conn,
            """
            SELECT provider_thread_id, thread_id, provider, provider_session_id, payload_json
              FROM orchestration_v2_projection_provider_threads
             WHERE thread_id IN ({placeholders})
            """,
            active_thread_ids,
            deadline,
        )

        runs_by_id: dict[str, dict[str, Any]] = {}
        run_by_user_msg: dict[str, dict[str, Any]] = {}
        for row in run_rows:
            payload = _json_dict(row.get("payload_json"))
            enriched = {**row, "_payload": payload}
            runs_by_id[row["run_id"]] = enriched
            um_id = payload.get("userMessageId")
            if isinstance(um_id, str) and um_id:
                run_by_user_msg.setdefault(um_id, enriched)

        pt_by_id: dict[str, dict[str, Any]] = {}
        pt_by_thread: dict[str, list[dict[str, Any]]] = {}
        for row in provider_thread_rows:
            enriched = {**row, "_payload": _json_dict(row.get("payload_json"))}
            pt_by_id[row["provider_thread_id"]] = enriched
            if row.get("thread_id"):
                pt_by_thread.setdefault(row["thread_id"], []).append(enriched)

        subagents_by_child: dict[str, set[tuple[str, str]]] = {}
        for row in subagent_rows:
            cid, ptid, rid = row.get("child_thread_id"), row.get("thread_id"), row.get("run_id")
            if isinstance(cid, str) and isinstance(ptid, str) and isinstance(rid, str) and cid and rid:
                subagents_by_child.setdefault(cid, set()).add((ptid, rid))

        # A project's identity comes only from its own workspace. A linked pull request is a claim about
        # some repository (often a fork with the same name), so it stays on the lane as evidence with its
        # own target and never renames the project; the aggregator maps the workspace key to a GitHub
        # repository only through another connector's explicit alias.
        thread_meta: dict[str, dict[str, Any]] = {}
        project_local: dict[str, tuple[str, str, str | None]] = {}
        for pid, proj in projects_by_id.items():
            ws = str(proj.get("workspace_root") or "")
            base = Path(ws).name if ws else ""
            ptitle = str(proj.get("title") or "")
            lkey = repo_key(base) if base else repo_key(ptitle)
            project_local[pid] = (base, ptitle, lkey)

        for tid, row in threads_by_id.items():
            payload = _json_dict(row.get("payload_json"))
            prs_raw: list[dict[str, Any]] = []
            if isinstance(payload.get("linkedPullRequest"), dict):
                prs_raw.append(payload["linkedPullRequest"])
            if isinstance(payload.get("pullRequests"), list):
                prs_raw.extend(item for item in payload["pullRequests"] if isinstance(item, dict))
            pr_links: list[tuple[str | None, int]] = []
            for pr in prs_raw:
                gh_key = canonical_github_key(pr.get("repository"), pr.get("url"))
                if not (gh_key and gh_key.startswith("github.com/")):
                    gh_key = None
                num = pr.get("number")
                if type(num) is int and num > 0:
                    pr_links.append((gh_key, num))
            thread_meta[tid] = {
                "payload": payload,
                "lineage": payload.get("lineage") if isinstance(payload.get("lineage"), dict) else {},
                "pr_links": pr_links,
            }

        # Group observed messages per thread chronologically for prompt-scoped response windows.
        by_thread: dict[str, list[dict[str, Any]]] = {}
        observed_user_ids: set[str] = set()
        for row in msg_rows:
            tid = row.get("thread_id")
            if tid not in threads_by_id:
                continue
            occurred = parse_time(row.get("created_at"))
            if not occurred:
                continue
            payload = _json_dict(row.get("payload_json"))
            text = _clean_text(payload.get("text"), 1200)
            if not text:
                continue
            item = {**row, "_occurred": occurred, "_text": text}
            by_thread.setdefault(tid, []).append(item)
            if row["role"] == "user":
                observed_user_ids.add(row["message_id"])

        repos: dict[str, dict[str, Any]] = {}
        lanes: list[dict[str, Any]] = []
        newest: str | None = None

        for tid, messages in by_thread.items():
            deadline_guard(deadline)
            thread = threads_by_id[tid]
            meta = thread_meta[tid]
            pid = thread.get("project_id") or ""
            base_name, project_title, local_key = project_local.get(pid, ("", "", None))

            key = local_key
            if not key:
                continue

            repo_entry = repos.setdefault(key, {
                "id": key,
                "name": project_title or repo_name(key),
                "aliases": [],
                "source_refs": ["t3_code"],
            })
            if base_name and base_name not in repo_entry["aliases"]:
                repo_entry["aliases"].append(base_name)

            lineage = meta["lineage"]
            parent_thread_id = lineage.get("parentThreadId") if isinstance(lineage.get("parentThreadId"), str) and lineage.get("parentThreadId") else None
            relationship = (lineage.get("relationshipToParent") if isinstance(lineage.get("relationshipToParent"), str) and lineage.get("relationshipToParent") else None)
            if parent_thread_id and not relationship:
                relationship = "subagent"

            # Exact initiating-prompt lineage only via subagents -> run -> userMessageId.
            parent_prompt_id: str | None = None
            if parent_thread_id:
                links = subagents_by_child.get(tid, set())
                matching = {(p_tid, rid) for p_tid, rid in links if p_tid == parent_thread_id}
                if len(matching) == 1:
                    _, init_run_id = next(iter(matching))
                    init_run = runs_by_id.get(init_run_id)
                    init_msg_id = init_run["_payload"].get("userMessageId") if init_run else None
                    if isinstance(init_msg_id, str) and init_msg_id in observed_user_ids:
                        parent_prompt_id = f"t3:{init_msg_id}"

            messages.sort(key=lambda m: (m["_occurred"], m["message_id"]))
            thread_title = _clean_text(thread.get("title"), 200) or "Untitled thread"
            # Untargeted links belong to this project; a targeted link keeps the repository it names.
            thread_pr_nums = [num for pr_key, num in meta["pr_links"] if not pr_key]
            thread_pr_targets = [{"repo_id": pr_key, "number": num} for pr_key, num in meta["pr_links"] if pr_key][:10]

            for idx, msg in enumerate(messages):
                if msg["role"] != "user":
                    continue
                occurred = msg["_occurred"]
                newest = max(newest or occurred, occurred)
                msg_id = msg["message_id"]
                run = runs_by_id.get(msg["run_id"]) if msg.get("run_id") else run_by_user_msg.get(msg_id)
                eff_run_id = run["run_id"] if run else msg.get("run_id")

                # Response association: strictly same run_id, after this prompt, before next user prompt.
                outcome: str | None = None
                if eff_run_id:
                    for nxt in messages[idx + 1:]:
                        if nxt["role"] == "user":
                            if nxt.get("run_id") == eff_run_id or not nxt.get("run_id"):
                                break
                            continue
                        if nxt.get("run_id") == eff_run_id:
                            outcome = nxt["_text"][:400]

                # Native thread identity from provider_threads (never mislabel T3 title as native). A prompt
                # with a known run only gets native metadata that row can be tied to that run: the thread's
                # current provider says nothing about what served an older prompt.
                pt = None
                if run:
                    run_pt_id = run.get("provider_thread_id")
                    if run_pt_id:
                        pt = pt_by_id.get(run_pt_id)
                    else:
                        same_provider = [c for c in pt_by_thread.get(tid, []) if c.get("provider") == run.get("provider")]
                        pt = same_provider[0] if len(same_provider) == 1 and run.get("provider") else None
                    if pt and pt.get("thread_id") != tid:
                        pt = None
                elif len(pt_by_thread.get(tid, [])) == 1:
                    pt = pt_by_thread[tid][0]

                native_ref = _format_native_ref(pt["_payload"], pt.get("provider_session_id")) if pt else None
                native_meta = pt["_payload"].get("nativeMetadata") if pt else None
                raw_native_title = native_meta.get("title") if isinstance(native_meta, dict) else None
                native_title = _clean_text(raw_native_title, 200) if isinstance(raw_native_title, str) and raw_native_title.strip() else None

                agent = (
                    (run["_payload"].get("providerInstanceId") if run else None)
                    or (run.get("provider") if run else None)
                    or thread.get("default_provider")
                    or "Agent"
                )
                prompt_text = msg["_text"]
                refs = work_references(prompt_text, key)
                if outcome:
                    out_refs = work_references(outcome, key)
                    for num in out_refs["issues"]:
                        if num not in refs["issues"]:
                            refs["issues"].append(num)
                    for num in out_refs["prs"]:
                        if num not in refs["prs"]:
                            refs["prs"].append(num)
                for num in thread_pr_nums:
                    if num not in refs["prs"]:
                        refs["prs"].append(num)

                run_status = str(run["status"]) if run and run.get("status") else None
                run_completed = parse_time(run.get("completed_at")) if run else None

                lanes.append({
                    "id": f"t3:{msg_id}",
                    "repo_id": key,
                    "session_id": tid,
                    "t3_thread_id": tid,
                    "thread_title": thread_title,
                    "native_title": native_title,
                    "native_thread_ref": native_ref,
                    "agent": str(agent)[:80],
                    "task": prompt_text[:240],
                    "prompt_text": prompt_text[:800],
                    "last_prompt_at": occurred,
                    "last_progress_at": run_completed,
                    "run_status": run_status,
                    "run_completed_at": run_completed,
                    "outcome": outcome,
                    "outcome_basis": "assistant-reported" if outcome else None,
                    "parent_thread_id": parent_thread_id,
                    "relationship_to_parent": relationship,
                    "parent_prompt_id": parent_prompt_id,
                    "unlinked_child": bool(parent_thread_id and not parent_prompt_id),
                    "issues": refs["issues"],
                    "prs": refs["prs"],
                    "pr_targets": thread_pr_targets,
                    "issue": next(iter(refs["issues"]), None),
                    "confidence": "observed",
                    "source_ref": "t3_code",
                })

        batch["repos"] = list(repos.values())
        batch["lanes"] = lanes
        result = _available(batch, newest, "partial")
        if capped:
            result["source"]["truncated"] = True
            result["source"]["error"] = "message-cap"
        return result
    finally:
        conn.set_progress_handler(None, 0)
        conn.close()


REGISTRY: dict[str, Connector] = {
    "xyz_work": read_xyz_work,
    "rebalance": read_rebalance,
    "clio": read_clio,
    "git_pulse": read_git_pulse,
    "topology": read_topology,
    "continuity": read_continuity,
    "t3_code": read_t3_code,
}


def read_connectors(config: ConnectorConfig, deadline: float, order: Sequence[str] | None = None) -> list[dict[str, Any]]:
    """Read enabled connectors. ``order`` runs the named readers first (unlisted ones follow in REGISTRY order)."""
    batches: list[dict[str, Any]] = []
    ids = [i for i in dict.fromkeys(order or ()) if i in REGISTRY] + [i for i in REGISTRY if i not in (order or ())]
    for connector_id in ids:
        reader = REGISTRY[connector_id]
        if connector_id not in config.enabled:
            batches.append(empty_batch(connector_id, (), "disabled"))
            continue
        try:
            batch = reader(config, deadline)
            batches.append(batch)
            if connector_id == "xyz_work":
                config = replace(config, established_issues=tuple(sorted({
                    (row["repo_id"], row["number"]) for row in batch["issues"]
                    if any(e.get("status_label") == "in-progress" and e.get("start") for e in row["work_evidence"])
                })))
        except (OSError, ValueError, TypeError, AttributeError, sqlite3.Error, json.JSONDecodeError, TimeoutError) as exc:
            batches.append(empty_batch(connector_id, (), "unavailable", type(exc).__name__))
    return batches
