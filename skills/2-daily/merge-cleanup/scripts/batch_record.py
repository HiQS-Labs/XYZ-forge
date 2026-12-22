"""batch_record.py — GH-1064: the durable record of one multi-PR landing batch.

One JSON file per batch under the primary's coordinator directory (beside the per-PR attempt
records), mirrored into one `merge-batch` GitHub issue. The script owns only the marked block of
that issue; every other section is the caller's and is never rewritten after creation.

The record answers two separate questions:
  qa_pending  — has anything landed that no recorded sweep verdict covers?  (drives exit 4)
  continuable — is any planned PR still not landed-and-reconciled?          (drives --resume)

GitHub calls go through the `gh(args, cwd)` callable the driver passes in (merge_cleanup._gh), so
this module has no wrapper of its own and never imports the driver.
"""

import importlib.util
import json
import os
import shlex
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import attempt_record

LABEL = "merge-batch"
START = "<!-- merge-batch:script:start -->"
END = "<!-- merge-batch:script:end -->"
VERDICTS = ("clean", "findings", "deferred")
NO_SWEEP_COMMAND = ("No sweep command declared for this repo; declare `qualification` in its "
                    "`.merge-cleanup.json` (merge-cleanup SKILL.md, Project merge policy)")
FULL_GATE = "validate.sh --parallel 4"
CALLER_SECTIONS = (
    "## Strategy and sequence review\n<!-- groups/order, PR/head/base/candidate SHAs, CI checkpoints, rollback; "
    "for 3+ PRs: author/reviewer model identities, relay receipt and finding dispositions (GH-1066) -->\n\n",
    "## Problems\n\n",
    "## Ad-hoc fixes & pivots\n\n",
    "## Findings\n\n",
    "## Regression sweep (debug-mantra)\n- [ ] <!-- post-merge review (/review-merged-xyz): summary and link to its report comment; a clean sweep records what ran -->\n\n",
    "## Post-deployment carry-overs\n- [ ] <!-- verbatim items, attributed to #PR / #issue -->\n",
)


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _strip_marks(obj: Any) -> Any:
    """Drop the one-shot intent markers before persisting (`_touched`, `_verdict_touched`,
    `_sweep_touched`, `_refreshed`, `_landing_plan_touched`, `_allowlist_touched`) — they describe THIS save's intentional writes only."""
    if isinstance(obj, dict):
        return {k: _strip_marks(v) for k, v in obj.items()
                if k not in ("_touched", "_verdict_touched", "_sweep_touched", "_refreshed", "_landing_plan_touched", "_allowlist_touched")}
    if isinstance(obj, list):
        return [_strip_marks(v) for v in obj]
    return obj


def _dir(primary: Path, origin: str) -> Path:
    return attempt_record.record_path(primary, origin, 0).parent


def _files(pr: Dict[str, Any]) -> List[str]:
    out = set()
    for f in pr.get("files") or []:
        if isinstance(f, dict) and f.get("path"):
            out.add(f["path"])
        elif isinstance(f, str):
            out.add(f)
    return sorted(out)


def _row(pos: int, pr: Dict[str, Any]) -> Dict[str, Any]:
    return {"pos": pos, "pr": pr["number"], "title": pr.get("title") or "", "files": _files(pr),
            "hard": list(pr.get("_hard_deps") or []),
            "soft": {str(k): v for k, v in (pr.get("_soft_reasons") or {}).items()}}


def new(primary: Path, origin: str, integration: str, ordered: List[Dict[str, Any]]) -> Dict[str, Any]:
    key = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + f"-{ordered[0]['number']}"
    rec = {"schema": 1, "repo": origin, "integration": integration, "created": _now(),
           "issue": None, "issue_url": "", "issue_error": "",
           "landing_plan": None,
           "planned": [_row(i + 1, pr) for i, pr in enumerate(ordered)],
           "outcomes": {str(pr["number"]): {"status": "unattempted"} for pr in ordered},
           "landed_order": [], "sweep_inputs": {}, "verdict": None,
           "path": str(_dir(primary, origin) / f"batch-{key}.json")}
    save(rec)
    return rec


def extend(rec: Dict[str, Any], ordered: List[Dict[str, Any]]) -> None:
    """A resumed queue may include a PR opened since the batch began: append it as a new row.
    GH-1140/#1075/#1073: a known PR whose branch changed between runs (a repair, a rebase, extra
    commits) must not keep its stale captured metadata — refresh title/files/hard/soft from the
    discovery data this call already receives. Order and outcomes are untouched. `_refreshed`
    marks the row as an intentional fresh write for save()'s merge rule. Empty discovery data
    never blanks a known row."""
    known = {row["pr"]: row for row in rec["planned"]}
    for pr in ordered:
        row = known.get(pr["number"])
        if row is None:
            rec["planned"].append(_row(len(rec["planned"]) + 1, pr))
            rec["outcomes"].setdefault(str(pr["number"]), {"status": "unattempted"})
            continue
        fresh_files = _files(pr)
        if not fresh_files:
            continue
        row["title"] = pr.get("title") or row.get("title") or ""
        row["files"] = fresh_files
        # valid discovery carries an authoritative dependency answer, empty included — stale
        # annotations must not survive a refresh the way a failed (empty) file list must
        row["hard"] = list(pr.get("_hard_deps") or [])
        row["soft"] = {str(k): v for k, v in (pr.get("_soft_reasons") or {}).items()}
        row["_refreshed"] = True
    save(rec)


_PLACEHOLDER = "unattempted"


def _merge_outcome(disk: Dict[str, Any], mine: Dict[str, Any]) -> Dict[str, Any]:
    """Per-PR field merge. Only fields the saving writer intentionally set this turn (`_touched`,
    recorded by set_outcome) are applied; every other field keeps the durable on-disk value, so a
    stale snapshot's carried `reconcile="failed: ..."` cannot overwrite a newer `reconcile="ok"`.
    Within touched fields, `merged` status is still never downgraded (GH-1074) and a concrete
    value beats the placeholder."""
    merged = {k: v for k, v in disk.items() if not k.startswith("_")}
    touched = set(mine.get("_touched") or [])
    for k in touched:
        v = mine.get(k)
        if k == "status":
            if disk.get("status") == "merged":
                continue
            if v and v != _PLACEHOLDER:
                merged[k] = v
            continue
        if v or v == 0:
            merged[k] = v
    merged.setdefault("status", _PLACEHOLDER)
    return merged


def _merge_records(disk: Dict[str, Any], mine: Dict[str, Any]) -> Dict[str, Any]:
    """GH-1140/#1072: merge the saving writer's record with the on-disk record so a stale snapshot
    cannot erase another writer's durable updates, while intentional fresh writes survive:
    - outcomes merge per PR at field level (concrete beats placeholder; merged never downgraded);
    - planned rows merge per PR — a row the current writer refreshed this turn (`_refreshed`,
      stripped before persisting) wins, otherwise the on-disk row wins; another writer's new rows
      are kept;
    - landed_order unions; verdict/sweep_inputs are intentional replacements, newest write time
      wins; issue identity fills from disk when the writer never saw it."""
    out = dict(mine)
    out["outcomes"] = dict(mine.get("outcomes") or {})
    for n, o in (disk.get("outcomes") or {}).items():
        if n not in out["outcomes"]:
            out["outcomes"][n] = o
    for n, o in list(out["outcomes"].items()):
        d = (disk.get("outcomes") or {}).get(n)
        if isinstance(d, dict):
            out["outcomes"][n] = _merge_outcome(d, o)

    disk_rows = {r.get("pr"): r for r in (disk.get("planned") or []) if isinstance(r, dict)}
    planned, seen = [], set()
    for r in (mine.get("planned") or []):
        d = disk_rows.get(r.get("pr"))
        if isinstance(d, dict) and not r.get("_refreshed"):
            planned.append(_strip_marks(d))
        else:
            planned.append(_strip_marks(r))
        seen.add(r.get("pr"))
    for pr, d in disk_rows.items():
        if pr not in seen:
            planned.append(_strip_marks(d))
    out["planned"] = planned

    # durable landing sequence is the base; only genuinely-new entries append — a stale subset
    # must not move retained landings ahead of it (the sweep range reads first/last, B order)
    order = [n for n in (disk.get("landed_order") or [])]
    for n in (mine.get("landed_order") or []):
        if n not in order:
            order.append(n)
    out["landed_order"] = order

    # verdict/sweep_inputs/landing_plan are intentional replacements by their owning mutators — an intent
    # marker decides, so a same-second stale snapshot cannot resurrect the replaced value
    if isinstance(disk.get("verdict"), dict) and not mine.get("_verdict_touched"):
        out["verdict"] = disk["verdict"]      # a carried (unmarked) verdict never beats durable
    if isinstance(disk.get("sweep_inputs"), dict) and not mine.get("_sweep_touched"):
        out["sweep_inputs"] = disk["sweep_inputs"]
    if isinstance(disk.get("landing_plan"), dict) and not mine.get("_landing_plan_touched"):
        out["landing_plan"] = disk["landing_plan"]
    if isinstance(disk.get("allowlist"), dict) and not mine.get("_allowlist_touched"):
        out["allowlist"] = disk["allowlist"]

    for k in ("issue", "issue_url"):
        if not out.get(k) and disk.get(k):
            out[k] = disk[k]
    return _strip_marks(out)


def save(rec: Dict[str, Any]) -> None:
    path = Path(rec["path"])
    with attempt_record.RecordLock(path):
        disk = None
        if path.exists():
            try:
                disk = json.loads(path.read_text())
            except (OSError, ValueError):
                disk = None
        if isinstance(disk, dict) and disk.get("repo") == rec.get("repo"):
            merged = _merge_records(disk, rec)
            rec.clear()
            rec.update(merged)  # long-lived holders (the driver's batch) see the merged state
        else:
            stripped = _strip_marks(rec)
            rec.clear()
            rec.update(stripped)
        attempt_record.save(path, rec)


def refresh_row(rec: Dict[str, Any], pr: int, files: List[str]) -> None:
    """GH-1140/#1073 (in-run shape): a repair changed this PR's file set — refresh the captured
    row (marked as an intentional write for save()'s merge rule). Order/outcomes untouched."""
    if not files:
        return
    for row in rec["planned"]:
        if row["pr"] == pr:
            row["files"] = sorted(files)
            row["_refreshed"] = True
    save(rec)


def landed(rec: Dict[str, Any]) -> List[int]:
    """Landing order, plus any outcome that records a merge but is missing from it (GH-1074: a record
    saved without `landed_order` must never read as "nothing landed" and skip QA)."""
    order = list(rec.get("landed_order") or [])
    for n, o in (rec.get("outcomes") or {}).items():
        if (o.get("status") == "merged" or o.get("merge_oid")) and int(n) not in order:
            order.append(int(n))
    return order


def qa_pending(rec: Dict[str, Any]) -> bool:
    got = set(landed(rec))
    return bool(got) and got != set((rec.get("verdict") or {}).get("covers") or [])


def row_done(o: Dict[str, Any]) -> bool:
    """A planned PR is finished when it closed, or merged and reconciled."""
    status = o.get("status") or ""
    return status == "closed" or status.startswith("closed:") or (status == "merged" and o.get("reconcile") == "ok")


def continuable(rec: Dict[str, Any]) -> bool:
    return any(not row_done(rec["outcomes"].get(str(row["pr"]), {})) for row in rec["planned"])


def find_unfinished(primary: Path, origin: str, integration: str, prs: List[int],
                    need_qa: bool = False) -> Optional[Dict[str, Any]]:
    """Newest unfinished batch for this repo + integration branch. A non-empty `prs` must overlap
    its planned PRs; an empty one (OPEN-only discovery after everything landed) matches on repo +
    integration alone. `need_qa` restricts the match to batches whose QA is pending."""
    for rec in unfinished_batches(primary, origin, integration):
        if prs and not set(prs) & {row.get("pr") for row in rec.get("planned", [])}:
            continue
        if qa_pending(rec) if need_qa else (qa_pending(rec) or continuable(rec)):
            return rec
    return None


def all_batches(primary: Path, origin: str, integration: str) -> List[Dict[str, Any]]:
    """Every batch record for this repo + integration, newest first, finished or not."""
    d = _dir(primary, origin)
    out = []
    for path in sorted(d.glob("batch-*.json"), reverse=True):
        try:
            rec = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        if not isinstance(rec, dict) or rec.get("integration") != integration or rec.get("repo") != origin:
            continue
        rec["path"] = str(path)
        out.append(rec)
    return out


def unfinished_batches(primary: Path, origin: str, integration: str) -> List[Dict[str, Any]]:
    """All unfinished batches (QA pending or continuable) for this repo + integration, newest
    first. (GH-1154 follow-up: a resume-time recovery pass for unrecorded merges would iterate these.)"""
    return [rec for rec in all_batches(primary, origin, integration) if qa_pending(rec) or continuable(rec)]


def is_batch(rec: Dict[str, Any], batch_id: str) -> bool:
    """GH-1757/GH-1780: a batch is named by its record stem, with or without the `batch-` prefix."""
    return Path(rec["path"]).stem in (batch_id, f"batch-{batch_id}")


def set_outcome(rec: Dict[str, Any], pr: int, status: Optional[str] = None,
                merge_oid: Optional[str] = None, reconcile: Optional[str] = None,
                rung: Optional[str] = None, rung_oid: Optional[str] = None) -> None:
    o = rec["outcomes"].setdefault(str(pr), {"status": "unattempted"})
    touched = set(o.get("_touched") or [])
    if status is not None and o.get("status") != "merged":  # GH-1074: a merge is never downgraded
        o["status"] = status
        touched.add("status")
    if merge_oid is not None:
        o["merge_oid"] = merge_oid
        touched.add("merge_oid")
    if reconcile is not None:
        o["reconcile"] = reconcile
        touched.add("reconcile")
    for k, v in (("rung", rung), ("rung_oid", rung_oid)):  # GH-1656: the landing rung and the commit it published
        if v is not None:
            o[k] = v
            touched.add(k)
    o["_touched"] = sorted(touched)  # GH-1140: these fields are intentional THIS turn — the
    if status == "merged" and pr not in rec.setdefault("landed_order", []):  # save merge applies
        rec["landed_order"].append(pr)                                       # them, carried values do not
    save(rec)


def set_landing_plan(rec: Dict[str, Any], decision: str, reason: str, prs: List[int],
                     forecast: Optional[Dict[str, Any]] = None) -> None:
    """Record an intentional landing plan decision (GH-1066) for queues of 3+ PRs.

    GH-1452: `forecast` is the optional comparison against the planning-time landing forecast
    (state match|override|no-recommendation, recommendation, stale flag and reasons). It is advice
    about the decision, never the decision itself; omitted, the record is exactly what it was."""
    rec["landing_plan"] = {
        "decision": str(decision).strip(),
        "reason": str(reason).strip(),
        "decided_at": _now(),
        "prs": sorted(int(p) for p in prs),
    }
    if forecast:
        rec["landing_plan"]["forecast"] = forecast
    rec["_landing_plan_touched"] = True
    save(rec)


def set_allowlist(rec: Dict[str, Any], pins: Dict[int, str]) -> None:
    """GH-1226: the operator's --prs list and the head each PR was pinned to by the dry run. A resume
    with a narrowed --prs adds to the record (latest pin wins), so earlier landings stay listed."""
    merged = {int(n): sha for n, sha in (rec.get("allowlist") or {}).items()}
    merged.update(pins)
    rec["allowlist"] = {str(n): sha for n, sha in sorted(merged.items())}
    rec["_allowlist_touched"] = True
    save(rec)


# --- the issue -----------------------------------------------------------------------------------

def _cell(text: str) -> str:
    return (text or "").replace("|", "\\|").replace("\n", " ")


def script_block(rec: Dict[str, Any]) -> str:
    lines = [START]
    lp = rec.get("landing_plan")
    if lp and isinstance(lp, dict):
        prs_str = ", ".join(f"#{n}" for n in (lp.get("prs") or [])) or "none"
        lines += [
            "## Landing decision (GH-1066)",
            f"- Plan: `{lp.get('decision', '—')}`",
            f"- Reason: {_cell(lp.get('reason') or '—')}",
            f"- Decided: `{lp.get('decided_at') or '—'}` for PRs {prs_str}",
        ]
        fc = lp.get("forecast")
        if isinstance(fc, dict):  # GH-1452: how the explicit decision compares with the planning-time forecast
            stale = f"; stale: {_cell('; '.join(fc.get('stale_reasons') or []))}" if fc.get("stale") else ""
            lines.append(f"- Forecast (GH-1452): `{fc.get('state', '—')}`, recommended `{fc.get('recommendation') or 'none'}`{stale}")
        lines.append("")
    allow = rec.get("allowlist")
    if allow and isinstance(allow, dict):
        lines += [
            "## Allowlist (--prs, GH-1226)",
            "- Only these PRs may land, each at the head the dry run pinned: "
            + ", ".join(f"#{n} @ `{(sha or '')[:10]}`" for n, sha in allow.items()),
            "",
        ]
    lines += [
        "## Merge sequence",
        "_Planned order from Phase 4. This block is maintained by merge-cleanup; edits inside it are replaced._", "",
        "| # | PR | depends on | file overlap with | status | merge commit | reconcile |",
        "|---|----|------------|-------------------|--------|--------------|-----------|",
    ]
    for row in rec["planned"]:
        o = rec["outcomes"].get(str(row["pr"]), {})
        hard = ", ".join(f"#{d}" for d in row["hard"]) or "—"
        soft = "; ".join(f"#{k}: {', '.join(v)}" for k, v in row["soft"].items()) or "—"
        oid = (o.get("merge_oid") or "")[:10] or "—"
        status = o.get("status", "unattempted")
        if status == "merged" and o.get("rung") and o.get("rung_oid") and o.get("rung_oid") == o.get("merge_oid"):
            status = f"merged ({o['rung']} rung)"  # GH-1656: only for the exact commit the rung published
        lines.append(f"| {row['pos']} | #{row['pr']} {_cell(row['title'])} | {hard} | {_cell(soft)} | "
                     f"{_cell(status)} | {oid} | {_cell(o.get('reconcile') or '—')} |")
    s = rec.get("sweep_inputs") or {}
    lines += ["", "## Sweep inputs"]
    if not s:
        lines.append("- No landings yet.")
    else:
        lines.append(f"- Merged range: `{s['range']}`")
        shared = s.get("shared_files") or {}
        lines.append("- Files touched by 2+ landed PRs: " + (
            "; ".join(f"`{f}` ({', '.join('#%d' % n for n in prs)})" for f, prs in shared.items()) or "none"))
        conflicts = s.get("conflict_sites") or {}
        lines.append("- Repaired conflict sites: " + (
            "; ".join(f"#{n}: {', '.join(fs)}" for n, fs in conflicts.items()) or "none"))
        if s.get("gate"):  # GH-1159: only when the classifier ran; never for an undeclared repo
            lines.append(f"- Gate: `bash {s['gate']}` ({s.get('gate_reason', '')})")
        if s.get("full_suite") == "none":
            lines.append("- This repo declares no full suite (`qualification.full_suite: none` in "
                         "`.merge-cleanup.json`); the verdict records that and what did run")
        elif not s.get("command") and s.get("deferred"):
            lines.append("- Full sweep deferred to promotion, but this repo's `qualification` declares no "
                         "`sweep_command`; record the verdict from the promotion run")
        elif not s.get("command"):
            lines.append(f"- {NO_SWEEP_COMMAND}")
        elif s.get("deferred"):
            lines.append(f"- Full sweep deferred to the promotion dispatch (#1131): `{s['command']}` — if no covering "
                         "hosted `clean` is planned, close the batch with the terminal `deferred` verdict "
                         "(`--record-sweep FILE --batch ID --defer-to-promotion`); a batch awaiting a covering hosted "
                         "`clean` stays pending and takes it, naming the hosted run, with `--record-sweep` alone")
        else:
            lines.append(f"- Run it in a throwaway clone: `{s['command']}`")
    v = rec.get("verdict")
    lines += ["", "## Sweep verdict"]
    if not landed(rec):
        lines.append("- Nothing landed; no verdict needed.")
    elif v and not qa_pending(rec):
        lines.append(f"- **{v['value']}** covering {', '.join('#%d' % n for n in v['covers'])} ({v['at']})")
        lines += ["", v["body"]]
    else:
        if v:
            lines.append(f"- Earlier verdict **{v['value']}** covered {', '.join('#%d' % n for n in v['covers'])}; "
                         "later landings need a new one.")
        batch_id = Path(rec["path"]).stem if rec.get("path") else "<batch id>"
        branch = f" --integration-branch {rec['integration']}" if rec.get("integration") not in (None, "", "development") else ""
        lines.append(f"- **QA pending** — record one with `merge_cleanup.py --primary <path>{branch} --record-sweep <file> --batch {batch_id}`.")
    lines.append(END)
    return "\n".join(lines) + "\n"


def _body_file(text: str) -> str:
    fd, path = tempfile.mkstemp(prefix="merge-batch-", suffix=".md")
    with os.fdopen(fd, "w") as fh:
        fh.write(text)
    return path


def issue_title(rec: Dict[str, Any], slug: str) -> str:
    """The batch issue's title, as create() opens it today."""
    prs = ", ".join(f"#{row['pr']}" for row in rec["planned"])
    return f"Merge batch {time.strftime('%Y-%m-%d')} — {slug} — {prs}"


def create(rec: Dict[str, Any], gh: Callable, cwd: Path, slug: str, title: Optional[str] = None) -> None:
    """Open the batch issue. Never raises: a failure is recorded in `issue_error`. `title` defaults to
    issue_title(); a caller that recorded the title beforehand (GH-1383) passes it."""
    gh(["label", "create", LABEL, "--force", "--description", "merge-cleanup landing batch record"], cwd)
    title = title or issue_title(rec, slug)
    body = f"Integration branch: `{rec['integration']}`\n\n{script_block(rec)}\n" + "".join(CALLER_SECTIONS)
    path = _body_file(body)
    try:
        r = gh(["issue", "create", "--title", title, "--label", LABEL, "--body-file", path], cwd)
    finally:
        os.unlink(path)
    url = (r.stdout or "").strip().splitlines()[-1:] if r.returncode == 0 else []
    num = url[0].rstrip("/").rsplit("/", 1)[-1] if url else ""
    if num.isdigit():
        rec["issue"], rec["issue_url"], rec["issue_error"] = int(num), url[0], ""
    else:
        rec["issue_error"] = f"issue create failed: {(r.stderr or r.stdout or 'no URL returned').strip()[:300]}"
    save(rec)


def update(rec: Dict[str, Any], gh: Callable, cwd: Path) -> None:
    """Replace only the script-owned block. A body that cannot be read, or has lost its markers,
    is left untouched and the reason recorded: caller-written text is never overwritten."""
    save(rec)
    if not rec.get("issue"):
        return
    n = str(rec["issue"])
    view = gh(["issue", "view", n, "--json", "body"], cwd)
    try:
        body = json.loads(view.stdout)["body"] if view.returncode == 0 else None
    except (ValueError, KeyError, TypeError):
        body = None
    if body is None:
        rec["issue_error"] = f"issue #{n} not updated: body unreadable ({(view.stderr or '').strip()[:200]})"
        return save(rec)
    i, j = body.find(START), body.find(END)
    if i < 0 or j < i:
        rec["issue_error"] = f"issue #{n} not updated: script markers missing"
        return save(rec)
    new_body = body[:i] + script_block(rec).rstrip("\n") + body[j + len(END):]
    if new_body == body:
        return
    path = _body_file(new_body)
    try:
        r = gh(["issue", "edit", n, "--body-file", path], cwd)
    finally:
        os.unlink(path)
    rec["issue_error"] = "" if r.returncode == 0 else f"issue #{n} edit failed: {(r.stderr or '').strip()[:200]}"
    save(rec)


# --- sweep inputs and verdict --------------------------------------------------------------------

def _gate(primary: Path, landings: List[Tuple[int, str]]) -> Tuple[str, str]:
    """The existing classifier (wave_reconcile.select_qualification_gate); any doubt → full gate."""
    try:
        from ledger_merge import tool_path
        src = tool_path(primary, "wave_reconcile.py")
        sys.path.insert(0, str(src.parent))
        try:
            spec = importlib.util.spec_from_file_location("wave_reconcile_gh1064", src)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
        finally:
            sys.path.remove(str(src.parent))
        metas = [{"number": n, "mergeCommit": {"oid": oid}} for n, oid in landings]
        gate, _, reason = mod.select_qualification_gate(primary, metas, dict(os.environ))
        return gate, reason
    except Exception as exc:  # the classifier is advisory here: fall back to the full gate
        return FULL_GATE, f"classifier unavailable: {str(exc)[:160]}"


def finalize_sweep_inputs(rec: Dict[str, Any], primary: Path, origin: str,
                          qualification: Optional[Dict[str, Any]] = None) -> None:
    order = landed(rec)
    if not order:
        rec["sweep_inputs"] = {}
        return save(rec)
    oids = [(n, rec["outcomes"][str(n)].get("merge_oid") or "") for n in order]
    missing = [n for n, oid in oids if not oid]
    rng = f"unknown — merge commit missing for {', '.join('#%d' % n for n in missing)}" if missing \
        else f"{oids[0][1]}^1..{oids[-1][1]}"
    owners: Dict[str, List[int]] = {}
    for row in rec["planned"]:
        if row["pr"] in order:
            for f in row["files"]:
                owners.setdefault(f, []).append(row["pr"])
    conflicts = {}
    for n in order:
        p = attempt_record.record_path(primary, origin, n)
        files = []
        if p.exists():
            try:
                files = json.loads(p.read_text()).get("conflict_files") or []
            except (OSError, ValueError, AttributeError):
                files = []
        if files:
            conflicts[str(n)] = files
    # GH-1159: the repo's own `qualification` decides; without it no command (and no Forge gate)
    # is printed. Only `promotion` consults Forge's classifier.
    mode = (qualification or {}).get("full_suite") or "undeclared"
    declared = (qualification or {}).get("sweep_command") or ""
    clone = f'T=$(mktemp -d) && git clone --no-local {shlex.quote(str(primary))} "$T" && cd "$T"'
    gate, reason, deferred, command = "", "", False, ""
    if mode == "promotion":
        gate, reason = _gate(primary, [x for x in oids if x[1]]) if not missing \
            else (FULL_GATE, "merge commit missing")
        # GH-1127 / #1131: the full registry runs hosted, once, at the pre-promotion dispatch,
        # never as a local rerun per batch. The Small list stays a cheap local sweep.
        deferred = "--subsystem small" not in gate
        if not deferred:
            command = f"{clone} && bash {gate}"
        elif declared:
            command = f"{declared}  # full registry, hosted, once before promotion (#1131); no local full rerun"
    elif mode == "per_batch" and declared:
        command = f"{clone} && ( {declared} )"  # grouped: a `;` inside never escapes the clone
    rec["_sweep_touched"] = True  # GH-1140: an intentional replacement, not a carried value
    rec["sweep_inputs"] = {
        "range": rng,
        "shared_files": {f: sorted(prs) for f, prs in sorted(owners.items()) if len(prs) > 1},
        "conflict_sites": conflicts, "gate": gate, "gate_reason": reason, "deferred": deferred,
        "full_suite": mode, "computed_at": _now(), "command": command,
        "landed": sorted(order),  # GH-1325: the landing set these inputs describe; the deferred composer compares it
    }
    save(rec)


def deferred_verdict_text(rec: Dict[str, Any], evidence: str) -> Tuple[bool, str]:
    """GH-1325: the terminal `deferred` verdict for a promotion-policy batch, composed from its own sweep_inputs.
    The caller's focused-check evidence is required: the policy reason alone attests nothing ran, and the text
    is a caller attestation, not proof. Returns (ok, verdict text or the refusal)."""
    si = rec.get("sweep_inputs") or {}
    if si.get("full_suite") != "promotion" or not si.get("deferred"):
        return False, ("the full gate is not deferred to promotion for this batch (policy full_suite="
                       f"{si.get('full_suite') or 'undeclared'}, deferred={bool(si.get('deferred'))}); run its sweep "
                       "command and record the verdict by hand")
    if sorted(si.get("landed") or []) != sorted(landed(rec)):
        return False, ("the batch's sweep inputs describe landings "
                       f"{', '.join('#%d' % n for n in sorted(si.get('landed') or [])) or '(none recorded)'} but it now has "
                       f"{', '.join('#%d' % n for n in sorted(landed(rec)))}; the range and gate printed in a deferred "
                       "verdict would not match what it covers. Refresh the batch (re-run merge-cleanup for it), then retry")
    text = (evidence or "").strip()
    if not text:
        return False, "the evidence file must name the focused checks that ran; it has no content"
    if text.lower().startswith("verdict:"):
        return False, "the evidence file is a verdict, not focused-check results; record it with --record-sweep alone"

    def shared(mapping: Dict[str, Any]) -> str:  # path -> the PRs that touched it
        return "; ".join(f"`{k}` ({', '.join('#%s' % n for n in v)})" for k, v in sorted(mapping.items())) or "none"

    def conflicts(mapping: Dict[str, Any]) -> str:  # PR -> the paths whose conflicts were repaired (as script_block prints)
        return "; ".join(f"#{k}: {', '.join('`%s`' % f for f in v)}" for k, v in sorted(mapping.items())) or "none"

    lines = ["verdict: deferred", "",
             "Reason: qualification.full_suite is `promotion` (#1131, GH-1127): the full registry runs hosted once "
             "before promotion, not per batch, so no full-registry run covers this batch yet."]
    if si.get("command"):
        lines.append(f"Before promotion: `{si['command']}`")
    lines += ["", f"- Merged range: `{si.get('range') or 'unknown'}`",
              f"- Gate: `{si.get('gate') or 'unknown'}` ({si.get('gate_reason') or 'no reason recorded'})",
              f"- Files touched by 2+ landed PRs: {shared(si.get('shared_files') or {})}",
              f"- Repaired conflict sites: {conflicts(si.get('conflict_sites') or {})}",
              "", "Focused checks that ran (caller-supplied; not verified by this tool):", text]
    return True, "\n".join(lines)


def record_verdict(rec: Dict[str, Any], text: str) -> Tuple[bool, str]:
    lines = (text or "").strip().splitlines()
    head = lines[0].strip().lower() if lines else ""
    value = head.split(":", 1)[1].strip() if head.startswith("verdict:") else ""
    body = "\n".join(lines[1:]).strip()
    if value not in VERDICTS:
        return False, "first line must be `verdict: clean|findings|deferred`"
    if not landed(rec):
        return False, "this batch has no landings to cover"
    if value == "clean" and not body:
        return False, "a clean verdict must name what ran"
    if value == "findings" and "- [ ]" not in body:
        return False, "a findings verdict needs at least one `- [ ]` item with its evidence"
    if value == "deferred" and not body:
        return False, "a deferred verdict needs a reason"
    rec["_verdict_touched"] = True  # GH-1140: an intentional replacement, not a carried value
    rec["verdict"] = {"value": value, "covers": sorted(landed(rec)), "body": body, "at": _now()}
    save(rec)
    return True, f"verdict {value} recorded for {', '.join('#%d' % n for n in rec['verdict']['covers'])}"
