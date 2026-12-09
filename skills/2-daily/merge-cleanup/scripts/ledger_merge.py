#!/usr/bin/env python3
"""ledger_merge.py — GH-534 Phase B: pre-merge ledger gate (E.6) and disjoint-only ledger
conflict resolution (B1) for /merge-cleanup.

Everything here runs inside a DISPOSABLE full clone that already has `git merge
origin/<integration-branch>` in progress (or just completed) on top of the PR head. Nothing here
touches the operator's primary checkout, and nothing here writes a ledger row except through the
supported writer path — `utils/py/releases_app.py` verbs — never by editing the dump.

What the resolver (`utils/releases-merge-resolve.sh`) does NOT decide is which rows survive. B1's
job is exactly that decision, and it decides it only when the answer is mechanical:

  * three-way classify `releases.sql` against the merge base, per table, per key — adds, updates,
    deletes, natural-key duplicates, references to a row the other side deleted;
  * auto-resolve only when the two sides' change sets are DISJOINT and every change on the side
    being replayed is expressible by a roadmap verb (`add`, `update`, `rate`, `repoint`);
  * the side with the HIGHER generation is kept as-is and the other side's changes are replayed
    onto it, so the generation floor the resolver enforces is met by construction;
  * everything else — same-key change on both sides, a delete against a reference, a change in a
    table the writer cannot express, `harnesses.*`, a code file, an extraction error — is a
    HANDOFF with the key list, never a guess.
"""

import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from scan_clones import run_git

LEDGER_DUMP = "releases.sql"
LEDGER_DB = "releases.db"
LEDGER_VIEWS = ("LEADERBOARD.md", "RELEASES-PREVIEW.html", "LEADERBOARD.html")
# Excluded until they have their own resolver: a conflict here is a handoff (plan B1).
B1_EXCLUDED = {"harnesses.db", "harnesses.sql"}

# Tables whose rows are derived by the writer itself and must not be compared: receipts are
# rewritten by every replayed verb, and `settings.generation` is the floor the resolver enforces.
#
# GH-549: `work_events` belongs here for the same reason. Every roadmap verb this resolver replays
# goes through perform_write, which emits that verb's work-state event as part of the write — so
# the replayed side's events are REPRODUCED by the replay (with fresh ids and txn_ids, as receipts
# are), and comparing them beforehand would hand off every PR whose ledger carries one, which after
# #549 is every PR that touched the roadmap. The kept side's events survive untouched in the kept
# dump. `connector_cursors` never appears in the dump at all (it is device-local runtime state).
DERIVED_TABLES = {"op_receipts", "work_events"}
# roadmap_items columns a replay can express through a verb. Anything else that differs → handoff.
REPLAYABLE_COLUMNS = {"section", "status_marker", "raw_text", "issue_url", "doc_path",
                      "rating_pri", "rating_sev", "rating_appeal", "rating_effort", "rating_ovr",
                      "updated_at", "position"}

_INSERT_RE = re.compile(r"^INSERT INTO (\w+)\((.*?)\) VALUES\((.*)\);$")


def _split_values(s: str) -> List[Optional[str]]:
    """Split a SQL VALUES(...) body into python values: quoted strings (with '' unescaped), NULL,
    or bare literals. The dump is machine-written, so the grammar is exactly this."""
    out: List[Optional[str]] = []
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c == "'":
            j = i + 1
            buf = []
            while j < n:
                if s[j] == "'":
                    if j + 1 < n and s[j + 1] == "'":
                        buf.append("'")
                        j += 2
                        continue
                    break
                buf.append(s[j])
                j += 1
            out.append("".join(buf))
            i = j + 1
        elif c in ", ":
            i += 1
        else:
            j = i
            while j < n and s[j] != ",":
                j += 1
            tok = s[i:j].strip()
            out.append(None if tok.upper() == "NULL" else tok)
            i = j
    return out


def parse_dump(text: str) -> Dict[str, Any]:
    """{"generation": int|None, "tables": {table: {key: {col: val}}}}.

    Key: `settings` by its `key` column; append-only event tables by their whole row; positional
    tables by (first column, position); everything else by its first column (the global id)."""
    gen = None
    m = re.search(r"^-- generation: (\d+)$", text, re.M)
    if m:
        gen = int(m.group(1))
    tables: Dict[str, Dict[Any, Dict[str, Optional[str]]]] = {}
    # Everything that is not a row and not the generation stamp — DDL, pragmas, unknown
    # statements, structural comments. The dump carries none today, so any difference here is
    # a shape this classifier was never taught and must hand off (plan: "schema changes →
    # handoff"). Compared verbatim, never interpreted.
    other: List[str] = []
    for line in text.splitlines():
        mm = _INSERT_RE.match(line)
        if not mm:
            if line.strip() and not line.startswith("-- generation:"):
                other.append(line.rstrip())
            continue
        table, cols_s, vals_s = mm.groups()
        cols = [c.strip() for c in cols_s.split(",")]
        vals = _split_values(vals_s)
        if len(cols) != len(vals):
            raise ValueError(f"{table}: {len(cols)} columns but {len(vals)} values in {line[:80]!r}")
        row = dict(zip(cols, vals))
        if table == "settings":
            key: Any = row.get("key")
        elif table in ("op_receipts", "manifest_state_events", "grandfather_entries", "schema_migrations"):
            key = line
        elif table in ("doc_lines", "legacy_lines"):
            key = (row.get(cols[0]), row.get("position"))
        else:
            key = row.get(cols[0])
        tables.setdefault(table, {})[key] = row
    return {"generation": gen, "tables": tables, "other": other}


def _changes(base: Dict[Any, Dict], side: Dict[Any, Dict]) -> Dict[Any, str]:
    """key -> 'added' | 'updated' | 'deleted' for one side against the base."""
    out: Dict[Any, str] = {}
    for k, row in side.items():
        if k not in base:
            out[k] = "added"
        elif base[k] != row:
            out[k] = "updated"
    for k in base:
        if k not in side:
            out[k] = "deleted"
    return out


def classify(base_text: str, ours_text: str, theirs_text: str) -> Dict[str, Any]:
    """Three-way classification of the ledger dump.

    Returns {"disjoint": bool, "reasons": [str], "ours": {table: {key: kind}},
             "theirs": {...}, "keep": "ours"|"theirs", "replay": [op...], "gen": (ours, theirs)}.
    `keep` is the side with the higher generation; `replay` is the OTHER side's roadmap changes
    expressed as verbs. `disjoint` False → handoff; `reasons` names every key."""
    try:
        base, ours, theirs = parse_dump(base_text), parse_dump(ours_text), parse_dump(theirs_text)
    except ValueError as exc:
        return {"disjoint": False, "reasons": [f"dump unparseable: {exc}"], "ours": {}, "theirs": {},
                "keep": "theirs", "replay": [], "gen": (None, None)}
    reasons: List[str] = []
    for side_name, side in (("ours", ours), ("theirs", theirs)):
        if side.get("other") != base.get("other"):
            changed = sorted(set(side.get("other", [])) ^ set(base.get("other", [])))
            reasons.append(f"non-row dump content changed on {side_name} (schema/DDL or unknown statements): "
                           + "; ".join(c[:60] for c in changed[:3]))
    ours_ch: Dict[str, Dict[Any, str]] = {}
    theirs_ch: Dict[str, Dict[Any, str]] = {}
    all_tables = set(base["tables"]) | set(ours["tables"]) | set(theirs["tables"])
    for t in sorted(all_tables):
        if t in DERIVED_TABLES:
            continue
        b = base["tables"].get(t, {})
        o = ours["tables"].get(t, {})
        h = theirs["tables"].get(t, {})
        oc = _changes(b, o)
        hc = _changes(b, h)
        if t == "settings":
            oc.pop("generation", None)
            hc.pop("generation", None)
        if oc:
            ours_ch[t] = oc
        if hc:
            theirs_ch[t] = hc
        # Same key changed on both sides (unless both made the identical change).
        for k in sorted(set(oc) & set(hc), key=str):
            if o.get(k) == h.get(k):
                continue
            reasons.append(f"{t}[{k}]: {oc[k]} on the PR side and {hc[k]} on {'the integration side'} — same-key change on both sides")
        # Natural-key duplicates for roadmap items: two different gids, one gh_number.
        if t == "roadmap_items":
            by_gh: Dict[str, Set[Any]] = {}
            for src, rows in (("ours", o), ("theirs", h)):
                other_rows = h if src == "ours" else o
                for k, row in rows.items():
                    # A writer replay can re-mint a row's gid.  When one side merely retains the
                    # byte-identical base row and the other replaces its gid, the retained gid is
                    # not an independent change under this natural key.
                    if k in b and row == b[k] and k not in other_rows:
                        continue
                    gh = row.get("gh_number")
                    if gh:
                        by_gh.setdefault(gh, set()).add(k)
            for gh, keys in sorted(by_gh.items()):
                if len(keys) > 1 and (any(k in oc for k in keys) or any(k in hc for k in keys)):
                    reasons.append(f"roadmap_items gh_number {gh}: {len(keys)} different rows ({', '.join(sorted(map(str, keys)))}) — a clean textual merge would still be a semantic conflict")

    # A delete on one side against an add/update on the other — in ANY table — that still
    # references the deleted key (repo_gid, release_gid, tracking_ref_gid, ...).
    for deleter, other, other_tables, label in ((theirs_ch, ours_ch, ours["tables"], "integration side deleted"),
                                                (ours_ch, theirs_ch, theirs["tables"], "PR side deleted")):
        deleted = {(t, k) for t, ch in deleter.items() for k, kind in ch.items() if kind == "deleted" and isinstance(k, str)}
        for (dt, dk) in sorted(deleted):
            for ot, och in other.items():
                for ok, okind in och.items():
                    if okind == "deleted":
                        continue
                    row = other_tables.get(ot, {}).get(ok, {})
                    if any(v == dk for v in row.values()):
                        reasons.append(f"{dt}[{dk}]: {label} a row that the other side's {okind} {ot} row {ok} still references")

    og, hg = ours["generation"], theirs["generation"]
    keep = "ours" if (og or 0) > (hg or 0) else "theirs"
    replay_side = theirs_ch if keep == "ours" else ours_ch
    replay_rows = theirs["tables"] if keep == "ours" else ours["tables"]
    kept_rows = ours["tables"] if keep == "ours" else theirs["tables"]
    replay: List[Dict[str, Any]] = []
    for t, ch in replay_side.items():
        if t == "settings":
            reasons.append(f"settings: {', '.join(map(str, ch))} changed on the replayed side — no writer verb sets it")
            continue
        if t != "roadmap_items":
            reasons.append(f"{t}: {len(ch)} change(s) on the replayed side — the writer path cannot express this table (keys: {', '.join(map(str, list(ch)[:5]))})")
            continue
        for k, kind in ch.items():
            row = replay_rows.get(t, {}).get(k, {})
            if kind == "deleted":
                reasons.append(f"roadmap_items[{k}]: deleted on the replayed side — no writer verb deletes a row")
                continue
            if kind == "added":
                replay.append({"op": "add", "row": row})
                continue
            base_row = base["tables"].get(t, {}).get(k, {})
            diff_cols = {c for c in row if row.get(c) != base_row.get(c)}
            bad = diff_cols - REPLAYABLE_COLUMNS
            if bad:
                reasons.append(f"roadmap_items[{k}]: column(s) {', '.join(sorted(bad))} changed — not expressible through a verb")
                continue
            kept = kept_rows.get(t, {}).get(k)
            if kept is None:
                reasons.append(f"roadmap_items[{k}]: updated on one side, absent on the other")
                continue
            replay.append({"op": "update", "row": row, "base": base_row, "cols": sorted(diff_cols - {"updated_at", "position"})})
    return {"disjoint": not reasons, "reasons": reasons, "ours": ours_ch, "theirs": theirs_ch,
            "keep": keep, "replay": replay, "gen": (og, hg)}


# --- replay through the writer path ---------------------------------------------------------

# The primary checkout's path, set by merge_cleanup.py at startup. A vendored `.xyz/` install is
# gitignored, so a disposable landing clone never carries it; the tools take `--root`, so the
# primary's copy is run against the clone instead.
TOOL_FALLBACK_ROOT: Optional[Path] = None


def tool_path(root: Path, name: str, directory: str = "utils/py") -> Path:
    """Resolve a PRS/harness tool under directory in the clone, then under `.xyz/`,
    then the same two under the primary checkout. Python tools default to `utils/py`. Falls back to
    the canonical path so a missing tool still reports the canonical location in its error."""
    roots = [root] + ([TOOL_FALLBACK_ROOT] if TOOL_FALLBACK_ROOT else [])
    for base in roots:
        for rel in ((directory, name), (".xyz", directory, name)):
            p = Path(base).joinpath(*rel)
            if p.is_file():
                return p
    return root / directory / name


def _app(root: Path) -> List[str]:
    return [sys.executable, str(tool_path(root, "releases_app.py")), "--root", str(root)]


def _run(cmd: List[str], cwd: Path, timeout: int = 300) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, check=False, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return subprocess.CompletedProcess(args=cmd, returncode=127, stdout="", stderr=str(exc))


def _rated(row: Dict[str, Optional[str]]) -> Optional[str]:
    axes = [row.get(c) for c in ("rating_pri", "rating_sev", "rating_appeal", "rating_effort")]
    if all(a not in (None, "") for a in axes):
        return "/".join(str(a) for a in axes)
    return None


def _replayed_gid(root: Path, gh: str, issue_url: str) -> Tuple[Optional[str], str]:
    """The re-minted gid of a just-added row: exactly one `roadmap list --json` match on number + URL.

    Dump numbers are SQL text and JSON numbers are ints, so compare as strings (GH-1136)."""
    r = _run(_app(root) + ["roadmap", "list", "--json"], root)
    if r.returncode != 0:
        return None, f"roadmap list failed rc={r.returncode} {r.stderr.strip()[:200]}"
    try:
        rows = json.loads(r.stdout)
    except ValueError as exc:
        return None, f"roadmap list returned unparseable JSON: {exc}"
    if not isinstance(rows, list):
        return None, "roadmap list returned non-list JSON"
    hits = [x for x in rows if isinstance(x, dict) and str(x.get("gh_number")) == str(gh)
            and (x.get("issue_url") or "") == issue_url]
    if len(hits) != 1 or not hits[0].get("global_id"):
        return None, f"expected exactly one row for GH-{gh} {issue_url!r}, found {len(hits)}"
    return hits[0]["global_id"], ""


def replay_ops(root: Path, ops: List[Dict[str, Any]]) -> Tuple[bool, List[str]]:
    """Apply roadmap changes through `releases_app.py roadmap ...`. Stops at the first refusal."""
    log: List[str] = []
    for op in ops:
        row = op["row"]
        gh = row.get("gh_number")
        if not gh:
            return False, log + [f"replay: row {row.get('global_id')} has no gh_number — no verb can address it"]
        if op["op"] == "add":
            cmd = _app(root) + ["roadmap", "add", "--issue-num", str(gh), "--issue-url", row.get("issue_url") or "",
                                "--title", row.get("title") or "", "--created", (row.get("first_seen") or "")[:10],
                                "--doc-path", row.get("doc_path") or ""]
            if row.get("raw_text"):
                cmd += ["--raw-text", row["raw_text"]]
            r = _run(cmd, root)
            log.append(f"roadmap add GH-{gh}: rc={r.returncode} {r.stderr.strip()[:200]}")
            if r.returncode != 0:
                return False, log
            rated = _rated(row)
            if rated:
                cmd = _app(root) + ["roadmap", "rate", "--issue-num", str(gh), "--rated", rated, "--force"]
                if row.get("rating_ovr"):
                    cmd += ["--ovr", str(row["rating_ovr"])]
                r = _run(cmd, root)
                log.append(f"roadmap rate GH-{gh} {rated}: rc={r.returncode} {r.stderr.strip()[:200]}")
                if r.returncode != 0:
                    return False, log
            section, marker = row.get("section"), row.get("status_marker")
            if (section and section != "Queue / parked intake") or marker:
                cmd = _app(root) + ["roadmap", "update", "--issue-num", str(gh)]
                if section and section != "Queue / parked intake":
                    cmd += ["--section", section]
                if marker:
                    cmd += ["--status-marker", marker]
                r = _run(cmd, root)
                log.append(f"roadmap update GH-{gh} (section/marker): rc={r.returncode} {r.stderr.strip()[:200]}")
                if r.returncode != 0:
                    return False, log
            # GH-1136: an accepted start (status_label 'in-progress') is admission metadata `add` cannot
            # carry. Re-apply it through its only writer, which re-checks identity and the open native
            # issue; any refusal stops the replay (handoff) rather than dropping the label silently.
            if row.get("status_label") == "in-progress":
                gid, why = _replayed_gid(root, gh, row.get("issue_url") or "")
                if not gid:
                    return False, log + [f"roadmap accepted-start GH-{gh}: {why}"]
                r = _run(_app(root) + ["roadmap", "update", "--gid", gid, "--accepted-start"], root)
                log.append(f"roadmap accepted-start GH-{gh} ({gid}): rc={r.returncode} {r.stderr.strip()[:200]}")
                if r.returncode != 0:
                    return False, log
        else:
            cols = set(op["cols"])
            if "doc_path" in cols:
                r = _run(_app(root) + ["roadmap", "repoint", "--issue-num", str(gh), "--doc-path", row.get("doc_path") or ""], root)
                log.append(f"roadmap repoint GH-{gh}: rc={r.returncode} {r.stderr.strip()[:200]}")
                if r.returncode != 0:
                    return False, log
            upd = [c for c in ("section", "status_marker", "raw_text", "issue_url") if c in cols]
            if upd:
                cmd = _app(root) + ["roadmap", "update", "--issue-num", str(gh)]
                for c in upd:
                    cmd += ["--" + c.replace("_", "-"), row.get(c) or ""]
                r = _run(cmd, root)
                log.append(f"roadmap update GH-{gh} ({', '.join(upd)}): rc={r.returncode} {r.stderr.strip()[:200]}")
                if r.returncode != 0:
                    return False, log
            if cols & {"rating_pri", "rating_sev", "rating_appeal", "rating_effort", "rating_ovr"}:
                rated = _rated(row)
                if not rated:
                    return False, log + [f"roadmap_items GH-{gh}: rating partially cleared — no verb expresses that"]
                cmd = _app(root) + ["roadmap", "rate", "--issue-num", str(gh), "--rated", rated, "--force"]
                if row.get("rating_ovr"):
                    cmd += ["--ovr", str(row["rating_ovr"])]
                r = _run(cmd, root)
                log.append(f"roadmap rate GH-{gh} {rated}: rc={r.returncode} {r.stderr.strip()[:200]}")
                if r.returncode != 0:
                    return False, log
    return True, log


# --- the clone-side operations -----------------------------------------------------------------

def extract_conflict_set(clone: Path) -> Tuple[bool, Set[str], str]:
    """(ok, unmerged paths, error). An extraction error is NOT an empty set."""
    d = run_git(clone, ["diff", "--name-only", "--diff-filter=U"])
    u = run_git(clone, ["ls-files", "-u"])
    if d.returncode != 0 or u.returncode != 0:
        return False, set(), f"conflict-set extraction failed: {(d.stderr or u.stderr).strip() or 'git failed'}"
    paths = {l.strip() for l in d.stdout.splitlines() if l.strip()}
    for line in u.stdout.splitlines():
        parts = line.split("\t", 1)
        if len(parts) == 2:
            paths.add(parts[1].strip())
    return True, paths, ""


def _show(clone: Path, ref: str, path: str) -> Optional[str]:
    r = run_git(clone, ["show", f"{ref}:{path}"])
    return r.stdout if r.returncode == 0 else None


def three_way_texts(clone: Path, integration_branch: str = "development") -> Tuple[Optional[str], Optional[str], Optional[str], str]:
    """(base, ours=HEAD, theirs=MERGE_HEAD) dump texts; the merge base is required.

    No MERGE_HEAD is acceptable only when there was nothing to merge (HEAD already contains the
    integration tip); then all three texts are HEAD's and the caller sees "no change on either side"."""
    mh = run_git(clone, ["rev-parse", "--verify", "-q", "MERGE_HEAD"])
    if mh.returncode != 0:
        anc = run_git(clone, ["merge-base", "--is-ancestor", f"origin/{integration_branch}", "HEAD"])
        if anc.returncode == 0:
            head = _show(clone, "HEAD", LEDGER_DUMP)
            if head is None:
                return None, None, None, "releases.sql is missing at HEAD"
            return head, head, head, ""
        return None, None, None, "no MERGE_HEAD — not inside a merge"
    mb = run_git(clone, ["merge-base", "HEAD", "MERGE_HEAD"])
    if mb.returncode != 0 or not mb.stdout.strip():
        return None, None, None, "cannot compute the merge base"
    base = _show(clone, mb.stdout.strip(), LEDGER_DUMP)
    ours = _show(clone, "HEAD", LEDGER_DUMP)
    theirs = _show(clone, "MERGE_HEAD", LEDGER_DUMP)
    if base is None or ours is None or theirs is None:
        return None, None, None, "releases.sql is missing on one of base/HEAD/MERGE_HEAD"
    return base, ours, theirs, ""


def ledger_semantic_check(clone: Path, integration_branch: str = "development") -> Dict[str, Any]:
    """E.6 step: after a merge (clean or not), classify the ledger three-way. Used both to detect
    a clean textual merge that is still a semantic conflict and to decide B1 eligibility."""
    base, ours, theirs, err = three_way_texts(clone, integration_branch)
    if err:
        return {"ok": False, "error": err}
    if ours == theirs or ours == base or theirs == base:
        return {"ok": True, "changed_both": False, "classification": None}
    return {"ok": True, "changed_both": True, "classification": classify(base, ours, theirs)}


def union_changelog(base: str, ours: str, theirs: str) -> str:
    """Resolve only complete prepended dated blocks; historical bytes are never rewritten.

    ours is the PR head and theirs the integration tip (the landing merges origin/<integration>
    into the PR clone). The PR's new blocks are prepended in their own order and theirs is kept
    verbatim after the preamble, so the next attempt's history check accepts this output (GH-1269)."""
    if not all((base, ours, theirs)) or any(re.search(r"(?m)^(?:<{7}|={7}|>{7}|\|{7})(?: |$)", t)
                                          for t in (base, ours, theirs)):
        raise ValueError("empty changelog or conflict markers")
    first = re.search(r"(?m)^## ", base)
    if first is None:
        raise ValueError("base has no section boundary")
    preamble, history = base[:first.start()], base[first.start():]
    historical_headings = set(re.findall(r"(?m)^## [^\r\n]+", history))
    blocks = {}
    ordered = []
    for text in (ours, theirs):
        if not text.startswith(preamble) or not text.endswith(history):
            raise ValueError("changelog preamble or existing history changed")
        additions = text[len(preamble):len(text) - len(history)]
        # This deliberately narrow resolver does not interpret fenced/HTML Markdown blocks:
        # a heading inside an example must never become a separately sorted release entry.
        if re.search(r"(?m)^[ \t]{0,3}(?:`{3,}|~{3,})", additions):
            raise ValueError("fenced or HTML additions require manual changelog resolution")
        starts = list(re.finditer(r"(?m)^## ", additions))
        if additions and (not starts or starts[0].start() != 0):
            raise ValueError("additions are not complete sections")
        seen = set()
        ordered.append([])
        for i, match in enumerate(starts):
            block = additions[match.start():starts[i + 1].start() if i + 1 < len(starts) else len(additions)]
            heading, newline, body = block.partition("\n")
            date_match = re.fullmatch(r"## (\d{4}-\d{2}-\d{2})(?:[ \t]+[^\r\n]+)?", heading)
            if not date_match or not newline or not body.strip() or not block.endswith("\n"):
                raise ValueError("malformed or empty dated section")
            # Calendar validation is cheap and prevents impossible dates sorting as real entries.
            date.fromisoformat(date_match[1])

            if "<" in heading or "`" in heading or "~" in heading:
                raise ValueError("fenced or HTML additions require manual changelog resolution")

            # GH-1487: Permit only the exact generated full-SHA marker line:
            # <!-- pr:[1-9][0-9]* merge:[0-9a-f]{40} -->
            # strictly at the first non-blank line of the section body.
            # All other HTML comments, raw HTML tags, code fences, conflict markers, or
            # secondary markers anywhere else in the body must raise ValueError.
            body_lines = body.splitlines()
            first_nonblank_idx = None
            for idx, line in enumerate(body_lines):
                if line.strip():
                    first_nonblank_idx = idx
                    break

            for idx, line in enumerate(body_lines):
                stripped_l = line.strip()
                if idx == first_nonblank_idx and re.fullmatch(r"<!-- pr:[1-9][0-9]* merge:[0-9a-f]{40} -->", stripped_l):
                    continue
                if "<!--" in line or "<" in line:
                    raise ValueError("fenced or HTML additions require manual changelog resolution")

            if heading in seen:
                raise ValueError("duplicate heading on one side")
            seen.add(heading)
            if heading in historical_headings:
                raise ValueError("addition repeats an existing heading")
            if heading in blocks and blocks[heading] != block:
                raise ValueError("different additions share the same heading")
            blocks[heading] = block
            ordered[-1].append(block)
    if not blocks:
        raise ValueError("no additive sections extracted")
    return preamble + "".join(b for b in ordered[0] if b not in ordered[1]) + theirs[len(preamble):]


def read_changelog_union(clone: Path) -> str:
    bases = run_git(clone, ["merge-base", "--all", "HEAD", "MERGE_HEAD"])
    if bases.returncode or len(bases.stdout.split()) != 1:
        raise ValueError("CHANGELOG requires one merge base")
    texts = []
    for ref in (bases.stdout.strip(), "HEAD", "MERGE_HEAD"):
        # Binary capture preserves CRLF and all historical bytes; strict UTF-8 rejects ambiguity.
        r = subprocess.run(["git", "show", f"{ref}:CHANGELOG.md"], cwd=clone, capture_output=True)
        if r.returncode or not r.stdout:
            raise ValueError(f"cannot read nonempty CHANGELOG at {ref}")
        texts.append(r.stdout.decode("utf-8"))
    return union_changelog(*texts)


def harness_paths_module(root: Path, source: Optional[Path] = None):
    """Use this installation's shared path policy, including a deployed skill's target copy."""
    import importlib.util
    if source is None:
        bundled = Path(__file__).resolve().parents[4] / "utils" / "py" / "harness_paths.py"
        source = bundled if bundled.is_file() else tool_path(root, "harness_paths.py")
    if not source.is_file():
        return None
    spec = importlib.util.spec_from_file_location("merge_cleanup_harness_paths", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def ledger_repair_paths(clone: Path) -> Set[str]:
    """The conflict paths B1 may repair in `clone`, policy-aware. The resolver and the planning-time
    landing forecast (GH-1452) both read this one set, so they cannot disagree about what B1 repairs."""
    policy = harness_paths_module(clone)
    # Older consumer runtimes retain B1's existing set until their harness is upgraded.
    return set(getattr(policy, "LEDGER_REPAIR_PATHS", {LEDGER_DUMP, LEDGER_DB, *LEDGER_VIEWS, "CHANGELOG.md"}))


def resolve_ledger_conflict(clone: Path, execute: bool) -> Dict[str, Any]:
    """B1 inside a clone with a conflicted merge in progress.

    Returns {"resolved": bool, "handoff": bool, "reason": str, "log": [...], "commit": sha|None,
             "conflict_set": [...]}. In dry-run (`execute` False) it classifies and reports and
    mutates nothing."""
    res: Dict[str, Any] = {"resolved": False, "handoff": False, "reason": "", "log": [], "commit": None, "conflict_set": []}
    ok, paths, err = extract_conflict_set(clone)
    if not ok:
        res.update(handoff=True, reason=err)
        return res
    res["conflict_set"] = sorted(paths)
    if not paths:
        res.update(handoff=True, reason="merge reported a conflict but the unmerged set is empty — refusing to guess")
        return res
    excluded = paths & B1_EXCLUDED
    if excluded:
        res.update(handoff=True, reason=f"conflict in {', '.join(sorted(excluded))} — no resolver for harness telemetry yet")
        return res
    allowed = ledger_repair_paths(clone)
    non_ledger = paths - allowed
    if non_ledger:
        res.update(handoff=True, reason=f"code/doc conflict outside the ledger set: {', '.join(sorted(non_ledger))}")
        return res
    changelog = None
    if "CHANGELOG.md" in paths:
        try:
            changelog = read_changelog_union(clone)
        except (ValueError, OSError) as exc:
            res.update(handoff=True, reason=f"CHANGELOG handoff: {exc}")
            return res
        res["log"].append("CHANGELOG: proven prefix-additive sections; existing history preserved")
    sem = ledger_semantic_check(clone)
    if not sem["ok"]:
        res.update(handoff=True, reason=sem["error"])
        return res
    cls = sem["classification"]
    if cls is None:
        # Only views conflicted; the dump itself is identical on one side. The resolver alone is
        # sufficient — but views regenerate from the dump, so still run the resolver.
        cls = {"disjoint": True, "reasons": [], "keep": "theirs", "replay": [], "gen": (None, None)}
    if not cls["disjoint"]:
        res.update(handoff=True, reason="ledger changes are not disjoint:\n  - " + "\n  - ".join(cls["reasons"]))
        return res
    res["log"].append(f"classification: keep={cls['keep']} generation ours/theirs={cls['gen']} replay={len(cls['replay'])} op(s)")
    if not execute:
        res.update(reason=f"[DRY RUN] B1 would keep the {cls['keep']} side and replay {len(cls['replay'])} roadmap change(s) through the writer, then run the resolver")
        return res

    if changelog is not None:
        try:
            (clone / "CHANGELOG.md").write_bytes(changelog.encode("utf-8"))
        except OSError as exc:
            res.update(reason=f"cannot write CHANGELOG: {exc}")
            return res
        r = run_git(clone, ["add", "--", "CHANGELOG.md"])
        if r.returncode:
            res.update(reason=f"cannot stage CHANGELOG: {r.stderr.strip()}")
            return res

    keep_ref = "--ours" if cls["keep"] == "ours" else "--theirs"
    for f in (LEDGER_DUMP, LEDGER_DB):
        if f in paths:
            r = run_git(clone, ["checkout", keep_ref, "--", f])
            if r.returncode != 0:
                res.update(reason=f"git checkout {keep_ref} {f}: {r.stderr.strip()}")
                return res
    # The dump must be resolved in the index before the writer runs (it reads and rewrites it),
    # and the resolver refuses an unresolved dump anyway.
    r = run_git(clone, ["add", "--", LEDGER_DUMP])
    if r.returncode != 0:
        res.update(reason=f"git add {LEDGER_DUMP}: {r.stderr.strip()}")
        return res
    # Make the kept side's DB match its dump before replaying onto it.
    r = _run(_app(clone) + ["check", "--rebuild"], clone)
    res["log"].append(f"check --rebuild on the kept side: rc={r.returncode}")
    if r.returncode != 0:
        res.update(reason=f"kept side does not rebuild clean: {r.stderr.strip()[:300] or r.stdout.strip()[:300]}")
        return res
    ok, log = replay_ops(clone, cls["replay"])
    res["log"].extend(log)
    if not ok:
        res.update(handoff=True, reason="writer refused during replay: " + (log[-1] if log else "unknown"))
        return res
    r = run_git(clone, ["add", "--", LEDGER_DUMP])
    if r.returncode != 0:
        res.update(reason=f"git add after replay: {r.stderr.strip()}")
        return res
    r = _run(["bash", str(tool_path(clone, "releases-merge-resolve.sh", directory="utils")), "--root", str(clone)], clone)
    res["log"].append(f"releases-merge-resolve.sh: rc={r.returncode}")
    if r.returncode != 0:
        res.update(reason="resolver refused: " + (r.stderr.strip() or r.stdout.strip())[:600])
        return res
    r = _run(_app(clone) + ["check"], clone)
    if r.returncode != 0:
        res.update(reason="releases check red after resolution: " + (r.stderr.strip() or r.stdout.strip())[:400])
        return res
    # `check --rebuild` intentionally leaves the displaced DB as recovery evidence. B1 owns a
    # disposable landing clone, so remove only that exact backup after the complete resolution has
    # passed its final check. Every earlier failure returns above and preserves the evidence.
    backup = clone / f"{LEDGER_DB}.bak"
    try:
        backup.unlink(missing_ok=True)
    except OSError as exc:
        res.update(reason=f"verified resolution but could not remove {backup.name}: {exc}")
        return res
    res["log"].append(f"removed verified rebuild backup: {backup.name}")
    status = run_git(clone, ["status", "--porcelain", "--untracked-files=all"])
    if status.returncode != 0:
        res.update(reason=f"cannot verify landing-clone status: {status.stderr.strip()[:300]}")
        return res
    unexpected = [line for line in status.stdout.splitlines() if line.startswith("?? ")]
    if unexpected:
        res.update(reason="unexpected untracked files after B1: " + ", ".join(line[3:] for line in unexpected))
        return res
    u = run_git(clone, ["ls-files", "-u"])
    if u.returncode != 0 or u.stdout.strip():
        res.update(reason="unmerged entries remain after the resolver: " + u.stdout.strip()[:300])
        return res
    r = run_git(clone, ["commit", "--no-edit", "-q"])
    if r.returncode != 0:
        res.update(reason=f"merge commit failed: {r.stderr.strip()[:300]}")
        return res
    head = run_git(clone, ["rev-parse", "HEAD"]).stdout.strip()
    res.update(resolved=True, commit=head, reason=f"resolved through the writer path; merge commit {head[:10]}")
    return res


def pre_merge_ledger_gate(clone: Path, gh_bin: str = "gh", integration_branch: str = "development") -> Dict[str, Any]:
    """E.6: in a clone where the landing merge completed cleanly, run `check` and
    `roadmap reconcile-state --dry-run`; red on non-zero exit or any `FAIL:` line. `warn:` lines,
    per-row identity skips and `would move` lines are diagnostics, not red."""
    verdict: Dict[str, Any] = {"green": False, "failures": [], "diagnostics": []}
    sem = ledger_semantic_check(clone, integration_branch)
    if not sem["ok"]:
        verdict["failures"].append(f"ledger three-way read failed: {sem['error']}")
    elif sem["changed_both"] and not sem["classification"]["disjoint"]:
        verdict["failures"].append("ledger merged textually but is a semantic conflict:\n  - " + "\n  - ".join(sem["classification"]["reasons"]))
    for label, cmd in (("releases check", _app(clone) + ["check"]),
                       ("roadmap reconcile-state --dry-run", _app(clone) + ["roadmap", "reconcile-state", "--dry-run"])):
        env = dict(os.environ)
        if gh_bin != "gh":
            env["RELEASES_GH_BIN"] = gh_bin
        try:
            r = subprocess.run(cmd, cwd=str(clone), capture_output=True, text=True, check=False, timeout=600, env=env)
        except (OSError, subprocess.TimeoutExpired) as exc:
            verdict["failures"].append(f"{label}: did not run ({exc})")
            continue
        out = (r.stdout + "\n" + r.stderr)
        fails = [l.strip() for l in out.splitlines() if l.strip().startswith("FAIL:")]
        warns = [l.strip() for l in out.splitlines() if l.strip().startswith("warn:") or "would move" in l]
        verdict["diagnostics"].extend(f"{label}: {w}" for w in warns)
        if r.returncode != 0:
            verdict["failures"].append(f"{label}: exit {r.returncode}" + (": " + fails[0] if fails else ": " + (r.stderr.strip() or r.stdout.strip())[-300:]))
        elif fails:
            verdict["failures"].append(f"{label}: {fails[0]}")
    verdict["green"] = not verdict["failures"]
    return verdict


# --- GH-1452: planning-time landing forecast ----------------------------------------------------
# Advice for the dry run of a 3+ PR queue, never a gate: it reads, simulates with `git merge-tree`
# in a clone the caller prepared (network and clone ownership stay in merge_cleanup.py), and writes
# nothing. It does NOT run B1, so "potentially B1-eligible" never means "B1 will repair it".

FORECAST_ASSUMPTIONS = (
    "text-level merge-tree forecast: B1 is not run, so a path marked potentially B1-eligible can still hand off",
    "reconcile commits written after each landing are not simulated and can add conflicts",
    "a B1 repair pushes a new head, which must pass its checks again before it lands (it defers if they do not)",
)


def _merge_tree(clone: Path, a: str, b: str, timeout: int) -> Tuple[int, str, Set[str], str]:
    """`git merge-tree --write-tree` of two commits: (rc, tree, conflicted paths, error).
    rc 0 = clean, 1 = conflicted, anything else = the simulation did not run (never read as clean)."""
    r = _run(["git", "merge-tree", "--write-tree", "--name-only", "--no-messages", a, b], clone, timeout)
    if r.returncode not in (0, 1):
        err_msg = (r.stderr.strip() or r.stdout.strip() or "no output")[:200]
        if "usage: git merge-tree" in err_msg or "unknown option" in err_msg:
            err_msg = f"{err_msg}\ngit merge-tree --write-tree requires git 2.38+ (installed git is older; upgrade git via ppa:git-core/ppa on Ubuntu/Debian)"
        return r.returncode, "", set(), err_msg
    lines = r.stdout.split("\n")
    tree, paths = lines[0].strip(), set()
    for line in lines[1:]:
        if not line.strip():
            break
        paths.add(line.strip())
    if not tree or (r.returncode == 1 and not paths):
        return 2, "", set(), "merge-tree gave an unreadable result"
    return r.returncode, tree, paths, ""


def _split_paths(paths: Set[str], allowed: Set[str]) -> Tuple[List[str], List[str]]:
    """(potentially B1-eligible, needs review): the same path set the resolver uses."""
    eligible = sorted(p for p in paths if p in allowed and p not in B1_EXCLUDED)
    review = sorted(p for p in paths if p not in allowed or p in B1_EXCLUDED)
    return eligible, review


STANDALONE_ASSUMPTION = ("standalone mode: there is no B1 (no ledger), so every conflicting path needs review and a "
                         "conflicting PR is handed off, never repaired")
PASSES_ASSUMPTION = ("passes plan: pass 1 is forecast against the frozen base only; each landing's reconcile commit "
                     "moves the base, so a pass-1 PR that touches the ledger or changelog can still need a B1 repair")
STACKED_ASSUMPTION = ("stacked members {pairs}: their branches share commits that are not on the base. After the "
                      "earlier one is squash-merged, GitHub can mark the later one CONFLICTING even though merge-tree "
                      "here is clean, and re-setting the PR base does not clear it; merge the base into the later "
                      "branch (new head, fresh checks, re-pin)")
HUB_MAX_SHARE = 0.5  # GH-1470: more than half the queue set aside is not a hub pattern; that queue stays `group`


def _fold(clone: Path, base_sha: str, order: List[int], prs: Dict[str, Dict[str, Any]], allowed: Set[str],
          timeout: int) -> Dict[int, Dict[str, Any]]:
    """Cumulative fold of `order` onto `base_sha`: clean steps advance through a synthetic commit, and
    the first conflict or unknown stops it, so every later PR reads `conditional` (never clean)."""
    out: Dict[int, Dict[str, Any]] = {}
    cur: str = base_sha
    stopped: Optional[Tuple[int, str]] = None
    for n in order:
        e = prs[str(n)]
        if stopped is not None:
            out[n] = {"state": "conditional", "after": stopped[0], "why": stopped[1]}
            continue
        if e["status"] != "ok":
            out[n] = {"state": "unknown"}
            stopped = (n, "unknown")
            continue
        rc, tree, paths, err = _merge_tree(clone, cur, e["head"], timeout)
        if rc == 0:
            c = _run(["git", "-c", "user.name=merge-cleanup", "-c", "user.email=merge-cleanup@local",
                      "commit-tree", tree, "-p", cur, "-p", e["head"], "-m", f"forecast fold #{n}"], clone, timeout)
            if c.returncode != 0 or not c.stdout.strip():
                out[n] = {"state": "unknown", "reason": "synthetic fold commit failed"}
                stopped = (n, "unknown")
                continue
            cur = c.stdout.strip()
            out[n] = {"state": "clean"}
        elif rc == 1:
            eligible, review = _split_paths(paths, allowed)
            out[n] = {"state": "conflict", "b1_eligible": eligible, "needs_review": review}
            stopped = (n, "conflict")
        else:
            out[n] = {"state": "unknown", "reason": err}
            stopped = (n, "unknown")
    return out


def _conflict_hubs(order: List[int], prs: Dict[str, Dict[str, Any]], pairs: List[Dict[str, Any]],
                   hard_deps: Dict[int, Set[int]]) -> Dict[str, List[int]]:
    """GH-1470: the PRs to set aside so the rest have no pairwise conflict. `base` conflict alone against
    the base. `greedy` are then picked one at a time by highest remaining conflict degree (ties: the
    later PR in sequence, so the earlier one keeps its place); that is a heuristic, not a proven minimum.
    `dependents` hard-depend on a set-aside PR, so they cannot land before it."""
    base = [n for n in order if (prs[str(n)]["alone"] or {}).get("conflict")]
    aside = set(base)
    edges = [(p["a"], p["b"]) for p in pairs]
    greedy: List[int] = []
    while True:
        degree: Dict[int, int] = {}
        for a, b in edges:
            if a not in aside and b not in aside:
                degree[a] = degree.get(a, 0) + 1
                degree[b] = degree.get(b, 0) + 1
        if not degree:
            break
        pick = max(degree, key=lambda n: (degree[n], order.index(n)))
        greedy.append(pick)
        aside.add(pick)
    dependents: List[int] = []
    changed = True
    while changed:
        changed = False
        for n in order:
            if n not in aside and set(hard_deps.get(n) or ()) & aside:
                dependents.append(n)
                aside.add(n)
                changed = True
    return {"base": base, "greedy": sorted(greedy, key=order.index), "dependents": sorted(dependents, key=order.index),
            "clean_set": [n for n in order if n not in aside]}


def landing_forecast(clone: Path, base_sha: str, order: List[int], heads: Dict[int, str],
                     unknown: Optional[Dict[int, str]] = None, consumed: Optional[Dict[int, int]] = None,
                     timeout: int = 120, hard_deps: Optional[Dict[int, Set[int]]] = None,
                     standalone: bool = False) -> Dict[str, Any]:
    """Conflict forecast for a queue, in `clone` (objects only; no working tree needed).

    `heads` maps every PR in `order` to its pinned head, which the caller already fetched and verified
    for every PR not in `unknown` (PR -> reason it could not be fetched or verified). `consumed` maps a
    PR to repairs already recorded for it. Each PR is simulated alone against `base_sha`, each pair of
    members against each other, and cumulatively in `order`, advancing only through clean steps; a
    conflicted merge-tree result is not a resolved landing, so the fold stops at the first conflict and
    later PRs read `conditional`. Any failed or unverifiable step is `unknown`, which withholds the
    recommendation rather than letting it fall through to `direct`.

    GH-1470: when PRs conflict, the conflict hubs are named (`_conflict_hubs`; `hard_deps` maps a PR to
    the queue members it hard-depends on) and the fold is run again over the remaining members. If that
    set folds clean and the set-aside PRs are at most HUB_MAX_SHARE of the queue, `passes` holds the two
    `--prs` lists of a clean-first landing; the recommendation itself stays `direct`.

    GH-1662: `standalone` (a repository without the ledger) has no B1, so nothing is repairable: the
    repair-path set is empty, every conflicting path needs review, and a conflict hands off."""
    unknown = dict(unknown or {})
    consumed = consumed or {}
    allowed = set() if standalone else ledger_repair_paths(clone)
    prs: Dict[str, Dict[str, Any]] = {}
    for n in order:
        prs[str(n)] = {"head": heads.get(n), "repairs_consumed": int(consumed.get(n, 0)),
                       "status": "unknown" if (n in unknown or not heads.get(n)) else "ok",
                       "reason": unknown.get(n, "" if heads.get(n) else "no pinned head"),
                       "alone": None, "sequence": None}
    # (a) each PR alone against the frozen base
    for n in order:
        e = prs[str(n)]
        if e["status"] != "ok":
            continue
        rc, _tree, paths, err = _merge_tree(clone, base_sha, e["head"], timeout)
        if rc not in (0, 1):
            e["status"], e["reason"] = "unknown", f"merge-tree failed: {err}"
            continue
        eligible, review = _split_paths(paths, allowed)
        e["alone"] = {"conflict": rc == 1, "b1_eligible": eligible, "needs_review": review}
    # (b) each pair of members, to surface overlap between PRs that each merge cleanly alone
    pairs: List[Dict[str, Any]] = []
    pair_unknown: List[Dict[str, Any]] = []
    ok_nums = [n for n in order if prs[str(n)]["status"] == "ok"]
    for i, a in enumerate(ok_nums):
        for b in ok_nums[i + 1:]:
            rc, _tree, paths, err = _merge_tree(clone, prs[str(a)]["head"], prs[str(b)]["head"], timeout)
            if rc == 1:
                eligible, review = _split_paths(paths, allowed)
                pairs.append({"a": a, "b": b, "b1_eligible": eligible, "needs_review": review})
            elif rc != 0:
                pair_unknown.append({"a": a, "b": b, "reason": err})
    # GH-1470: stacked members, i.e. a pair whose merge base is not on the base, so one carries the
    # other's commits. Advisory only (a blind-spot line); a failed check is named, never read as "not stacked".
    stacked: List[str] = []
    for i, a in enumerate(ok_nums):
        for b in ok_nums[i + 1:]:
            mb = _run(["git", "merge-base", prs[str(a)]["head"], prs[str(b)]["head"]], clone, timeout)
            if mb.returncode == 1 and not mb.stdout.strip():
                continue  # unrelated histories share nothing
            on_base = (_run(["git", "merge-base", "--is-ancestor", mb.stdout.strip(), base_sha], clone, timeout)
                       if mb.returncode == 0 and mb.stdout.strip() else None)
            if on_base is None or on_base.returncode not in (0, 1):
                stacked.append(f"#{a}/#{b} (check did not run)")
            elif on_base.returncode == 1:
                stacked.append(f"#{a}/#{b}")
    # (c) cumulative fold in sequence order; clean steps advance through a synthetic commit
    for n, seq_state in _fold(clone, base_sha, order, prs, allowed, timeout).items():
        prs[str(n)]["sequence"] = seq_state
    # per-PR churn risk: low (no conflict), medium (conflicts only on potentially B1-eligible paths),
    # high (any needs-review path, or a PR that already used a repair and conflicts with the base again)
    for n in order:
        e = prs[str(n)]
        seq = e["sequence"] or {}
        alone = e["alone"] or {}
        conflicted = bool(alone.get("conflict")) or seq.get("state") == "conflict"
        review = bool(alone.get("needs_review")) or bool(seq.get("needs_review"))
        for p in pairs:
            if n in (p["a"], p["b"]):
                conflicted = True
                review = review or bool(p["needs_review"])
        e["conflicted"], e["code_overlap"] = conflicted, review
        if e["status"] == "unknown" or seq.get("state") == "unknown":
            e["churn_risk"] = "unknown"
        elif review or (alone.get("conflict") and e["repairs_consumed"] >= 1):
            e["churn_risk"] = "high"
        else:
            e["churn_risk"] = "medium" if conflicted else "low"
    incomplete = [n for n in order if prs[str(n)]["churn_risk"] == "unknown"]
    conflicted_nums = [n for n in order if prs[str(n)]["conflicted"]]
    repeat = [n for n in order if (prs[str(n)]["alone"] or {}).get("conflict") and prs[str(n)]["repairs_consumed"] >= 1]
    review_nums = [n for n in order if prs[str(n)]["code_overlap"]]
    fmt = lambda nums: ", ".join(f"#{n}" for n in nums)
    # GH-1470: name the hubs, fold the rest again, and count both. Only a complete forecast gets this:
    # an unknown member or pair could hide a conflict, so the clean set would not be known to be clean.
    hubs: Optional[Dict[str, Any]] = None
    passes: Optional[List[List[int]]] = None
    if conflicted_nums and not (incomplete or pair_unknown):
        hubs = _conflict_hubs(order, prs, pairs, hard_deps or {})
        clean_fold = _fold(clone, base_sha, hubs["clean_set"], prs, allowed, timeout)
        bad = next((n for n in hubs["clean_set"] if clean_fold[n]["state"] != "clean"), None)
        hubs["fold"] = {"state": "clean"} if bad is None else dict(clean_fold[bad], at=bad)
        hubs["members"] = [n for n in order if n in set(hubs["base"]) | set(hubs["greedy"])]
        hubs["later"] = [n for n in order if n not in hubs["clean_set"]]
    if incomplete or pair_unknown:
        bits = [f"#{n} ({prs[str(n)]['reason'] or (prs[str(n)]['sequence'] or {}).get('reason') or 'not simulated'})" for n in incomplete]
        bits += [f"pair #{p['a']}/#{p['b']} ({p['reason']})" for p in pair_unknown]
        rec, reason = None, "forecast incomplete, no recommendation: " + "; ".join(bits)
    elif hubs and hubs["fold"]["state"] == "unknown":
        rec, reason = None, f"forecast incomplete, no recommendation: clean-set fold did not run at #{hubs['fold']['at']} ({hubs['fold'].get('reason') or 'not simulated'})"
    elif review_nums:
        rec, reason = "group", f"conflicts on code, excluded or unclassified paths ({fmt(review_nums)}); one reviewed resolution beats repeating it per PR"
    elif repeat:
        rec, reason = "group", f"{fmt(repeat)} already used a repair and conflict again"
    elif hubs and hubs["fold"]["state"] != "clean":
        rec, reason = "group", (f"{len(hubs['members'])} conflict hub(s) ({fmt(hubs['members'])}); "
                                f"{len(hubs['clean_set'])} of {len(order)} PRs are clean once they are set aside, "
                                f"but that set still conflicts in sequence at #{hubs['fold']['at']}; "
                                "one combined resolution beats repeated repairs")
    elif hubs and len(hubs["later"]) > HUB_MAX_SHARE * len(order):
        rec, reason = "group", (f"{len(hubs['later'])} of {len(order)} PRs would have to wait for a second pass "
                                f"({len(hubs['members'])} conflict hub(s); {len(hubs['clean_set'])} clean); "
                                "the conflicts are spread across the queue, not held by a few hubs")
    elif len(conflicted_nums) >= 3:
        rec, passes = "direct", [list(hubs["clean_set"]), list(hubs["later"])]
        reason = (f"{len(hubs['members'])} conflict hub(s) ({fmt(hubs['members'])}); "
                  f"{len(hubs['clean_set'])} of {len(order)} PRs are clean once they are set aside "
                  "and fold clean in sequence; land those first, then the hub(s)")
    elif conflicted_nums:
        rec, reason = "direct", f"{len(conflicted_nums)} conflict(s) ({fmt(conflicted_nums)}), all on potentially B1-eligible paths"
    else:
        rec, reason = "direct", "no conflicts found"
    deferrals = sum(1 for n in order if (prs[str(n)]["alone"] or {}).get("conflict"))
    result = {"version": 1, "base_sha": base_sha, "order": list(order), "prs": prs, "pairs": pairs,
              "pair_unknown": pair_unknown, "repair_deferrals": deferrals,
              "hubs": hubs, "passes": passes, "recommendation": rec, "reason": reason,
              "stacked": stacked,
              "assumptions": list(FORECAST_ASSUMPTIONS) + ([STANDALONE_ASSUMPTION] if standalone else [])
              + ([PASSES_ASSUMPTION] if passes else [])
              + ([STACKED_ASSUMPTION.format(pairs=", ".join(stacked))] if stacked else [])}
    if standalone:  # GH-1662: a key only a standalone forecast carries, so a Forge snapshot is byte-identical
        result["standalone"] = True
    return result


def propose_groups(clone: Path, fc: Dict[str, Any], files: Dict[int, Set[str]],
                   hard_deps: Optional[Dict[int, Set[int]]] = None, timeout: int = 120) -> Dict[str, Any]:
    """GH-1894: advisory landing groups from a finished `landing_forecast` result, in the same clone.

    Coupling is a hard dependency between queue members, or a shared touched file outside the B1 path set and
    B1_EXCLUDED (the ledger and changelog files most PRs touch would otherwise couple every PR). Each coupled
    component sets aside its conflict hubs with `_conflict_hubs` (the forecast's own rule); the rest is re-split,
    and each part is folded on its own: a part of 2+ members whose every step reads clean is a group, a single
    member is direct, a conflicting step holds that member (and waits its hard dependents) and the remainder is
    re-split again. An incomplete forecast, or an unknown fold step, proposes no group for what it covers."""
    order = [int(n) for n in fc.get("order") or []]
    prs = fc.get("prs") or {}
    deps = {n: {int(d) for d in (hard_deps or {}).get(n) or ()} & set(order) for n in order}
    out: Dict[str, Any] = {"base_sha": fc.get("base_sha") or "", "groups": [], "direct": [], "held": [],
                           "waiting": [], "incomplete": None, "incomplete_parts": []}
    if not fc.get("recommendation") and str(fc.get("reason") or "").startswith("forecast incomplete"):
        out["incomplete"] = fc.get("reason")
        return out
    if any(prs[str(n)].get("status") != "ok" for n in order) or fc.get("pair_unknown"):
        out["incomplete"] = fc.get("reason") or "forecast incomplete"
        return out
    excluded = ledger_repair_paths(clone) | B1_EXCLUDED
    coupled: Dict[Tuple[int, int], List[str]] = {}
    for i, a in enumerate(order):
        for b in order[i + 1:]:
            why = []
            if a in deps[b]:
                why.append(f"#{b} depends on #{a}")
            if b in deps[a]:
                why.append(f"#{a} depends on #{b}")
            shared = sorted((set(files.get(a) or ()) & set(files.get(b) or ())) - excluded)
            if shared:
                why.append(f"#{a} and #{b} share {', '.join(shared[:5])}{' …' if len(shared) > 5 else ''}")
            if why:
                coupled[(a, b)] = why
    pair_paths = {(p["a"], p["b"]): (p.get("needs_review") or []) + (p.get("b1_eligible") or [])
                  for p in fc.get("pairs") or []}
    allowed = ledger_repair_paths(clone)

    def components(members: List[int]) -> List[List[int]]:
        left, parts = [n for n in order if n in members], []
        while left:
            part, stack = [], [left[0]]
            while stack:
                n = stack.pop()
                if n in part:
                    continue
                part.append(n)
                stack += [m for m in left if m not in part and ((n, m) in coupled or (m, n) in coupled)]
            part.sort(key=order.index)
            parts.append(part)
            left = [n for n in left if n not in part]
        return parts

    def wait_on(removed: Set[int], members: List[int]) -> List[int]:
        waiting, changed = [], True
        while changed:
            changed = False
            for n in members:
                if n not in removed and n not in waiting and deps[n] & (removed | set(waiting)):
                    waiting.append(n)
                    changed = True
        return sorted(waiting, key=order.index)

    def settle(part: List[int]) -> None:
        if len(part) == 1:
            out["direct"].append(part[0])
            return
        fold = _fold(clone, out["base_sha"], part, prs, allowed, timeout)
        bad = next((n for n in part if fold[n]["state"] != "clean"), None)
        if bad is None:
            heads = {n: prs[str(n)]["head"] for n in part}
            why = [w for (a, b), ws in coupled.items() if a in part and b in part for w in ws]
            out["groups"].append({"members": list(part), "heads": heads, "coupling": why})
            return
        if fold[bad]["state"] != "conflict":
            out["incomplete_parts"].append({"members": list(part),
                                            "reason": f"fold did not run at #{bad} ({fold[bad].get('reason') or 'unknown'})"})
            return
        paths = (fold[bad].get("needs_review") or []) + (fold[bad].get("b1_eligible") or [])
        out["held"].append({"pr": bad, "reason": f"conflicts in the group fold on {', '.join(paths) or 'unreadable paths'}"})
        waits = wait_on({bad}, part)
        out["waiting"] += [{"pr": n, "reason": f"hard-depends on held #{bad}"} for n in waits]
        for sub in components([n for n in part if n != bad and n not in waits]):
            settle(sub)

    for comp in components(order):
        if len(comp) == 1:
            out["direct"].append(comp[0])
            continue
        comp_pairs = [p for p in fc.get("pairs") or [] if p["a"] in comp and p["b"] in comp]
        hubs = _conflict_hubs(comp, prs, comp_pairs, deps)
        for n in hubs["base"]:
            alone = prs[str(n)].get("alone") or {}
            paths = (alone.get("needs_review") or []) + (alone.get("b1_eligible") or [])
            out["held"].append({"pr": n, "reason": f"conflicts with the base on {', '.join(paths) or 'unreadable paths'}"})
        for n in hubs["greedy"]:
            with_ = [f"#{b if a == n else a} ({', '.join(pp) or 'paths unread'})" for (a, b), pp in pair_paths.items()
                     if n in (a, b) and a in comp and b in comp]
            out["held"].append({"pr": n, "reason": "conflicts with " + "; ".join(with_)})
        aside = set(hubs["base"]) | set(hubs["greedy"])
        out["waiting"] += [{"pr": n, "reason": "hard-depends on held "
                            + ", ".join(f"#{d}" for d in sorted(deps[n] & (aside | set(hubs['dependents'])), key=order.index))}
                           for n in hubs["dependents"]]
        for part in components(hubs["clean_set"]):
            settle(part)
    out["direct"].sort(key=order.index)
    out["held"].sort(key=lambda h: order.index(h["pr"]))
    out["waiting"].sort(key=lambda h: order.index(h["pr"]))
    out["groups"].sort(key=lambda g: order.index(g["members"][0]))
    return out
