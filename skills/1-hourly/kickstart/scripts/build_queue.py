#!/usr/bin/env python3
"""build_queue.py (GH-1527) — print a kickstart run record's Authority, Queue and Needs-operator
sections from live state, so a long run starts from one command instead of a hand-built list.

Inputs (reused, never re-classified):
  * `pr_minder.py --json --no-conflict-files` owns PR state: draft, held, conflicting, behind,
    failing. The flag skips pr_minder's conflicting-file lookup, which fetches into the checkout.
  * one `gh pr list` call adds what pr_minder's JSON omits: author, title/body links, raw mergeable.
  * `gh issue list` supplies open issues created inside the window.

Ordering is a CLOSED list, first match wins (mirrored in skills/1-hourly/kickstart/SKILL.md):

  PRs:    1 --other-session -> Needs-operator   2 --needs-operator -> Needs-operator
          3 its closing keywords name a parked issue (issue rules 1-4) -> Needs-operator
          4 held / inherited hold -> Needs-operator   5 not --owner's -> Needs-operator
          6 draft -> D (a draft stays D even when it also conflicts)   7 conflicting or failing,
          or raw mergeable CONFLICTING -> B   8 behind, or raw mergeable not MERGEABLE -> C
          9 otherwise (confirmed MERGEABLE) -> A
  Issues: 1 --other-session -> Needs-operator   2 latest --owner "Operator decision: hold" comment
          -> Needs-operator   3 --needs-operator or "decide/decision" title unless released by a
          latest --owner comment whose first non-empty line starts with "Operator decision"
          (proceed) or "Operator decision: close" (close) -> Needs-operator
          4 label status:held, body HELD: marker, Blocked by #N, or open/active-gating after #N
          across all issue types (fail-closed; not overridden by an operator decision comment)
          -> Needs-operator   5 closed by an open own queued PR -> folded into that PR's line
          6 released "Operator decision: close" -> CLOSE (verify on development, then close)
          7 merge-batch label or "Merge batch / merge inventory / <skill> sweep <date>" title -> G
          8 "refactor" title -> H (gated on the first "after #N")   9 documentation label or a
          *.md in the title -> F   10 bug label or a code/config file in the title -> E
          11 released "Operator decision" (proceed) not matched by 7-10 -> DECIDED (never falls
          into unclassified)   12 Arc/Plan/Research/Spike/Umbrella/Radar/Daily goals title, a Flywheel-arc
          ledger, run or batch record, a Merge-sequence record or the fix-candidates list ->
          Not queued   13 anything else -> Needs-operator (unclassified; the operator picks scope)

  Queue order: A -> B -> C -> D -> E -> DECIDED -> F -> G -> CLOSE -> H -> final QA; ascending number inside each.

Replay: --prs-json/--pr-meta-json/--issues-json read saved inputs; with the same files, --as-of,
--owner, --repo-slug, --other-session, --needs-operator and --since-days, the output is byte-identical.
A --daily-goals replay needs --daily-goals-json unless the goals issue is in issues.json. --save-inputs DIR
writes a live run's inputs after the last fetch: pr_minder.json, pr_meta.json and issues.json as fetched,
replay.json, and, when a daily-goals issue scoped the run, daily_goals.json and lookups.json, an ordered log
of every extra issue lookup. It is refused with a replay flag, on a non-empty DIR, and when --out is DIR or
lies inside it. The capture is owner-only (0700 and 0600, inherited access entries cleared on macOS) and is
published in one rename, so a folder that appears after the preflight is kept, not overwritten. Replay a scoped
run with --lookups-json when lookups.json holds entries:
each logged row is handed back at the step that asked for it, and a log that is out of step or has unused
entries is refused. The command is in replay.json. Publication is refused when the access entries cannot be
cleared.
Read-only on the repository and GitHub: writes nothing except --out and --save-inputs.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

AUTHORITY = """## Authority granted (one grant, covers the whole run)
- Merge PRs authored by {owner} when ALL hold: development is merged in where needed; the classified
  gate is green on that exact SHA; independent cross-model QA has approved the final head; hosted
  checks are green; and EITHER CodeRabbit has reviewed the current head with no open Major OR 30 min
  have passed since a "@coderabbitai review" request on the current head with no review. Re-read
  reviews immediately before the merge. Record the timeout path as "advisory not received;
  predeclared waiver used", never as reviewed or approved. Any Major that CodeRabbit posted blocks
  until it is fixed or answered.
- Close issues whose acceptance criteria are verified on development, with a comment that cites
  the commit.
- Post status comments on PRs and issues.
- Decision defaults (KS-11, fail-closed):
  - Round cap (KS-11a): land only with an independent reviewer's explicit approval covering the final
    head. Minor/nit findings may be deferred ONLY when ALL hold: (1) the reviewer explicitly tagged
    them Minor/nit and accepted the deferral on the current head, AND (2) direct inspection of the
    actual changed files and reversibility confirms NO gate, hook (such as githooks/*), containment,
    schema, kernel, or Costly/irreversible surface is touched, AND (3) utils/ci-route.sh does NOT
    report full_required=true (full_required=false never waives a named protected surface; unknown
    classification -> park). Never defer on any protected/Costly/irreversible surface or when
    full_required=true; otherwise park and continue independent work. A PR landed with accepted
    Minor/nit deferrals states so explicitly and never claims Approved beyond what the reviewer
    stated.
  - Conflict hubs (KS-11b): conflict hubs reported by the merge-cleanup forecast route to a separate
    recorded batch.
  - Operator decisions (KS-11c / KS-02): release holds only when authored by {owner}, applicable,
    and not superseded.
- Provider quota fallback: when the reviewer seat's stop reason verbatim states quota, switch that
  turn's reviewer to agy and record the actual model name; if both providers are capped, park. Never
  infer quota from a round cap or generic failure.
- Flywheel per-PR approval: once granted below, this launch grant satisfies Flywheel's per-PR merge
  approval step (skills/2-daily/flywheel/SKILL.md:109-120) for {owner} PRs within these bounds;
  exact full-SHA --prs N@<approved-full-sha> pin verification before --execute still applies.
- Out of scope, so the run stops and asks: merging anyone else's PR, deploys, installed-skill updates,
  ledger rewrites outside the reconcile, anything owned by another session{other}.
- Status: NOT YET GRANTED. The parent records the operator's grant here before dispatch."""

# --handoff-only (#1328 R9, #1768): a Flywheel run on a live repository merges nothing. The Authority
# pairs rewrite only the text above "## Queue", and each must match once or the render fails closed;
# the queue pairs match only a line's fixed action suffix, so PR and issue titles are never rewritten.
QUEUE_HEADING = "\n## Queue (execution order)\n"
HANDOFF_AUTHORITY = [
    (re.compile(r"^- Merge PRs authored by .*?(?=^- Close issues)", re.M | re.S),
     "- Merge nothing (#1328 R9, live repository): deliver viable PRs plus the handoff manifest\n"
     "  (Kickstart section 6, Step 4b), then stop; posting the handback is terminal. Landing,\n"
     "  batches and merge sequences belong to the receiving side.\n"),
    (re.compile(r"^- Flywheel per-PR approval: .*?(?=^- Out of scope)", re.M | re.S), ""),
    (re.compile(r"Round cap \(KS-11a\): land only with"), "Round cap (KS-11a): report VIABLE (Step 4b, V4) only with"),
    (re.compile(r"^  - Conflict hubs \(KS-11b\): .*?(?=^  - Operator decisions)", re.M | re.S),
     "  - Conflicts (KS-11b, R9): no forecast and no batch; a PR still DIRTY or CONFLICTING after its one\n"
     "    refresh is reported NOT VIABLE AT B (Step 4b, V2).\n"),
    (re.compile(r"A PR landed with accepted"), "A PR handed off with accepted"),
]
HANDOFF_QUEUE = [(re.compile(re.escape(old) + "$", re.M), new) for old, new in [
    (": CLEAN. Wait for review, then merge.", ": CLEAN. Wait for review, then hand off (Step 4b)."),
    (": CONFLICTING or failing. Merge development in, gate, merge.",
     ": CONFLICTING or failing. Fix, or merge development in once if DIRTY/CONFLICTING (R9), gate, review, hand off."),
    ('. Refresh their state, then land them as one merge-cleanup batch from the pinned LANDING_CLONE (--primary '
     '"$LANDING_CLONE"; the fold/aggregate policy applies to 3+ PRs). Merge-cleanup reconciles after each verified '
     'merge; run one post-batch sweep at the end.',
     ". Refresh their state, then hand off each (Step 4b); BEHIND alone needs no merge-up."),
]]


def handoff_only(text: str) -> str:
    head, sep, queue = text.partition(QUEUE_HEADING)
    for pat, repl in HANDOFF_AUTHORITY:
        head, hits = pat.subn(repl, head)
        if hits != 1 or not sep:
            sys.exit("build_queue: --handoff-only could not strike the merge grant; the Authority text changed")
    for pat, repl in HANDOFF_QUEUE:
        queue = pat.sub(repl, queue)
    return head + sep + queue

DECISION = re.compile(r"\bdecid(?:e|ing)\b|\bdecision\b", re.I)
BATCH = re.compile(r"^merge batch|merge inventory|^\S+ sweep \d{4}-\d{2}-\d{2}", re.I)
REFACTOR = re.compile(r"^refactor\b", re.I)
AFTER = re.compile(r"\bafter\s+(?:PR\s+)?#(\d+)", re.I)
MD_FILE = re.compile(r"[\w./-]+\.md\b")
CODE_FILE = re.compile(r"[\w./-]+\.(?:py|sh|txt|json|ya?ml)\b")
OUT_OF_SCOPE = re.compile(
    r"^(?:arc:|plan:|architectural plan|research:|spike:|umbrella:|radar|daily goals"
    r"|flywheel arc (?:daily ledger — \d{4}-\d{2}-\d{2} — |— (?:engineering batch — |run [a-z] — |day \d+ — run [a-z]: ))"
    r"|merge sequence \d{4}-\d{2}-\d{2}:\s+#\d+(?:,\s+#\d+)*$"
    r"|high-value automation fix candidates$)", re.I)
CLOSES = re.compile(r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+(?:([\w.-]+/[\w.-]+))?#(\d+)", re.I)
TITLE_GH = re.compile(r"\bGH-(\d+)\b")
FENCED_CODE = re.compile(r"```.*?```", re.S)
REF_BACKTICK = re.compile(r"`((?:PR\s+)?#\d+)`", re.I)
CHECKBOX = re.compile(r"^\s*(?:[-*+]|\d+\.)\s*\[([ xX])\]")
ATOMIC_REF = re.compile(r"(?<![\w/-])(?:([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+))?#(\d+)\b")
INLINE_BACKTICK = re.compile(r"`[^`\n]*`")
HELD_LINE = re.compile(r"^\s*(?:[-*]\s*)?(?:\*\*)?HELD:(?:\*\*)?", re.I | re.M)
BLOCKED_BY = re.compile(r"\bblocked\s+by\s+(?:PR\s+)?#(\d+)\b", re.I)
AFTER_ACTIVE = re.compile(
    r"(?:^\s*(?:[-*]\s*)?(?:\*\*)?(?:gated\s+on|depends\s+on|wait\s+for|after)\s+(?:PR\s+)?#(\d+)\b"
    r"(?!\s*(?:'s|\u2019s|passed\b|merged\b|landed\b|completed\b|closed\b)))"
    r"|\bafter\s+(?:PR\s+)?#(\d+)\s+(?:lands?|merges?|is\s+merged|completes?|closes?)\b",
    re.I | re.M,
)
OP_DECISION_CLOSE = re.compile(r"^operator\s+decision\s*:\s*close\b", re.I)
OP_DECISION_HOLD = re.compile(r"^operator\s+decision\s*:\s*hold\b", re.I)
OP_DECISION_PROCEED = re.compile(r"^operator\s+decision\b", re.I)


def run_json(argv: list[str], cwd: Path):
    out = subprocess.run(argv, cwd=cwd, capture_output=True, text=True)
    if out.returncode:
        sys.exit(f"build_queue: {' '.join(argv[:3])} failed: {out.stderr.strip()[-300:]}")
    return json.loads(out.stdout or "null")


def origin_slug(root: Path) -> str:
    url = subprocess.run(["git", "-C", str(root), "remote", "get-url", "origin"],
                         capture_output=True, text=True).stdout.strip()
    m = re.search(r"[:/]([\w.-]+/[\w.-]+?)(?:\.git)?$", url)
    if not m:
        sys.exit(f"build_queue: cannot read OWNER/NAME from origin {url!r}; pass --repo-slug")
    return m.group(1)


def load(path: str | None, live):
    return json.loads(Path(path).read_text()) if path else live()


def numbers(csv: str) -> set[int]:
    return {int(x.lstrip("#")) for x in csv.replace(" ", "").split(",") if x}


def fmt(nums) -> str:
    return ", ".join(f"#{n}" for n in sorted(nums))


def closing_refs(body: str, slug: str) -> set[int]:
    """Issues GitHub will close on merge: closing keywords, bare or naming this repository only."""
    return {int(num) for repo, num in CLOSES.findall(body or "") if not repo or repo.lower() == slug.lower()}


def _sanitize_body(body: str) -> str:
    """Strip fenced blocks and wholly quoted inline spans while unwrapping backticked #N refs."""
    cleaned = FENCED_CODE.sub("", body or "")
    cleaned = REF_BACKTICK.sub(r"\1", cleaned)
    return INLINE_BACKTICK.sub("", cleaned)


def operator_decision(issue: dict, owner: str) -> str | None:
    """Return latest --owner first-line Operator decision ('proceed'|'close'|'hold') or None."""
    comments = issue.get("comments") or []
    ordered = sorted(
        enumerate(comments),
        key=lambda pair: ((pair[1].get("createdAt") or ""), pair[0]),
    )
    decision: str | None = None
    for _, comment in ordered:
        author = (comment.get("author") or {}).get("login")
        if author != owner:
            continue
        first_line = ""
        for raw_line in (comment.get("body") or "").splitlines():
            stripped = raw_line.strip()
            if stripped:
                first_line = stripped
                break
        if not first_line:
            continue
        if OP_DECISION_CLOSE.match(first_line):
            decision = "close"
        elif OP_DECISION_HOLD.match(first_line):
            decision = "hold"
        elif OP_DECISION_PROCEED.match(first_line):
            decision = "proceed"
    return decision


def issue_hold_reason(issue: dict, open_refs: set[int]) -> str | None:
    """U15 fail-closed label/body hold detection across all issue types."""
    labels = {(lab.get("name") or "").lower() for lab in issue.get("labels") or []}
    if "status:held" in labels:
        return "label status:held"
    cleaned = _sanitize_body(issue.get("body") or "")
    if HELD_LINE.search(cleaned):
        return "body HELD: marker"
    blocked = BLOCKED_BY.search(cleaned)
    if blocked:
        return f"blocked by #{blocked.group(1)}"
    active_after = AFTER_ACTIVE.search(cleaned)
    if active_after:
        ref = active_after.group(1) or active_after.group(2)
        return f"after #{ref}"
    for m in AFTER.finditer(cleaned):
        ref_num = int(m.group(1))
        if ref_num in open_refs:
            return f"after #{ref_num}"
    return None


def parked_issues(issues, other, decide, owner: str = "", open_refs: set[int] | None = None) -> set[int]:
    """Issues parked by issue rules 1-4 (any creation date): a queued PR must not close them."""
    refs = open_refs or set()
    by_num = {i["number"]: i for i in issues}
    parked: set[int] = set(other)
    for num in decide:
        it = by_num.get(num)
        dec = operator_decision(it, owner) if (it and owner) else None
        if dec not in ("proceed", "close"):
            parked.add(num)
    for it in issues:
        num = it["number"]
        dec = operator_decision(it, owner) if owner else None
        if dec == "hold":
            parked.add(num)
        elif DECISION.search(it["title"]) and dec not in ("proceed", "close"):
            parked.add(num)
        elif issue_hold_reason(it, refs) is not None:
            parked.add(num)
    return parked


def classify_prs(rows, meta, owner, other, decide, parked, slug):
    """PR rules 1-9. Returns (buckets {A..D: [(n, title, folds)]}, needs [(n, reason)])."""
    buckets: dict[str, list] = {k: [] for k in "ABCD"}
    needs = []
    for row in sorted(rows, key=lambda r: r["pr"]):
        n = row["pr"]
        m = meta.get(n)
        if m is None:
            sys.exit(f"build_queue: PR #{n} is in pr_minder output but not in the PR metadata")
        title = row["title"]
        closing = closing_refs(m.get("body") or "", slug)
        closes = sorted(closing | {int(x) for x in TITLE_GH.findall(m.get("title") or title)})
        if n in other:
            needs.append((n, f"PR #{n} {title}: owned by another session; remind only"))
        elif n in decide:
            needs.append((n, f"PR #{n} {title}: operator decision"))
        elif closing & parked:
            needs.append((n, f"PR #{n} {title}: merging it would close parked {fmt(closing & parked)}"))
        elif row["held"] or row.get("inherited_hold"):
            needs.append((n, f"PR #{n} {title}: held ({row['held'] or row['inherited_hold']})"))
        elif ((m.get("author") or {}).get("login")) != owner:
            needs.append((n, f"PR #{n} {title}: authored by {(m.get('author') or {}).get('login')}, not {owner}"))
        elif row["draft"]:
            buckets["D"].append((n, title, closes))
        elif row["conflicting"] or row["failing"] or m.get("mergeable") == "CONFLICTING":
            buckets["B"].append((n, title, closes))
        elif row["behind"] or m.get("mergeable") != "MERGEABLE":
            buckets["C"].append((n, title, closes))   # UNKNOWN, or anything not confirmed MERGEABLE
        else:
            buckets["A"].append((n, title, closes))
    return buckets, needs


def parse_daily_goals_refs(body: str, slug: str, self_num: int) -> list[int]:
    """Select the local items a daily-goals body names (queue admission only; hold evidence is read elsewhere).
    With a task list (any checkbox line, GH-1569) only an unchecked checkbox line admits, and only its FIRST
    reference: later `#N` on the line are references, not items. Without one, every `#N` outside a checked line
    is admitted as before. Foreign-repo references (other/repo#123) are consumed atomically, never as #123.
    """
    clean = _sanitize_body(body or "")
    lines = clean.splitlines()
    tasklist = any(CHECKBOX.match(line) for line in lines)
    seen: set[int] = set()
    ordered: list[int] = []
    slug_l = slug.lower()
    for line in lines:
        box = CHECKBOX.match(line)
        if (box and box.group(1) != " ") or (tasklist and not box):
            continue
        refs = list(ATOMIC_REF.finditer(line))
        for m in refs[:1] if tasklist else refs:
            repo_qual, num_s = m.group(1), m.group(2)
            if repo_qual and repo_qual.lower() != slug_l:
                continue
            n = int(num_s)
            if n == self_num or n in seen:
                continue
            seen.add(n)
            ordered.append(n)
    return ordered


def _clear_inherited_acl(folder: Path) -> bool:
    """macOS only: drop access-control entries a folder inherited, so the mode bits alone decide who can
    read. Files created afterwards inherit none. True when nothing inherited remains."""
    if sys.platform != "darwin":
        return True
    return subprocess.run(["/bin/chmod", "-N", str(folder)], capture_output=True).returncode == 0


def _gh_view_issue(num: int, root: Path):
    p = subprocess.run(
        ["gh", "issue", "view", str(num), "--json", "number,title,labels,body,createdAt,comments,state"],
        cwd=root, capture_output=True, text=True,
    )
    if p.returncode != 0:
        return None
    return json.loads(p.stdout or "null")


def classify_issues(issues, cutoff, other, decide, folded, owner: str = "", open_refs: set[int] | None = None, include_ids: set[int] | None = None):
    """Issue rules 1-13. Returns (buckets {E,F,G,H,CLOSE,DECIDED}, needs, not_queued)."""
    refs = open_refs or set()
    buckets: dict[str, list] = {k: [] for k in ("E", "DECIDED", "F", "G", "CLOSE", "H")}
    needs, skipped = [], []
    for it in sorted(issues, key=lambda i: i["number"]):
        n, title = it["number"], it["title"]
        if it["createdAt"][:10] < cutoff and (include_ids is None or n not in include_ids):
            continue
        labels = {lab["name"] for lab in it.get("labels") or []}
        dec = operator_decision(it, owner) if owner else None
        hold = issue_hold_reason(it, refs)
        if n in other:
            needs.append((n, f"#{n} {title}: owned by another session; remind only"))
        elif dec == "hold":
            needs.append((n, f"#{n} {title}: operator decision: hold"))
        elif (n in decide or DECISION.search(title)) and dec not in ("proceed", "close"):
            needs.append((n, f"#{n} {title}: operator decision"))
        elif hold is not None:
            needs.append((n, f"#{n} {title}: held ({hold})"))
        elif n in folded:
            continue
        elif dec == "close":
            buckets["CLOSE"].append((n, title, None))
        elif "merge-batch" in labels or BATCH.search(title):
            buckets["G"].append((n, title, None))
        elif REFACTOR.search(title):
            after = AFTER.search(title) or AFTER.search(it.get("body") or "")
            buckets["H"].append((n, title, int(after.group(1)) if after else None))
        elif "documentation" in labels or MD_FILE.search(title):
            buckets["F"].append((n, title, None))
        elif "bug" in labels or CODE_FILE.search(title):
            buckets["E"].append((n, title, None))
        elif dec == "proceed":
            buckets["DECIDED"].append((n, title, None))
        elif OUT_OF_SCOPE.search(title):
            skipped.append(n)
        else:
            needs.append((n, f"#{n} {title}: unclassified; operator picks scope"))
    return buckets, needs, skipped


def render(args, prb, issb, needs, skipped, folded_map) -> str:
    dg_note = f"; daily-goals #{args.daily_goals}" if getattr(args, "daily_goals", None) else ""
    out = [f"<!-- build_queue.py (GH-1527) as of {args.as_of}; window {args.since_days} days{dg_note}; "
           f"inputs: pr_minder.py --json, gh pr list, gh issue list -->", ""]
    other = f" ({fmt(args.other)})" if args.other else ""
    out += [AUTHORITY.format(owner=args.owner, other=other)]
    out += [f"- DECISION {d} PENDING" for d in args.decision]
    out += ["", "## Queue (execution order)"]
    lines = []

    def with_issues(n, closes):
        hit = sorted(set(closes) & folded_map.get(n, set()))
        return f" (closes {fmt(hit)})" if hit else ""

    for n, title, closes in prb["A"]:
        lines.append(f"#{n} {title}{with_issues(n, closes)}: CLEAN. Wait for review, then merge.")
    for n, title, closes in prb["B"]:
        lines.append(f"#{n} {title}{with_issues(n, closes)}: CONFLICTING or failing. Merge development in, gate, merge.")
    if prb["C"]:
        items = "; ".join(f"#{n} {t}{with_issues(n, c)}" for n, t, c in prb["C"])
        lines.append(f"Mergeability UNKNOWN or behind: {items}. Refresh their state, then land them as one "
                     "merge-cleanup batch from the pinned LANDING_CLONE (--primary \"$LANDING_CLONE\"; the fold/aggregate policy applies to 3+ PRs). Merge-cleanup reconciles after each verified merge; run one post-batch sweep at the end.")
    for n, title, closes in prb["D"]:
        lines.append(f"Draft #{n} {title}{with_issues(n, closes)}: finish or close, with evidence.")
    for n, title, _ in issb["E"]:
        lines.append(f"#{n} {title}: small bug fix through start-task or jog.")
    for n, title, _ in issb["DECIDED"]:
        lines.append(f"#{n} {title}: operator decision recorded — execute via start-task or jog.")
    for n, title, _ in issb["F"]:
        lines.append(f"#{n} {title}: docs fix through express.")
    if issb["G"]:
        lines.append(f"Stale merge-batch and inventory issues {fmt(n for n, _, _ in issb['G'])}: "
                     "close each once it is verified complete.")
    for n, title, _ in issb["CLOSE"]:
        lines.append(f"#{n} {title}: operator decision: close — verify acceptance on development, then close with a comment citing the commit.")
    for n, title, after in issb["H"]:
        gate = f"only after #{after} has landed" if after else "no predecessor named; confirm before starting"
        lines.append(f"#{n} {title}: refactor, {gate}.")
    lines.append("Final QA pass on development: tier 1, plus the full gate in a disposable clone.")
    out += [f"{i}. {line}" for i, line in enumerate(lines, 1)]
    out += ["", "## Needs the operator (the run parks these and keeps going)"]
    out += [f"- {reason}" for _, reason in sorted(needs)] or ["- (none)"]
    out += ["", "## Not queued (arcs, plans, research, spikes, umbrellas, radar, daily goals)",
            f"- {fmt(skipped)}" if skipped else "- (none)", ""]
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo-root", default=".")
    ap.add_argument("--decision", action="append", default=[], metavar='"ID: QUESTION"',
                help="pre-launch decision; adds one `DECISION <id>: <question> PENDING` Authority line (repeatable)")
    ap.add_argument("--out", help="write here instead of stdout")
    ap.add_argument("--owner", help="GitHub login whose PRs the run may merge (default: gh's current user)")
    ap.add_argument("--other-session", default="", help="PR/issue numbers owned by another session (comma list)")
    ap.add_argument("--needs-operator", default="", help="PR/issue numbers that need an operator decision")
    ap.add_argument("--repo-slug", help="OWNER/NAME for qualified closing references (default: from origin URL)")
    ap.add_argument("--since-days", type=int, default=14, help="issue window, counted back from --as-of")
    ap.add_argument("--as-of", default=dt.datetime.now(dt.timezone.utc).date().isoformat(), help="YYYY-MM-DD")
    ap.add_argument("--prs-json", help="saved pr_minder.py --json output")
    ap.add_argument("--pr-meta-json", help="saved gh pr list --json number,author,title,body,mergeable output")
    ap.add_argument("--issues-json", help="saved gh issue list --json number,title,labels,body,createdAt,comments output")
    ap.add_argument("--daily-goals", type=int, help="scope queue to items referenced by this daily-goals issue (ignores --since-days for referenced items)")
    ap.add_argument("--daily-goals-json", help="saved gh issue view <N> --json number,title,body,labels,state,comments output (offline replay)")
    ap.add_argument("--save-inputs", help="after a live run, write its inputs here: pr_minder.json, pr_meta.json, issues.json, replay.json, and daily_goals.json plus lookups.json when scoped")
    ap.add_argument("--lookups-json", help="offline replay only: the lookups.json a --save-inputs run wrote, handed back at the step that asked for each")
    ap.add_argument("--handoff-only", action="store_true", help="#1328 R9 live-repository run: no merge grant, queue lines hand off instead of merging")
    args = ap.parse_args()
    root = Path(args.repo_root).resolve()
    args.other, args.decide = numbers(args.other_session), numbers(args.needs_operator)
    args.decision = [" ".join(d.split()) for d in args.decision]
    cutoff = (dt.date.fromisoformat(args.as_of) - dt.timedelta(days=args.since_days)).isoformat()
    offline_replay = bool(args.prs_json or args.pr_meta_json or args.issues_json or args.daily_goals_json)
    if args.save_inputs:
        if offline_replay:
            sys.exit("build_queue: --save-inputs is for a live run; an offline replay already has saved inputs")
        capture = Path(args.save_inputs).resolve()
        if capture.exists() and (not capture.is_dir() or any(capture.iterdir())):
            sys.exit(f"build_queue: --save-inputs {capture} is not a new or empty folder")
        partial = capture.with_name(capture.name + ".partial")
        if partial.exists():
            sys.exit(f"build_queue: {partial} is in the way; remove it and retry")
        if args.out:
            out_path = Path(args.out).resolve()
            if out_path == capture or capture in out_path.parents:
                sys.exit("build_queue: --out must not be the --save-inputs folder or lie inside it")
    lookups: list[dict] = []
    if args.lookups_json:
        if not offline_replay:
            sys.exit("build_queue: --lookups-json applies to an offline replay only")
        lookups = json.loads(Path(args.lookups_json).read_text())
    log: list[dict] = []  # --save-inputs: every extra issue lookup, in call order

    def _view(num: int, step: str):
        if args.lookups_json:
            head = lookups[0] if lookups else None
            if not head or head.get("step") != step or head.get("number") != num:
                sys.exit(f"build_queue: the lookup log is out of step at {step} #{num} (--lookups-json)")
            return lookups.pop(0).get("row")
        row = _gh_view_issue(num, root)
        if args.save_inputs:
            log.append({"step": step, "number": num, "row": row})
        return row

    if offline_replay:
        missing_replay = [
            flag for flag, val in [
                ("--prs-json", args.prs_json),
                ("--pr-meta-json", args.pr_meta_json),
                ("--issues-json", args.issues_json),
                ("--owner", args.owner),
                ("--repo-slug", args.repo_slug),
            ]
            if not val
        ]
        if missing_replay:
            sys.exit(
                "build_queue: offline replay requires complete saved inputs (zero network/git calls); "
                f"missing: {', '.join(missing_replay)}"
            )
    elif not args.owner:
        args.owner = run_json(["gh", "api", "user"], root)["login"]

    minder = root / "skills/2-daily/pr-minder/scripts/pr_minder.py"
    rows = load(args.prs_json, lambda: run_json([sys.executable, str(minder), "--json", "--no-conflict-files", "--repo-root", str(root)], root))
    meta_rows = load(args.pr_meta_json, lambda: run_json(
        ["gh", "pr", "list", "--state", "open", "--limit", "300", "--json", "number,author,title,body,mergeable"], root))
    issues = load(args.issues_json, lambda: run_json(
        ["gh", "issue", "list", "--state", "open", "--limit", "1000", "--search", f"created:>={cutoff}",
         "--json", "number,title,labels,body,createdAt,comments"], root))
    meta = {m["number"]: m for m in meta_rows}
    slug = args.repo_slug or origin_slug(root)
    issues_by_num = {i["number"]: i for i in issues}
    rows_by_pr = {r["pr"]: r for r in rows}
    selected_issue_ids: set[int] | None = None
    scoped_rows = rows
    scoped_issues = issues
    safety_issues = list(issues)
    uninspectable_targets: set[int] = set()

    dg_obj = None
    if args.daily_goals is not None:
        dg_num = args.daily_goals
        dg_obj = None
        if args.daily_goals_json:
            dg_obj = json.loads(Path(args.daily_goals_json).read_text())
            if isinstance(dg_obj, list):
                dg_obj = next((x for x in dg_obj if x.get("number") == dg_num), None)
            elif dg_obj and dg_obj.get("number") is not None and dg_obj.get("number") != dg_num:
                sys.exit(f"build_queue: --daily-goals-json contains issue #{dg_obj.get('number')}, expected #{dg_num}")
        elif dg_num in issues_by_num:
            dg_obj = issues_by_num[dg_num]
        elif offline_replay:
            sys.exit(f"build_queue: daily-goals issue #{dg_num} not found in offline replay inputs (supply --daily-goals-json or include it in --issues-json)")
        else:
            dg_obj = _gh_view_issue(dg_num, root)
        if not dg_obj:
            sys.exit(f"build_queue: daily-goals issue #{dg_num} not found")
        if str(dg_obj.get("state", "OPEN")).upper() != "OPEN":
            sys.exit(f"build_queue: daily-goals issue #{dg_num} is {dg_obj.get('state')} (expected OPEN)")

        refs = parse_daily_goals_refs(dg_obj.get("body") or "", slug, dg_num)
        selected_prs: set[int] = set()
        sel_issues: set[int] = set()
        for num in refs:
            in_meta = num in meta
            in_rows = num in rows_by_pr
            if in_meta and in_rows:
                selected_prs.add(num)
            elif in_meta or in_rows:
                sys.exit(f"build_queue: incomplete PR input for selected PR #{num} (present in {'pr-meta' if in_meta else 'pr-minder'} only)")
            elif num in issues_by_num:
                if str(issues_by_num[num].get("state", "OPEN")).upper() == "OPEN":
                    sel_issues.add(num)
            elif offline_replay and not args.lookups_json:
                sys.exit(f"build_queue: referenced #{num} in daily-goals #{dg_num} is missing from offline replay inputs")
            else:
                fetched = _view(num, "selection")
                if not fetched:
                    sys.exit(f"build_queue: failed to resolve referenced #{num} from daily-goals #{dg_num}")
                if str(fetched.get("state", "OPEN")).upper() != "OPEN":
                    continue
                if num in meta or num in rows_by_pr:
                    sys.exit(f"build_queue: incomplete PR input for selected PR #{num}")
                issues_by_num[num] = fetched
                safety_issues.append(fetched)
                sel_issues.add(num)

        if not selected_prs and not sel_issues:
            sys.exit(f"build_queue: daily-goals #{dg_num} selected zero open issues or PRs after resolution")

        admitted_prs: set[int] = set(selected_prs)
        for r in rows:
            pr_n = r["pr"]
            m = meta.get(pr_n, {})
            if set(closing_refs(m.get("body") or "", slug)) & sel_issues:
                admitted_prs.add(pr_n)

        safety_by_num = {i["number"]: i for i in safety_issues}
        for pr_n in sorted(admitted_prs):
            m = meta.get(pr_n, {})
            for target in closing_refs(m.get("body") or "", slug):
                if target in safety_by_num:
                    continue
                if offline_replay and not args.lookups_json:
                    uninspectable_targets.add(target)
                else:
                    fetched = _view(target, "safety")
                    if fetched:
                        safety_by_num[target] = fetched
                        safety_issues.append(fetched)
                    else:
                        uninspectable_targets.add(target)

        selected_issue_ids = sel_issues
        scoped_rows = [r for r in rows if r["pr"] in admitted_prs]
        scoped_issues = [issues_by_num[n] for n in sorted(sel_issues)]

    open_refs = (
        set(meta.keys())
        | {r["pr"] for r in rows}
        | {i["number"] for i in safety_issues if str(i.get("state", "OPEN")).upper() == "OPEN"}
    )
    parked = parked_issues(safety_issues, args.other, args.decide, args.owner, open_refs)
    parked |= uninspectable_targets

    prb, pr_needs = classify_prs(scoped_rows, meta, args.owner, args.other, args.decide, parked, slug)
    folded_map = {n: set(closes) for k in "ABCD" for n, _, closes in prb[k]}
    folded = set().union(*folded_map.values()) if folded_map else set()
    issb, issue_needs, skipped = classify_issues(
        scoped_issues, cutoff, args.other, args.decide, folded, args.owner, open_refs,
        include_ids=selected_issue_ids,
    )
    open_issues = {
        i["number"]
        for i in scoped_issues
        if i["createdAt"][:10] >= cutoff or (selected_issue_ids is not None and i["number"] in selected_issue_ids)
    }
    # a folded mention is shown only for issues that did not route to Needs-operator (rules 1-2 win)
    folded_map = {n: (c & open_issues) - {i for i, _ in issue_needs} for n, c in folded_map.items()}

    if args.save_inputs:
        cmd = ["python3", "skills/1-hourly/kickstart/scripts/build_queue.py", "--as-of", args.as_of,
               "--since-days", str(args.since_days), "--owner", args.owner, "--repo-slug", slug,
               "--other-session", args.other_session, "--needs-operator", args.needs_operator,
               "--prs-json", str(capture / "pr_minder.json"), "--pr-meta-json", str(capture / "pr_meta.json"),
               "--issues-json", str(capture / "issues.json")]
        for d in args.decision:
            cmd += [f"--decision={d}"]  # one argv so a value starting with "-" replays
        if dg_obj is not None:
            cmd += ["--daily-goals", str(args.daily_goals), "--daily-goals-json", str(capture / "daily_goals.json")]
        if log:
            cmd += ["--lookups-json", str(capture / "lookups.json")]
        if args.handoff_only:
            cmd.append("--handoff-only")
        save = {"pr_minder.json": rows, "pr_meta.json": meta_rows, "issues.json": issues,
                "replay.json": {"as_of": args.as_of, "since_days": args.since_days, "owner": args.owner,
                                "repo_slug": slug, "other_session": args.other_session,
                                "needs_operator": args.needs_operator, "daily_goals": args.daily_goals,
                                "replay_command": " ".join(shlex.quote(c) for c in cmd)}}
        if dg_obj is not None:
            save["daily_goals.json"] = dg_obj
            save["lookups.json"] = log
        capture.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.mkdir(partial, 0o700)   # exclusive, and owner-only: the capture holds issue and PR bodies
        except OSError:
            sys.exit(f"build_queue: {partial} is in the way; remove it and retry")
        if not _clear_inherited_acl(partial):
            shutil.rmtree(partial, ignore_errors=True)
            sys.exit(f"build_queue: inherited access entries on {partial} could not be cleared; the capture is not written")
        for name, obj in save.items():
            fd = os.open(partial / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w") as handle:
                handle.write(json.dumps(obj, indent=1, sort_keys=True) + "\n")
        try:
            os.rename(partial, capture)   # one publish; a folder that appeared since the preflight is not overwritten
        except OSError:
            shutil.rmtree(partial, ignore_errors=True)
            sys.exit(f"build_queue: --save-inputs {capture} was taken after the preflight; the first capture is kept")
    if lookups:
        sys.exit(f"build_queue: the lookup log has {len(lookups)} unused entries (--lookups-json)")
    text = render(args, prb, issb, pr_needs + issue_needs, skipped, folded_map)
    if args.handoff_only:
        text = handoff_only(text)
    if args.out:
        Path(args.out).write_text(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
