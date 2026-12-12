"""One-shot, read-only activity digest over the Flightdeck snapshot (GH-1911).

Groups the last N hours of activity by repo, then by task (issue, PR, branch or thread),
and fills gaps with the operator's own GitHub activity. Prints JSON for the /flightdeck skill.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import time
from collections import defaultdict
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .aggregate import FlightdeckAggregator, _timestamp
from .connectors import canonical_github_key, work_references
from .contract import ConnectorConfig, repo_key

READ_ORDER = ("xyz_work", "t3_code", "rebalance", "clio")
DEFAULT_BRANCHES = {"main", "master", "development", "develop", "HEAD"}
PR_SOURCES = ("t3_code", "rebalance", "clio", "github_prs")
SOURCE_RANK = {"t3_code": 0, "rebalance": 1, "clio": 2, "git_pulse": 3, "github": 4}
GH_LIMIT = 100


def _first(values: Any) -> Any:
    return next(iter(values), None) if isinstance(values, list) else None


def _iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).isoformat().replace("+00:00", "Z")


def _pr_record(pr: dict[str, Any]) -> dict[str, Any]:
    state = str(pr.get("state") or "").lower()
    merged = bool(pr.get("is_merged")) or state == "merged"
    return {"number": pr.get("number"), "title": pr.get("title"), "state": "merged" if merged else state,
            "draft": bool(pr.get("is_draft") or pr.get("isDraft")), "readiness": pr.get("readiness"),
            "url": pr.get("url"), "updated_at": pr.get("updated_at") or pr.get("updatedAt")}


def gh_search(kind: str, since: float) -> tuple[list[dict[str, Any]], bool]:
    """The operator's PRs or issues (involves=@me) updated since ``since``, and whether the raw search hit its limit."""
    if not shutil.which("gh"):
        raise FileNotFoundError("gh not on PATH")
    fields = "repository,number,title,state,url,updatedAt,body," + ("isDraft" if kind == "prs" else "isPullRequest")
    date = datetime.fromtimestamp(since, timezone.utc).strftime("%Y-%m-%d")
    proc = subprocess.run(["gh", "search", kind, "--involves=@me", "--updated", f">={date}", "--limit", str(GH_LIMIT), "--json", fields],
                          capture_output=True, text=True, timeout=90)
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or proc.stdout).strip()[:300] or f"gh exit {proc.returncode}")
    rows = json.loads(proc.stdout or "[]")
    capped = len(rows) >= GH_LIMIT  # judged on the raw response, before the exact-cutoff filter below
    # The search is date-granular; apply the exact cutoff here.
    return [row for row in rows if _timestamp(row.get("updatedAt")) >= since and not (kind == "issues" and row.get("isPullRequest"))], capped


class _Repo:
    def __init__(self, repo_id: str, name: str) -> None:
        self.repo_id, self.name = repo_id, name
        self.segments: dict[str, dict[str, Any]] = {}

    def seg(self, key: str) -> dict[str, Any]:
        return self.segments.setdefault(key, {"key": key, "sources": set(), "first_at": 0.0, "last_at": 0.0, "issue": None,
                                              "prs": {}, "prompts": [], "commits": [], "threads": []})

    @staticmethod
    def touch(seg: dict[str, Any], at: float, source: str) -> None:
        seg["sources"].add(source)
        seg["first_at"] = min(seg["first_at"] or at, at)
        seg["last_at"] = max(seg["last_at"], at)


def _merge(into: dict[str, Any], seg: dict[str, Any]) -> None:
    into["sources"] |= seg["sources"]
    into["first_at"] = min(into["first_at"] or seg["first_at"], seg["first_at"])
    into["last_at"] = max(into["last_at"], seg["last_at"])
    into["prs"].update(seg["prs"])
    into["prompts"] += seg["prompts"]
    into["commits"] += seg["commits"]
    into["threads"] += [t for t in seg["threads"] if t not in into["threads"]]


def _display_name(repo: dict[str, Any]) -> str:
    rid = str(repo.get("id"))
    plain = rid.removeprefix("github.com/")
    for alias in repo.get("aliases", []):
        if isinstance(alias, str) and alias.lower() == plain.lower():
            return alias
    return plain


def _lane_keys(repo_id: str, lanes: list[dict[str, Any]], prs_by_num: dict[int, dict[str, Any]]
               ) -> tuple[dict[str, str], dict[str, list[int]], dict[int, int]]:
    """Two-pass segment key per lane id (plan step 4), each lane's normalized same-repo PR refs, and PR -> issue."""
    refs_by_lane: dict[str, tuple[int | None, list[int]]] = {}
    lane_issues_by_pr: dict[int, set[int]] = defaultdict(set)
    for lane in lanes:
        refs = [n for n in [lane.get("issue"), *(lane.get("issues") or [])] if isinstance(n, int)]
        prs = [n for n in refs if n in prs_by_num] + list(lane.get("prs") or []) + [
            t.get("number") for t in lane.get("pr_targets") or [] if isinstance(t, dict) and repo_key(t.get("repo_id")) == repo_id]
        prs = [n for n in dict.fromkeys(prs) if isinstance(n, int)]
        issue = next((n for n in refs if n not in prs_by_num), None)  # a bare "#N" that is a known PR is a PR ref
        refs_by_lane[str(lane.get("id"))] = (issue, prs)
        for n in prs:
            if issue:
                lane_issues_by_pr[n].add(issue)

    def pr_issue(n: int) -> int | None:
        """The PR record's issue link, else the one issue that lanes naming this PR agree on."""
        record = prs_by_num.get(n) or {}
        linked = record.get("issue") or _first(record.get("issues"))
        if linked:
            return linked
        agreed = lane_issues_by_pr.get(n, set())
        return next(iter(agreed)) if len(agreed) == 1 else None

    own: dict[str, str] = {}
    lane_prs: dict[str, list[int]] = {}
    for lane in lanes:
        lid = str(lane.get("id"))
        issue, prs = refs_by_lane[lid]
        if not issue and prs:
            issue = pr_issue(prs[0])
        branch = lane.get("branch")
        if issue:
            key = f"issue:{issue}"
        elif prs:
            key = f"pr:{prs[0]}"
        elif branch and branch not in DEFAULT_BRANCHES:
            key = f"branch:{branch}"
        else:
            key = f"thread:{lane.get('t3_thread_id') or lane.get('session_id') or lane.get('id')}"
        own[lid] = key
        lane_prs[lid] = prs
    thread_lanes: dict[str, list[str]] = defaultdict(list)
    for lane in lanes:
        tid = lane.get("t3_thread_id") or lane.get("session_id")
        if tid:
            thread_lanes[str(tid)].append(str(lane.get("id")))
    by_id = {str(lane.get("id")): lane for lane in lanes}

    def resolve(lid: str, seen: frozenset[str]) -> str:
        lane, key = by_id[lid], own[lid]
        parent = lane.get("parent_thread_id")
        if not key.startswith("thread:") or not parent:
            return key
        seen = seen | {lid}
        prompt = str(lane.get("parent_prompt_id"))
        if prompt in own and prompt not in seen:  # the exact parent prompt wins, followed to its resolved key
            return resolve(prompt, seen)
        # otherwise the parent thread's resolved keys, if they agree on one non-thread key
        keys = {resolve(x, seen) for x in thread_lanes.get(str(parent), []) if x not in seen}
        only = next(iter(keys)) if len(keys) == 1 else None  # all resolved keys must agree, thread keys included
        return only if only and not only.startswith("thread:") else f"thread:{parent}"

    pr_issues = {n: i for n in set(prs_by_num) | set(lane_issues_by_pr) if (i := pr_issue(n))}
    return {lid: resolve(lid, frozenset()) for lid in own}, lane_prs, pr_issues


def _event_key(event: dict[str, Any], prs_by_num: dict[int, dict[str, Any]], pr_issues: dict[int, int]) -> str:
    for n in event.get("issues") or []:
        if n not in prs_by_num:
            return f"issue:{n}"
        return f"issue:{pr_issues[n]}" if n in pr_issues else f"pr:{n}"
    return "misc"


def build_digest(snapshot: dict[str, Any], hours: float, now: float, github: dict[str, Any] | None) -> dict[str, Any]:
    since = now - hours * 3600
    gh_prs: dict[str, dict[int, dict[str, Any]]] = defaultdict(dict)
    gh_rows: dict[str, list[dict[str, Any]] | str] = {}
    gh_capped: dict[str, bool] = {}
    for kind, entry in (github or {}).items():  # (rows, capped) from gh_search, plain rows, or an error string
        rows = entry[0] if isinstance(entry, tuple) else entry
        gh_rows[kind] = rows
        gh_capped[kind] = bool(entry[1]) if isinstance(entry, tuple) else isinstance(rows, list) and len(rows) >= GH_LIMIT
    for row in gh_rows.get("prs") if isinstance(gh_rows.get("prs"), list) else []:
        rid = canonical_github_key((row.get("repository") or {}).get("nameWithOwner"), row.get("url"))
        if rid and isinstance(row.get("number"), int):
            linked = _first(work_references(f"{row.get('title') or ''}\n{row.get('body') or ''}", rid)["issues"])
            gh_prs[rid][row["number"]] = {**row, "updated_at": row.get("updatedAt"), "issue": linked, "source_ref": "github"}
    repos: dict[str, _Repo] = {}
    context_prs: dict[str, dict[int, dict[str, Any]]] = {}
    context_issues: dict[str, dict[int, dict[str, Any]]] = {}
    lane_pr_keys: dict[str, dict[int, str]] = {}
    repo_pr_issues: dict[str, dict[int, int]] = {}

    for repo in snapshot.get("repos", []):
        rid = str(repo.get("id"))
        out = repos.setdefault(rid, _Repo(rid, _display_name(repo)))
        prs_by_num = {**gh_prs.get(rid, {}), **{p["number"]: dict(p) for p in repo.get("prs", []) if isinstance(p.get("number"), int)}}
        issues_by_num = {i["number"]: dict(i) for i in repo.get("issues", []) if isinstance(i.get("number"), int)}
        context_prs[rid], context_issues[rid] = prs_by_num, issues_by_num
        lanes = repo.get("lanes", [])
        keys, lane_prs, pr_issues = _lane_keys(rid, lanes, prs_by_num)
        repo_pr_issues[rid] = pr_issues
        pr_lane_key = lane_pr_keys.setdefault(rid, {})
        for lane in lanes:
            at = _timestamp(lane.get("last_prompt_at"))
            if at < since:
                continue
            key = keys[str(lane.get("id"))]
            seg = out.seg(key)
            source = str(lane.get("source_ref") or "unknown")
            out.touch(seg, at, source)
            seg["prompts"].append({"at": at, "agent": lane.get("agent"), "source": source, "text": str(lane.get("task") or "")[:240]})
            title = lane.get("thread_title")
            if title and title not in seg["threads"]:
                seg["threads"].append(title)
            for n in lane_prs[str(lane.get("id"))]:
                pr_lane_key.setdefault(n, key)
        for event in repo.get("events", []):
            at = _timestamp(event.get("occurred_at"))
            if at < since or event.get("kind") != "commit":
                continue
            seg = out.seg(_event_key(event, prs_by_num, pr_issues))
            out.touch(seg, at, str(event.get("source_ref") or "unknown"))
            seg["commits"].append({"at": at, "summary": str(event.get("summary") or "")[:160], "sha7": str(event.get("sha") or "")[:7]})
        for number, issue in issues_by_num.items():
            at = _timestamp(issue.get("updated_at"))
            if at >= since:
                out.touch(out.seg(f"issue:{number}"), at, str(issue.get("source_ref") or "unknown"))
        for number, pr in prs_by_num.items():
            at = _timestamp(pr.get("updated_at"))
            if at >= since:
                key = f"issue:{pr_issues[number]}" if number in pr_issues else pr_lane_key.get(number, f"pr:{number}")
                out.touch(out.seg(key), at, str(pr.get("source_ref") or "unknown"))

    sources = [{k: s.get(k) for k in ("id", "availability", "coverage", "error") if s.get(k) is not None} for s in snapshot.get("sources", [])]
    for kind in ("prs", "issues"):
        if github is None:
            continue
        entry = gh_rows[kind]
        sources.append({"id": f"github_{kind}", "availability": "ok" if isinstance(entry, list) else "read failed",
                        **({"error": entry} if isinstance(entry, str) else {"count": len(entry), "capped": gh_capped[kind]})})
        if not isinstance(entry, list):
            continue
        for row in entry:
            nwo = (row.get("repository") or {}).get("nameWithOwner")
            rid = canonical_github_key(nwo, row.get("url"))
            if not rid:
                continue
            out = repos.setdefault(rid, _Repo(rid, str(nwo)))
            number, at = row.get("number"), _timestamp(row.get("updatedAt"))
            if kind == "issues":
                out.touch(out.seg(f"issue:{number}"), at, "github")
                known = context_issues.setdefault(rid, {}).get(number)
                if not known or at > _timestamp(known.get("updated_at")):  # newer GitHub state wins
                    context_issues[rid][number] = {**(known or {}), "number": number, "title": row.get("title") or (known or {}).get("title"),
                                                   "state": row.get("state"), "url": row.get("url"), "updated_at": row.get("updatedAt")}
                continue
            existing = context_prs.setdefault(rid, {}).get(number)
            if existing and at > _timestamp(existing.get("updated_at")):  # newer GitHub state wins; links stay
                state = str(row.get("state") or "").lower()
                existing.update({"state": state, "is_merged": state == "merged", "title": row.get("title") or existing.get("title"),
                                 "is_draft": row.get("isDraft", existing.get("is_draft")), "updated_at": row.get("updatedAt"),
                                 "readiness": existing.get("readiness") if state == "open" else None})
            fresh = gh_prs.get(rid, {}).get(number) or {**row, "updated_at": row.get("updatedAt"), "issue": None}
            linked = (existing or {}).get("issue") or fresh.get("issue") or repo_pr_issues.get(rid, {}).get(number)
            if not existing:
                context_prs[rid][number] = fresh
            elif not existing.get("issue") and linked:
                existing["issue"] = linked
            out.touch(out.seg(f"issue:{linked}" if linked else lane_pr_keys.get(rid, {}).get(number, f"pr:{number}")), at, "github")

    ok = {s["id"] for s in sources if s.get("availability") == "ok"}
    pr_checked = [s for s in PR_SOURCES if s in ok]
    result_repos = []
    for rid, out in repos.items():
        if not out.segments:
            continue
        prs_ctx, issues_ctx = context_prs.get(rid, {}), context_issues.get(rid, {})
        lane_agreed = repo_pr_issues.get(rid, {})
        for key in [k for k in out.segments if k.startswith("pr:")]:  # PR-only segments join the PR's issue
            n = int(key.split(":", 1)[1])
            pr = prs_ctx.get(n) or {}
            issue = pr.get("issue") or _first(pr.get("issues")) or lane_agreed.get(n)  # record link first
            if issue:
                _merge(out.seg(f"issue:{issue}"), out.segments.pop(key))
        for number, pr in prs_ctx.items():  # each PR attaches to exactly one existing segment
            linked = [pr.get("issue")] + list(pr.get("issues") or []) + [lane_agreed.get(number)]
            candidates = [f"issue:{n}" for n in linked if n] + [lane_pr_keys.get(rid, {}).get(number), f"pr:{number}"]
            target = next((k for k in candidates if k and k in out.segments), None)
            if target:
                out.segments[target]["prs"][number] = _pr_record(pr)
        segments = []
        for key, seg in out.segments.items():
            issue = issues_ctx.get(int(key.split(":", 1)[1])) if key.startswith("issue:") else None
            prs = sorted(seg["prs"].values(), key=lambda p: p.get("number") or 0)
            states = {p["state"] for p in prs}
            status = next((s for s in ("open", "merged", "closed") if s in states), "none")
            prompts, seen = [], set()
            for p in sorted(seg["prompts"], key=lambda p: (-p["at"], SOURCE_RANK.get(p["source"], 9))):
                if p["text"][:120] not in seen:
                    seen.add(p["text"][:120])
                    prompts.append({**p, "at": _iso(p["at"])})
            commits = [{**c, "at": _iso(c["at"])} for c in sorted(seg["commits"], key=lambda c: -c["at"])[:5]]
            label = ((issue or {}).get("title") or (prs[0]["title"] if prs else None) or _first(seg["threads"])
                     or (prompts[0]["text"][:80] if prompts else None)
                     or ("Unlinked commits" if key == "misc" else None)
                     or ((commits[0]["summary"].splitlines() or [""])[0][:80] if commits else None) or key)
            segments.append({"key": key, "label": label,
                             "sources": sorted(seg["sources"], key=lambda s: SOURCE_RANK.get(s, 9)),
                             "first_at": _iso(seg["first_at"]), "last_at": _iso(seg["last_at"]),
                             "issue": {k: issue.get(k) for k in ("number", "title", "state", "url")} if issue else None,
                             "prs": prs, "pr_status": status, "pr_checked": pr_checked,
                             "prompts": prompts[:3], "commits": commits, "threads": seg["threads"][:5]})
        segments.sort(key=lambda s: s["last_at"], reverse=True)
        result_repos.append({"repo_id": rid, "name": out.name, "last_activity": segments[0]["last_at"], "segments": segments})
    result_repos.sort(key=lambda r: r["last_activity"], reverse=True)
    return {"generated_at": _iso(now), "snapshot_id": snapshot.get("snapshot_id"),
            "window": {"hours": hours, "since": _iso(since)}, "sources": sources,
            # snapshot sources are appended in actual read order (connectors.read_connectors)
            "read_order": [s.get("id") for s in snapshot.get("sources", []) if s.get("availability") != "disabled"],
            "truncated": bool(snapshot.get("truncated")), "repos": result_repos}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Print a per-repo, per-task activity digest (JSON) from Flightdeck sources")
    parser.add_argument("--hours", type=float, default=24.0, help="activity window in hours (default 24)")
    parser.add_argument("--no-github", action="store_true", help="skip the gh search gap-fill")
    parser.add_argument("--snapshot-out", help="also write the raw snapshot JSON to this path (for private smoke evidence)")
    args = parser.parse_args(argv)
    if args.hours <= 0:
        parser.error("--hours must be positive")
    private_root = (Path.home() / ".flightdeck").resolve()
    if args.snapshot_out and private_root not in Path(args.snapshot_out).expanduser().resolve().parents:
        parser.error(f"--snapshot-out must be inside {private_root} (it holds private prompt text)")
    base = ConnectorConfig.from_environment()
    config = replace(base, enabled=base.enabled | {"t3_code"})
    snapshot = FlightdeckAggregator(config).snapshot(timeout=30, order=READ_ORDER)
    if args.snapshot_out:
        Path(args.snapshot_out).expanduser().parent.mkdir(parents=True, exist_ok=True)
        with open(Path(args.snapshot_out).expanduser(), "w", encoding="utf-8") as handle:
            json.dump(snapshot, handle)
    now = time.time()
    github: dict[str, Any] | None = None
    if not args.no_github:
        github = {}
        for kind in ("prs", "issues"):
            try:
                github[kind] = gh_search(kind, now - args.hours * 3600)
            except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
                github[kind] = f"{type(exc).__name__}: {exc}"[:300]
    print(json.dumps(build_digest(snapshot, args.hours, now, github), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
