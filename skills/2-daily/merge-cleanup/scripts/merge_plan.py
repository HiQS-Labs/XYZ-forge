#!/usr/bin/env python3
"""GH-1904: the pure half of `merge_cleanup.py --plan`.

Turns the PR data `merge_cleanup.py` fetched into readiness facts, one mechanical verdict per PR and
the printed plan. No subprocess, no network, no file write: every function here takes plain dicts.

The script reports facts. It never judges whether a review is independent or cross-model, and it reads
no verdict word from a PR comment (receipt headings on real PRs vary too much); those go to the caller
as NEEDS RULING. The rules are in PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md ("Verdict rules").
"""
import json
import re
from typing import Any, Dict, List, Optional, Set, Tuple

HOLD, NOT_READY, NEEDS_RULING, READY = "HOLD", "NOT READY", "NEEDS RULING", "READY"

CI_FAIL = {"FAILURE", "TIMED_OUT", "CANCELLED", "ACTION_REQUIRED", "STARTUP_FAILURE", "STALE", "ERROR"}
CI_PASS = {"SUCCESS", "NEUTRAL", "SKIPPED"}
COMMIT_LIST_CAP = 100  # at or past this many commits the list may be truncated: containment is unknown
# ponytail: gh gives a review/comment author's login only, so bots are named here; add a login when one shows up.
BOT_LOGINS = {"coderabbitai", "github-actions", "dependabot", "copilot-pull-request-reviewer"}
_FULL_SHA = re.compile(r"\b[0-9a-fA-F]{40}\b")  # receipts spell a SHA in either case


def ci_bucket(rollup: Any) -> str:
    """pass | fail | pending | none for a PR's statusCheckRollup. Precedence: none (empty), fail, pending,
    pass. A value this does not recognise counts as pending, so an unknown result is never a pass."""
    entries = [c for c in (rollup or []) if isinstance(c, dict)]
    if not entries:
        return "none"
    pending = False
    for c in entries:
        if "status" in c or "conclusion" in c:  # a check run
            conclusion = str(c.get("conclusion") or "").upper()
            if conclusion in CI_FAIL:
                return "fail"
            if str(c.get("status") or "").upper() != "COMPLETED" or conclusion not in CI_PASS:
                pending = True
        else:  # a status context
            state = str(c.get("state") or "").upper()
            if state in CI_FAIL:
                return "fail"
            if state not in CI_PASS:
                pending = True
    return "pending" if pending else "pass"


def _login(obj: Any) -> str:
    return str(((obj or {}).get("author") or {}).get("login") or "")


def _is_bot(obj: Any) -> bool:
    author = (obj or {}).get("author") or {}
    login = str(author.get("login") or "")
    return bool(author.get("is_bot")) or login.endswith("[bot]") or login.lower() in BOT_LOGINS


def _first_line(body: str) -> str:
    for line in (body or "").splitlines():
        text = line.strip()
        if text and not text.startswith("<!--"):
            return text[:140]
    return ""


def review_facts(head: str, detail: Optional[Dict[str, Any]], unusable: str = "") -> Dict[str, Any]:
    """Review evidence for one PR. `detail` is the usable `gh pr view` result, or None with `unusable`
    naming why (a failed read, or a head that moved): then nothing is inferred, present or absent."""
    facts: Dict[str, Any] = {"usable": detail is not None, "unusable": unusable, "approvals": [], "stale": [],
                             "changes_requested": [], "receipts": [], "commits": [], "commits_capped": False,
                             "other_reviews": []}
    if detail is None:
        return facts
    pr_author = _login(detail)
    commits = [str((c or {}).get("oid") or "") for c in detail.get("commits") or []]
    facts["commits"] = [c for c in commits if c]
    facts["commits_capped"] = len(commits) >= COMMIT_LIST_CAP
    known = set(facts["commits"]) | {head}
    decisive: Dict[str, Dict[str, Any]] = {}
    for r in detail.get("reviews") or []:  # GitHub's order: a reviewer's later review replaces the earlier
        who = _login(r)
        if not who or who == pr_author or _is_bot(r):
            continue
        state = str(r.get("state") or "").upper()
        if state in ("APPROVED", "CHANGES_REQUESTED"):
            decisive[who] = r
        else:  # COMMENTED, DISMISSED, PENDING: listed as a fact, never counted
            facts["other_reviews"].append({"author": who, "state": state,
                                           "sha": str((r.get("commit") or {}).get("oid") or "")})
    for who, r in sorted(decisive.items()):
        sha = str((r.get("commit") or {}).get("oid") or "")
        if str(r.get("state")).upper() == "CHANGES_REQUESTED":
            facts["changes_requested"].append(who + (" on the current head" if sha == head else f" @ {sha[:10]}"))
        elif sha == head:
            facts["approvals"].append(who)
        else:
            facts["stale"].append({"kind": "approval", "author": who, "sha": sha})
    if str(detail.get("reviewDecision") or "").upper() == "CHANGES_REQUESTED" and not facts["changes_requested"]:
        facts["changes_requested"].append("GitHub review decision")
    for c in detail.get("comments") or []:
        if _is_bot(c):
            continue
        named = {t.lower() for t in _FULL_SHA.findall(str(c.get("body") or ""))} & {k.lower() for k in known}
        if len(named) != 1:  # none, or two or more PR commits: an ordinary comment
            continue
        sha = named.pop()
        entry = {"author": _login(c), "sha": sha, "line": _first_line(str(c.get("body") or "")),
                 "url": str(c.get("url") or "")}
        if sha == head.lower():
            facts["receipts"].append(entry)
        else:
            facts["stale"].append(dict(entry, kind="receipt"))
    return facts


def contained_in(rows: List[Dict[str, Any]], integration: str) -> Dict[int, int]:
    """{A: B} when A's head is among B's commits and both are based on the integration branch (two PRs with
    the same head contain each other). A stacked child is based on its parent's branch, so a stack is never
    reported. Fact only: it holds nothing."""
    out: Dict[int, int] = {}
    based = [r for r in rows if r["base"] == integration and r["head"]]
    for a in based:
        for b in based:
            if a["pr"] == b["pr"]:
                continue
            fb = b["facts"]
            if fb["usable"] and not fb["commits_capped"] and a["head"] in fb["commits"]:
                out[a["pr"]] = b["pr"]
                break
    return out


def verdict(ci: str, facts: Dict[str, Any], hold_reason: str, contained_by: Optional[int]) -> Tuple[str, List[str]]:
    """(state, reasons). First state that applies wins: HOLD, NOT READY, NEEDS RULING, READY."""
    if hold_reason:
        return HOLD, [hold_reason]
    reasons: List[str] = []
    if ci == "fail":
        reasons.append("CI failing")
    elif ci == "pending":
        reasons.append("CI pending")
    elif ci == "none":
        reasons.append("CI absent")
    if facts["usable"]:
        if facts["changes_requested"]:
            reasons.append("changes requested (" + ", ".join(facts["changes_requested"]) + ")")
        if not facts["approvals"] and not facts["receipts"] and not facts["changes_requested"]:
            if facts["stale"]:
                covered = sorted({s["sha"][:10] for s in facts["stale"] if s["sha"]})
                reasons.append("stale review only, covered " + ", ".join(covered))
            else:
                reasons.append("no review or receipt on the current head")
    if reasons:
        return NOT_READY, reasons
    if not facts["usable"]:
        reasons.append(facts["unusable"] or "review data unreadable")
    if facts["receipts"]:  # the latest one; every receipt is in the facts
        r, n = facts["receipts"][-1], len(facts["receipts"])
        reasons.append(f"receipt on the current head by {r['author']}" + (f" (latest of {n})" if n > 1 else "")
                       + f": {r['line']}")
    if contained_by is not None:
        reasons.append(f"head contained in #{contained_by}")
    if reasons:
        return NEEDS_RULING, reasons
    return READY, ["approved on the current head by " + ", ".join(facts["approvals"])]


def choose_pins(ready: Set[int], cycle: Set[int], hard: Dict[int, Set[int]], consumer_order) -> Tuple[List[int], Dict[int, str]]:
    """The READY PRs a later run can take as `--prs`, in the order that run will use, and why each other
    READY PR is left out. `consumer_order(pins) -> [numbers]` is the consuming run's own sequence for a pin
    set (it re-sorts the full queue and defers hard dependents of anything unpinned). A pin the sequencer
    would run before one of its own hard prerequisites is withheld (HiQS-Labs/XYZ-forge#1905)."""
    why: Dict[int, str] = {n: "in a hard-dependency cycle" for n in ready & cycle}
    pins = set(ready - cycle)
    while True:
        order = list(consumer_order(set(pins)))
        pos = {n: i for i, n in enumerate(order)}
        for n in sorted(pins - set(order)):  # deferred by the consumer: a hard prerequisite is not pinned
            missing = sorted(d for d in hard.get(n, set()) if d not in pos)
            why[n] = "waiting on " + ", ".join(f"#{d}" for d in missing) if missing else "waiting on a prerequisite"
        pins &= set(order)
        early = [(n, d) for n in order for d in sorted(hard.get(n, set())) if d in pos and pos[d] > pos[n]]
        if not early:
            return order, why
        n, d = early[0]
        why[n] = f"waiting: the sequencer would run it before #{d} (HiQS-Labs/XYZ-forge#1905)"
        pins.discard(n)


def group_key(members: List[int]) -> str:
    return "-".join(f"pr{n}" for n in sorted(int(m) for m in members))


def keyed_proposal_text(text: str, prop: Dict[str, Any]) -> str:
    """The legacy group-proposal text with a stable `key:` line under each `Group N:` line."""
    groups = prop.get("groups") or []
    out: List[str] = []
    for line in text.splitlines():
        out.append(line)
        m = re.match(r"Group (\d+): ", line)
        if m and 0 < int(m.group(1)) <= len(groups):
            out.append("  key: " + group_key(groups[int(m.group(1)) - 1]["members"]))
    return "\n".join(out)


def _evidence(facts: Dict[str, Any]) -> str:
    if not facts["usable"]:
        return facts["unusable"] or "review data unreadable"
    bits = [f"approved by {a}" for a in facts["approvals"]]
    if facts["receipts"]:
        bits.append(f"{len(facts['receipts'])} receipt(s) on the head by "
                    + ", ".join(sorted({r["author"] for r in facts["receipts"]})))
    bits += sorted({f"stale {s['kind']} by {s['author']} @ {s['sha'][:10]}" for s in facts["stale"]})
    if facts["other_reviews"]:
        bits.append(f"{len(facts['other_reviews'])} uncounted review(s): " + ", ".join(sorted(
            {f"{o['author']} {o['state']}" for o in facts["other_reviews"]})))
    return "; ".join(bits) or "none"


def _cell(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def render_markdown(plan: Dict[str, Any]) -> str:
    rows = plan["rows"]
    counts = {s: sum(1 for r in rows if r["verdict"] == s) for s in (READY, NEEDS_RULING, NOT_READY, HOLD)}
    out = [f"Merge plan facts (GH-1904, read-only; origin/{plan['integration']}). Nothing was written.",
           f"Open PRs: {len(rows)} — " + ", ".join(f"{counts[s]} {s}" for s in counts) + ".",
           "The script reports facts and mechanical verdicts. It does not judge whether a review is independent "
           "or cross-model, and it reads no verdict from a comment: rule on every NEEDS RULING row.", ""]
    out += [f"Note: {n}" for n in plan["notes"]]
    out += ["", "| Seq | PR | Verdict | Reasons | After | Head | CI | Evidence |", "|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        reasons = "; ".join(r["reasons"]) + (f"; {r['waiting']}" if r.get("waiting") else "")
        after = ", ".join(f"#{d}" for d in r["hard_deps"]) or "-"
        out.append(f"| {i} | #{r['pr']} {_cell(r['title'][:50])} | {r['verdict']} | {_cell(reasons)} | {after} | "
                   f"{r['head']} | {r['ci']} | {_cell(_evidence(r['facts']))} |")  # the full SHA: a caller pins from it
    out.append("")
    if plan["pins"]:
        out.append("Pinned for --execute: --prs " + ",".join(f"{p['pr']}@{p['sha']}" for p in plan["pins"]))
        out.append("The plan goes stale when the integration branch or any pinned head moves; re-run it before merging.")
    elif counts[READY]:
        out.append(f"no pins: every READY PR ({counts[READY]}) is waiting on a prerequisite; see its row")
    else:
        out.append("no READY PRs: nothing to pin")
    if plan.get("forecast"):
        out += ["", plan["forecast"]]
    out += ["", plan["proposal_text"]]
    return "\n".join(out) + "\n"


def render_json(plan: Dict[str, Any]) -> str:
    def default(o: Any) -> Any:
        return sorted(o) if isinstance(o, (set, frozenset)) else str(o)
    return json.dumps(plan, indent=2, sort_keys=True, default=default) + "\n"
