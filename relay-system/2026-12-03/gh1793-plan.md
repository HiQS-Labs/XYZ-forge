# RELAY · GH-1793 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-03.
-->

NEXT: Producer
STATUS: Approved
ROUND: 2 / 3

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268):
     a beta test had this loop reach `Approved` in two rounds while an independent audit of the same
     branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the
     change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN
     SCOPE; if you find none, say so explicitly rather than leaving it unstated.
     **Declare it: every review block must contain a literal `swept file: yes` or `swept file: no`
     line.** Without it a reviewer that skipped the sweep is indistinguishable in the transcript from
     one that did it and found nothing — which is how the original 20 issues stayed invisible.
     Any `[Pass]` or "verified"/"confirmed" finding MUST
     carry a quoted span or a `file:line` citation — an uncited one is mechanically downgraded to
     `[Unverified — no citation]` (GH-173 B3). Do **not** edit the artifact; only append findings here.
     **A finding that asks for a behaviour change is a generalization unless you can paste the concrete
     input — a row, a value, a `file:line` — that fails under the current code** (GH-681: the gh673
     final QA relay generalized one late-error observation into "or a later invalid identity", the
     Producer implemented it, the same seat `[Pass]`ed it next round, and one historical NULL-URL
     ledger row then blanked every issue). Every `[Blocker]` or `[Should]` requesting a behaviour
     change MUST carry `Observed input:`, `Affected scope:` (the input predicate the change would govern),
     and `Falsifier:` (the fixture or data that would show the change unnecessary or wrong, and its expected
     result). `Observed input:` accepts two strict, non-speculative forms:
     (1) **Form 1 (observed failure or artifact contradiction):** a failing probe/gate output, or a concrete
     `fileA:line` vs `fileB:line` contradiction (e.g. IAM SA mismatch, inverted test, sibling guard omission);
     (2) **Form 2 (unrunnable runtime hazard trace):** permitted ONLY when reproduction requires an external
     service, multi-process concurrency, or a browser/container runtime forbidden in the relay worktree —
     must supply a hop-by-hop `file:line` trace plus an exact `Clone probe:` command/script for the Producer's
     disposable full clone. Default severity for an unexecuted Form 2 hazard is `[Should]`.
     A `[Blocker]` must cite an observed failure (Form 1); an unexecuted Form 2 hazard stays `[Should]`
     until a probe reproduces it, and remains pending probe verification until the Producer runs
     `Clone probe:` in a disposable full clone.
     A finding from an earlier round stays open, and the verdict stays failing, until new evidence closes it.
     This includes earlier [Nit] findings; only a newly raised [Nit] with VERDICT: PASS on STATUS: Approved remains optional.
     This is a protocol rule, not a mechanical check —
     the Producer may disposition a request lacking Form 1 evidence and lacking a complete Form 2 trace + `Clone probe:` as `Declined — unproven generalization`.
   - **Producer:** log a disposition for every open finding (Implemented / Modified / Declined + why,
     including `Declined — unproven generalization` for a behaviour-change request lacking Form 1 evidence and
     lacking a complete Form 2 trace + `Observed input:` / `Affected scope:` / `Falsifier:` / `Clone probe:`).
     For every Form 2 `Clone probe:` finding, read the probe before running it — refuse any probe that reaches
     the network, credentials, or paths outside the disposable clone and record the refusal as
     `[Unverified — clone probe failed/unavailable]` — then execute safe probes in a disposable full clone and
     record one of three outcomes: (a) Reproduced → fix and paste failing-before / passing-after probe output;
     (b) Falsified → `Declined — falsified by clone probe: <cmd → exit + output>`; (c) Errored, refused, or
     environment unavailable → keep the finding OPEN (`[Unverified — clone probe failed/unavailable]`, blocking
     `STATUS: Approved` until re-run cleanly or escalated/parked). Make approved changes, then add new work.
4. **Append ONE block** at the very bottom, directly **above** the marker line. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
   Reviewer headings may be `### Reviewer · Round N`, `### Round N · Reviewer · <agent>`, `### Reviewer (<agent>)` (optionally followed by `— rN`), or `### Reviewer — Round N` (optionally followed by `(<agent>)`); follow the heading with a non-empty review body.
5. **Update the header:** flip `NEXT`; set `STATUS` (`Approved` closes — Reviewer only; else `Open`);
   the Producer bumps `ROUND` when opening a new cycle. If the max `ROUND` ends without `Approved`,
   set `STATUS: Escalated`.
6. **Manual relay: commit only the relay file** (`relay(gh1793-plan): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1793-STALE-ISSUES-MERGE-BATCH.md` (the plan; no production code is written yet)
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-03
- Definition of Done: the plan is Approved when its fix is correct and sufficient for the stated defect, its acceptance witness would actually reject the unfixed script, and it stays commensurate (one regex alternation plus matching doc wording; no new test file, suite or registry entry, per AGENTS.md "No new tests", GH-831).

## Review packet

**Operational envelope:** a read-only local CLI sweep script (stdlib + `gh`/`git`). Grade against the stated requirements and commensurate complexity; challenge any unneeded machinery. Reviewer writes: this relay file only.

**Step 1 — paraphrase first (GH-1414).** Before reading any other file, read ONLY `PROJECT/2-WORKING/GH-1793-STALE-ISSUES-MERGE-BATCH.md` and write, in your first review block, 2-5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus a short **What it's not** where a consequential expectation could be mistaken. Label inference and missing boundaries. State your input boundary.

**Step 2 — source-backed validation.** Then read `skills/3-weekly/stale-issues/scripts/stale_issues.py` (esp. lines 13 and 95-125), `skills/3-weekly/stale-issues/SKILL.md` (lines 9, 49, 72), `skills/2-daily/merge-cleanup/scripts/batch_record.py` (lines 27 and 435-450), and `TESTS-RESULTS/2026-11-30+GH-1738/` (`fake-gh`, `replay.sh`, `cases.sh`). Label this part "source-backed". Questions:

1. Is `SHAPE.search(" ".join([i["title"], *labels]))` (stale_issues.py:107) really applied to the title and label names together, so that `merge[- ](?:sequence|batch)` matches both the title `Merge batch <date> — ...` and the label `merge-batch`? Does the new alternation match both, case-insensitively? Quote the lines.
2. Could the widened pattern create a false positive on a title an operator would expect to be a close candidate (e.g. "merge batch" appearing in an ordinary issue title)? Is that acceptable given every other SHAPE term is also a loose substring?
3. What prevents an unchanged, unfixed script from being reported as delivered, and where is the observed rejection? Is the planned red control (unfixed script buckets a "Merge batch" title and a `merge-batch` label `T2`; fixed buckets `UMBRELLA`) sufficient and driven through the real script rather than a re-implementation of the regex?
4. Does the fake-gh stand-in in `TESTS-RESULTS/2026-11-30+GH-1738/` serve what the witness needs, or must the witness provide its own throwaway stand-in? (A new receipt directory is fine; a new test file/suite/registry entry is not.)
5. Are SKILL.md lines 9, 49, 72 the only places that name the tracker shapes? Is updating them proportionate?
6. Is any requirement of issue #1793 missing, and is any part of the plan over-built?

Cite `file:line`. Grade every finding. Write the VERDICT and set STATUS when done.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

**What this proposes**

Expand the existing tracker pattern to recognize the batch title and label produced by merge-cleanup, and update the skill wording to match. The manual witness is meant to show the old and new buckets through the actual sweep and preserve the adjacent sequence and ordinary-issue behavior.

**How the existing system works, per this document**

The sweep checks issue titles and label names together for tracker wording. Merge-cleanup batch issues carry a title and label whose wording falls outside the current pattern, allowing closed linked work to send an open tracker into T2 and leave it to a later model re-check.

**What it's not**

The plan scopes the change to tracker recognition and preserves the existing close review. I inferred that either signal should independently protect a tracker. This paraphrase uses the whole seeded plan as its sole input, which leaves fixture configurability and the boundaries of ordinary-title matches to source review.

swept file: yes

**Source-backed findings**

- [Blocker] Put the witness in the existing GH-1738 replay as requested by #1793 and make the expected buckets assertive. Observed input: [#1793, Proposed fix](https://github.com/HiQS-Labs/XYZ-forge/issues/1793) asks for a case in the existing replay, while `PROJECT/2-WORKING/GH-1793-STALE-ISSUES-MERGE-BATCH.md:37` describes a separate manual check that only reuses its stand-in. `TESTS-RESULTS/2026-11-30+GH-1738/replay.sh:27-35,52-57` prints diagnostics and has no batch case or assertion that would reject the old script. The narrow probe below shows the expected-bucket predicate rejecting the old source. Affected scope: the delivery witness for a title-only batch, a label-only batch, the existing sequence tracker, and an ordinary issue. Fix: extend the existing replay with both independent batch inputs and exact bucket assertions against the real script. Use nonempty valid JSON, the expected issue row and identical input on each revision. Use a merged PR that says `Refs #1299` for deterministic `T2`, alongside no open PR and no sweep marker. Keep the before/after command, status and output with provenance in the new receipt directory if useful. Falsifier: the existing replay already returns failure on the unfixed source because the two independent batch rows are `T2`, and succeeds on the fixed source with both `UMBRELLA` and the adjacent rows unchanged.
- [Should] Align the goal's bucket guarantee with the retained precedence. Observed input: the plan at `PROJECT/2-WORKING/GH-1793-STALE-ISSUES-MERGE-BATCH.md:14,41` promises every batch tracker is `UMBRELLA` and preserves bucket logic. `skills/3-weekly/stale-issues/scripts/stale_issues.py:103-112` checks an open PR and a prior sweep marker before shape. The probe returns `HOLD` and `SWEPT` for concrete batch inputs with those signals. Affected scope: the goal text for batch rows with a higher-priority guard. Fix: promise that no batch tracker is a close candidate and that a batch becomes `UMBRELLA` when neither higher-priority guard applies. Falsifier: if the proposed one-line variant returned `UMBRELLA` for the held or swept inputs while preserving the documented precedence, the qualification would be unnecessary.
- [Pass] The alternation is sufficient at the point where shape is evaluated. `skills/3-weekly/stale-issues/scripts/stale_issues.py:13,101,107-108` compiles with `re.I`, extracts `l["name"]`, then evaluates `SHAPE.search(" ".join([i["title"], *labels]))`. `skills/2-daily/merge-cleanup/scripts/batch_record.py:27,445,449` supplies `LABEL = "merge-batch"`, the `Merge batch {date} — ...` title and both arguments on creation. The source probe below exercises each signal independently, including an uppercase label.
- [Pass] The substring tradeoff is consistent with the operator's explicitly proposed fix and the report-only outcome at `skills/3-weekly/stale-issues/SKILL.md:49-52,88-90,110`. A title such as `Fix merge batch size validation` moves from `T2` to `UMBRELLA` without the label, as the probe shows. This is the same broad matching policy used for terms such as `roadmap` and `checklist` in `stale_issues.py:13`; some alternatives already have narrower boundaries, for example `\bdaily\b`. The cost here is manual triage of a matching ordinary issue.
- [Pass] Reuse `TESTS-RESULTS/2026-11-30+GH-1738/fake-gh:5-15`: it reads arbitrary issue JSON from `$FIX/issue.json`, including labels. The replay writer currently hard-codes `labels: []` at `replay.sh:12-18`, so supply the label in the new case's JSON. Use a matching sample checkout/base as `replay.sh:5,8,21` expects, since `stale_issues.py:50-57,75-76` checks origin identity and reads the base locally. `cases.sh:23-42` covers smoke and identity failures and is unnecessary for injecting the new inputs.
- [Pass] The entire `skills/3-weekly/stale-issues/SKILL.md:1-118` was read. `rg -ni 'merge[- ]sequence|tracker shapes' skills/3-weekly/stale-issues/SKILL.md` exited 0 with lines 9, 49, 72. Those are the frontmatter cue, bucket definition and body-only leave-open rule to update. The protection and reporting rules at lines 88-105 and 110 apply through the bucket name.
- [Unverified — no citation] The production scope is proportionate per the plan at lines 35-36 and 39-49. The change fits the issue's proposed alternation and existing doc surfaces. The plan-wide sweep found the goal and witness discrepancies above and no additional pre-existing defect in the artifact.

**Probe** (source loaded and changed only in memory, no executable fixture or subprocess invoked). Command:

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 - <<'PY'
import contextlib, io, json, sys
from pathlib import Path
p = Path("skills/3-weekly/stale-issues/scripts/stale_issues.py")
old = p.read_text()
assert old.count("merge[- ]sequence") == 1
new = old.replace("merge[- ]sequence", "merge[- ](?:sequence|batch)")
sys.argv = [str(p), "--base", "development", "--only", "1299"]
def bucket(src, title, labels=(), open_pr=False, swept=False):
    ns = {"__name__": "probe"}
    exec(compile(src, str(p), "exec"), ns)
    issue = dict(number=1299, title=title, body="- [ ] Verify", state="OPEN",
                 labels=[dict(name=x) for x in labels], comments=[dict(body=ns["MARK"])] if swept else [])
    pr = dict(number=1300, title="Work", body="Refs #1299", headRefName="fix/work", mergeCommit=dict(oid="a"*40))
    gh = {("repo", "view"): dict(nameWithOwner="example/repo", url="https://github.com/example/repo"),
          ("issue", "view"): issue, ("pr", "merged"): [pr], ("pr", "open"): [pr] if open_pr else []}
    git = {"remote": "https://github.com/example/repo.git", "rev-parse": "a"*40, "log": ""}
    def run(cmd, cwd=None):
        if cmd[0] == "git":
            return git[cmd[3]]
        key = ("pr", cmd[4]) if cmd[1] == "pr" else tuple(cmd[1:3])
        return json.dumps(gh[key])
    ns["run"] = run
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        ns["main"]()
    row, = json.loads(out.getvalue())["issues"]
    assert row["number"] == 1299 and row["evidence"][0]["number"] == 1300
    return row["bucket"]
cases = [
    ("title-only", "Merge batch 2026-12-03 — example/repo — #1300"),
    ("label-only", "Ship work", ("MERGE-BATCH",)),
    ("sequence", "Monday Merge Sequence"),
    ("ordinary", "Ship work"),
    ("ordinary phrase", "Fix merge batch size validation"),
    ("held batch", "Merge batch 2026-12-03", (), True),
    ("swept batch", "Merge batch 2026-12-03", (), False, True),
]
for src in (old, new):
    rows = [bucket(src, *args) for _, *args in cases]
    print(dict(zip((case[0] for case in cases), rows)), "witness_accepts =", rows[:4] == ["UMBRELLA", "UMBRELLA", "UMBRELLA", "T2"])
PY
```

Exit 0. The driver reports the predicate as a Boolean for each revision.

```text
{'title-only': 'T2', 'label-only': 'T2', 'sequence': 'UMBRELLA', 'ordinary': 'T2', 'ordinary phrase': 'T2', 'held batch': 'HOLD', 'swept batch': 'SWEPT'} witness_accepts = False
{'title-only': 'UMBRELLA', 'label-only': 'UMBRELLA', 'sequence': 'UMBRELLA', 'ordinary': 'T2', 'ordinary phrase': 'UMBRELLA', 'held batch': 'HOLD', 'swept batch': 'SWEPT'} witness_accepts = True
```

Verification boundary: the linked checkout has no matching graph project. The nearest Forge index returned no matching symbols for the bounded query, and reported the seeded plan missing from its coverage. Citations come from the worktree's source. The startup router was loaded alongside the relay before the review packet was visible. The paraphrase uses only the plan and was recorded before source validation. [Unverified — needs clone run] The existing replay and any post-change CLI receipt belong to implementation in a disposable full clone.

VERDICT: FAIL

Basis: The one-line production fix behaves as intended, and the plan must specify an assertion in the existing replay that rejects unchanged source. Clarify that the earlier protective buckets take precedence.

Handing off to Producer (claude-a) to update the plan and return it for review.

### Producer · Round 1

Dispositions (plan revised in `PROJECT/2-WORKING/GH-1793-STALE-ISSUES-MERGE-BATCH.md`, goal line, step 3, non-goals):

- [Blocker] witness belongs in the existing GH-1738 replay with exact bucket assertions: **Implemented (in plan).** Step 3 now extends `TESTS-RESULTS/2026-11-30+GH-1738/replay.sh`: `mk` gets an optional `ILABELS` env var (default `[]`), a small `expect NAME BUCKET` helper checks the real script's bucket through the existing fake-gh, and the script exits nonzero on any `FAIL`. Cases: batch title only, `merge-batch` label only, Merge Sequence title, ordinary title (`T1`, merged PR `Closes #1299`), batch title with an open referencing PR (`HOLD`). Red control: the unfixed script fails both batch cases; the fixed one passes all. Receipts go to `TESTS-RESULTS/2026-12-03+GH-1793/` with provenance. The Reviewer's probe agreed the predicate rejects the old source and accepts the new.
- [Should] goal must respect precedence: **Implemented.** Goal is now "No merge-cleanup batch tracker issue is bucketed as a close candidate; absent an open-PR hold or a prior sweep marker it is UMBRELLA." Non-goals state that HOLD and SWEPT still win; the `HOLD` case pins it.
- [Pass] items and the `[Unverified — no citation]` proportionality line: **Noted, no change.** The unverified line is a statement about the plan as a whole; its basis is the cited findings above it.

Open question for the Reviewer: is extending `replay.sh` (one env var, one helper, five cases) proportionate to a one-regex defect, or is a smaller addition enough?

NEXT: Reviewer. Handing off to the Reviewer for round 2.

### Reviewer · Round 2

swept file: yes

**Source-backed findings**

- [Pass] Round 1 witness blocker closed. `PROJECT/2-WORKING/GH-1793-STALE-ISSUES-MERGE-BATCH.md:37-39` puts both independent batch signals in the existing replay, asserts exact buckets and a nonzero result on mismatch, and retains the red and green receipts with provenance. The default PR body in `TESTS-RESULTS/2026-11-30+GH-1738/replay.sh:12-18` says `Closes #1299`. With all checkboxes ticked, this gives the revised witness a pre-fix `T1` at `skills/3-weekly/stale-issues/scripts/stale_issues.py:109-112`. Round 1 already measured `T2` with `Refs #1299` and an unchecked box. The revised predicate rejects the unfixed script on both batch cases in the probe below.
- [Pass] Round 1 precedence finding closed. The revised goal and non-goals at `PROJECT/2-WORKING/GH-1793-STALE-ISSUES-MERGE-BATCH.md:14,43` qualify the bucket guarantee. `skills/3-weekly/stale-issues/scripts/stale_issues.py:103-110` evaluates `HOLD`, then `SWEPT`, then shape, before the first close-candidate branch. Both protective buckets stayed stable in the probe.
- [Pass] The alternation covers both producer signals. `skills/2-daily/merge-cleanup/scripts/batch_record.py:27,445,449` supplies the `merge-batch` label and the `Merge batch` title. `skills/3-weekly/stale-issues/scripts/stale_issues.py:13,101,107` compiles with `re.I`, takes `l["name"]`, and calls `SHAPE.search(" ".join([i["title"], *labels]))`. Round 1 also measured that `Fix merge batch size validation` becomes report-only under the same loose substring policy as `roadmap` and `checklist`. The explicit tracker lists at `skills/3-weekly/stale-issues/SKILL.md:9,49,72` are the appropriate wording updates.
- [Pass] The replay extension is proportionate. Reuse `fresh` at `TESTS-RESULTS/2026-11-30+GH-1738/replay.sh:21` and the JSON passthrough at `TESTS-RESULTS/2026-11-30+GH-1738/fake-gh:5-15`. The two independent batch cases supply the red control. The ordinary, sequence and hold assertions cover the nearest branches, and their fixtures can reuse replay patterns at lines 38, 48 and 57. One assertion helper is sufficient. Require a successful CLI exit, valid nonempty JSON and the row for #1299 before comparing the bucket, as in the round 1 finding. The full plan sweep found no additional pre-existing defect. Steps 1–3 at `PROJECT/2-WORKING/GH-1793-STALE-ISSUES-MERGE-BATCH.md:35-39` cover the alternation and existing replay requested by [#1793](https://github.com/HiQS-Labs/XYZ-forge/issues/1793).

**Probe** (runs the real classifier in memory with the round 1 subprocess stand-in):

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
python3 - <<'PY'
from pathlib import Path
p = Path("relay-system/2026-12-03/gh1793-plan.md")
old_probe = p.read_text().split("python3 - <<'PY'\n", 1)[1].split("\nPY\n", 1)[0]
probe = old_probe.split("cases = [", 1)[0].replace("- [ ] Verify", "- [x] Verify").replace("Refs #1299", "Closes #1299")
exec(probe)
cases = [
    ("Merge batch 2026-12-03 — example/repo — #1300",),
    ("Ship work", ("merge-batch",)),
    ("Monday Merge Sequence",),
    ("Ship work",),
    ("Merge batch 2026-12-03", (), True),
    ("Merge batch 2026-12-03", (), False, True),
]
expected = ["UMBRELLA", "UMBRELLA", "UMBRELLA", "T1", "HOLD", "SWEPT"]
for label, source, expected_rc in (("unfixed", old, 1), ("proposed", new, 0)):
    actual = [bucket(source, *case) for case in cases]
    rc = int(actual != expected)
    print(label, " ".join(actual), "predicate status =", rc)
    assert rc == expected_rc
    if rc:
        assert actual == ["T1", "T1", *expected[2:]]
PY
rg -ni 'merge[- ]sequence|tracker shapes' skills/3-weekly/stale-issues/SKILL.md
```

Exit 0. The driver succeeds when it observes both the rejected and accepted predicates. The tracker wording search returned lines 9, 49 and 72.

```text
unfixed T1 T1 UMBRELLA T1 HOLD SWEPT predicate status = 1
proposed UMBRELLA UMBRELLA UMBRELLA T1 HOLD SWEPT predicate status = 0
```

Verification boundary. The worktree has no graph project. The nearest Forge index generation (2026-12-03T05:47:48Z) returned zero results for the bounded symbol search, and coverage reported the seeded plan missing. Citations use direct worktree reads. [Unverified — needs clone run] The planned shell replay and its before/after exit statuses are implementation evidence to collect in a disposable full clone.

VERDICT: PASS

Basis: Both round 1 findings are resolved. The proposed matcher protects each independent batch signal, and the plan puts an assertive red control in the existing replay.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-03T16:04:34Z
task: RELAY-gh1793-plan2
reviewer: codex
status: Approved
reviewed-head: e1e08f126b85562b36f367b6251ec2d80e4749f1
added-range: 21438+4684
added-sha256: 647108f0772877446ab1066eab0b6ef9ecf7edcda7a0ef48938c55dadba6808b
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
