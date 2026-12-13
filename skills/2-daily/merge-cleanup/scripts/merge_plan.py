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
import shlex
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


def render_markdown(plan: Dict[str, Any], published: bool = False) -> str:
    rows = plan["rows"]
    counts = {s: sum(1 for r in rows if r["verdict"] == s) for s in (READY, NEEDS_RULING, NOT_READY, HOLD)}
    banner = "Maintained by `merge_cleanup.py --plan --publish`." if published else "Nothing was written."
    out = [f"Merge plan facts (GH-1904, read-only; origin/{plan['integration']}). {banner}",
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


# --- GH-1904 Delivery 2: one standing plan issue per repository (`--plan --publish`) ----------------

PUB_LABEL = "merge-plan"
PUB_START = "<!-- merge-plan:script:start -->"
PUB_END = "<!-- merge-plan:script:end -->"
_SNAP = re.compile(r"<!-- merge-plan:snapshot (\{.*?\}) -->", re.S)
_UPDATED = re.compile(r"^Updated: (\d{4}-\d{2}-\d{2})$", re.M)
_HISTORY = re.compile(r"^### (?:Changes since [^\n]*|First published plan)\n.*?(?=^### )", re.M | re.S)
_TASK = re.compile(r"^[ \t]*[-*][ \t]+\[([ xX])\][ \t][^\n]*?#(\d+)\b", re.M)  # one line only
TITLE_PREFIXES = ("merge plan", "merge sequence")
CALLER_SECTIONS = ("\n\n## ASK\n\n## Rulings on NEEDS RULING rows\n\n## Top 3 mission-critical PRs\n\n"
                   "## Groups and QA sweeps\n\n## Conflicts\n\n## Unknowns and open decisions\n")


def is_candidate(issue: Dict[str, Any]) -> bool:
    """An open merge-sequence issue: labelled merge-plan, or titled "Merge plan…" / "Merge sequence…".
    "Starts with", not "contains": "Daily 8 AM merge plan automation" is not a plan. Landing records
    (label merge-batch) never count."""
    labels = {str((x or {}).get("name") if isinstance(x, dict) else x) for x in issue.get("labels") or []}
    if "merge-batch" in labels:
        return False
    return PUB_LABEL in labels or str(issue.get("title") or "").strip().lower().startswith(TITLE_PREFIXES)


def marker_layout(body: str) -> str:
    """'none' (a hand-written issue), 'ok' (exactly one start then one end) or 'bad' (anything else)."""
    a, b = body.count(PUB_START), body.count(PUB_END)
    if a == b == 0:
        return "none"
    return "ok" if a == b == 1 and body.index(PUB_START) < body.index(PUB_END) else "bad"


def block_of(body: str) -> str:
    return body[body.index(PUB_START):body.index(PUB_END) + len(PUB_END)]


def splice(body: str, block: str) -> str:
    i, j = body.index(PUB_START), body.index(PUB_END) + len(PUB_END)
    return body[:i] + block + body[j:]


def snapshot(plan: Dict[str, Any]) -> Dict[str, Any]:
    return {"integration_sha": plan.get("integration_sha") or "",
            "rows": {str(r["pr"]): [r["head"], r["verdict"]] for r in plan["rows"]},
            "groups": sorted(g["key"] for g in (plan.get("proposal") or {}).get("groups") or [] if g.get("key"))}


def parse_snapshot(block: str) -> Optional[Dict[str, Any]]:
    """The previous snapshot, or None when it is missing or not the expected shape (then it is rebuilt)."""
    m = _SNAP.search(block)
    try:
        snap = json.loads(m.group(1)) if m else None
    except ValueError:
        return None
    ok = (isinstance(snap, dict) and isinstance(snap.get("integration_sha"), str)
          and isinstance(snap.get("rows"), dict) and isinstance(snap.get("groups"), list)
          and all(k.isdigit() and isinstance(v, list) and len(v) == 2 and all(isinstance(x, str) for x in v)
                  for k, v in snap["rows"].items())
          and all(isinstance(g, str) for g in snap["groups"]))
    return snap if ok else None


def updated_date(block: str) -> str:
    m = _UPDATED.search(block.replace("\r\n", "\n"))
    return m.group(1) if m else "the last plan"


def checklist(body: str) -> Dict[int, bool]:
    """PR numbers in a hand-written issue's task-list lines, with whether each was ticked."""
    return {int(n): mark.lower() == "x" for mark, n in _TASK.findall(body)}


def delta(prev: Optional[Dict[str, Any]], hand: Optional[Dict[int, bool]], cur: Dict[str, Any],
          gone: Dict[int, str]) -> List[str]:
    """What changed, one line each. `prev` is the previous snapshot; `hand` a hand-written checklist (first
    adoption); `gone` the state (MERGED, CLOSED, unknown) of each earlier PR that is no longer open."""
    rows = {int(k): v for k, v in cur["rows"].items()}
    out: List[str] = []
    if prev is not None:
        old = {int(k): v for k, v in prev["rows"].items()}
        a, b = prev["integration_sha"], cur["integration_sha"]
        if a != b or not b:
            out.append(f"integration branch moved {a[:10] or 'unknown'} → {b[:10] or 'unknown'}")
        for n in sorted(set(old) & set(rows)):
            if old[n][0] != rows[n][0]:
                out.append(f"#{n} head moved {old[n][0][:10]} → {rows[n][0][:10]}")
            if old[n][1] != rows[n][1]:
                out.append(f"#{n} {old[n][1]} → {rows[n][1]}")
        for n in sorted(set(old) - set(rows)):
            out.append(f"#{n} no longer open: {gone.get(n, 'unknown').lower()}")
        for n in sorted(set(rows) - set(old)):
            out.append(f"#{n} opened ({rows[n][1]})")
        for g in sorted(set(cur["groups"]) - set(prev["groups"])):
            out.append(f"group {g} proposed")
        for g in sorted(set(prev["groups"]) - set(cur["groups"])):
            out.append(f"group {g} no longer proposed")
    elif hand is not None:
        for n, ticked in sorted(hand.items()):
            if n in rows and ticked:
                out.append(f"#{n} was ticked but is still open ({rows[n][1]})")
            elif n not in rows:
                st = gone.get(n, "unknown").lower()
                if st == "merged" and not ticked:
                    out.append(f"#{n} merged but was not ticked")
                elif st != "merged":
                    out.append(f"#{n} no longer open: {st}")
        for n in sorted(set(rows) - set(hand)):
            out.append(f"#{n} open but not in the checklist ({rows[n][1]})")
    return out


def _escape(text: str) -> str:
    return text.replace("<!--", "&lt;!--")  # generated text can never open or close a marker


def plan_block(plan: Dict[str, Any], date: str, history_title: str, lines: List[str]) -> str:
    """The script-owned part of the issue body. Text outside the markers is the caller's."""
    pins = [p["pr"] for p in plan["pins"]]
    by_pr = {r["pr"]: r for r in plan["rows"]}
    rows = [by_pr[n] for n in pins if n in by_pr] + [r for r in plan["rows"] if r["pr"] not in pins]
    out = [PUB_START,
           "_Maintained by `merge_cleanup.py --plan --publish` (GH-1904). Everything between the markers is "
           "rewritten when the plan changes; write in the sections below them._",
           "", f"Updated: {date}", "", f"### {history_title}"]
    out += [f"- {_escape(x)}" for x in lines] or ["- no differences"]
    out += ["", "### Checklist (pinned PRs first, in pin order; then sequence order)"]
    for r in rows:
        why = "; ".join(r["reasons"]) + (f"; {r['waiting']}" if r.get("waiting") else "")
        out.append(_escape(f"- [ ] #{r['pr']} **{r['verdict']}**{' (pinned)' if r['pr'] in pins else ''} — {why} "
                           f"(head `{r['head'][:10]}`)"))
    facts = render_markdown(plan, published=True).replace("; nothing was written.", ".")
    primary = str(plan.get("primary") or "")
    if primary:  # the clone path changes every day and is local: never publish it
        facts = facts.replace(shlex.quote(primary), "<clone>").replace(primary, "<clone>")
    out += ["", "### Plan facts", "", _escape(facts).rstrip(), "",
            f"<!-- merge-plan:snapshot {json.dumps(snapshot(plan), sort_keys=True)} -->", PUB_END]
    return "\n".join(out)


def comparable(block: str) -> str:
    """The block without its date line and history section: equal means nothing changed."""
    return _HISTORY.sub("", _UPDATED.sub("", block.replace("\r\n", "\n")))
