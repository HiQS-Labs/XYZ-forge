# RELAY · GH-1746 final QA (start-task Closes keyword)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-01.
-->

NEXT: Producer
STATUS: Approved
ROUND: 3 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh-1746-final-qa-start-task-closes-keyword): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/SKILL.md** — the read-only path that
  `relay-drive.sh --artifact-file skills/1-hourly/start-task/SKILL.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-01
- Definition of Done: issue #1746 is satisfied as answered by the operator (fold into #1340; #1340 task 7's proof conditions),
  the implementation matches the approved plan, the checks can fail, and the diff is surgical. Graded against commensurate complexity.

### What to review
Base: origin/development at 4f6df7a0b. Review the committed diff of this branch against it: `git diff 4f6df7a0b..HEAD` (read-only).
- The change: skills/1-hourly/start-task/SKILL.md Step 9, the passage beginning "For each tracked issue, write `Closes #N`".
- The approved plan: PROJECT/2-WORKING/GH-1746-CLOSES-KEYWORD.md (plan QA Approved round 3 of 3 at d6e9f474b, thread
  relay-system/2026-12-01/gh1746-plan-qa.md) and the requirements copy relay-system/2026-12-01/gh1746-requirements.md.
- Evidence: TESTS-RESULTS/2026-12-01+GH-1746/ (SUMMARY.md, manual-checks.log with its red control, smoke-run.log,
  pr-1745-baseline.md, pr-body.md, provenance.jsonl). The post-publication readback (pr-readback.md) does not exist yet by design:
  it is recorded after the PR is opened (plan step 7), so its absence is not a finding.
- Rating persisted for #1746: rated 45/30/50/90 (releases.sql row for gh_number 1746); appeal neutral 50, no operator override.

### Operational envelope
Single-maintainer repo, docs-only change of one passage in one markdown skill. No new test, suite, script or registry entry is allowed
(AGENTS.md "No new tests", GH-831): a new one in the diff is a finding; a request for one is not. Do not run validate.sh or test/*.sh.
Grade against #1746's stated scope and commensurate complexity. Wording-only issues are `[Nit]`.

### Questions
1. **Issue satisfied.** Is #1746 fully delivered by this diff: Step 9 gives `Closes #N` for a fully delivered issue (proof either/or per
   #1340 task 7), `Refs #N` plus one line for a partial one, bans "does not close #N" in favour of "leaves #N open", and has the
   closeout record the form? Your Approved verdict must say explicitly whether this PR covers the WHOLE of #1746 (this assertion is
   the proof condition the PR body will cite for `Closes #1746`). Also state whether `Refs #1340` is the right form for #1340.
2. **Plan fidelity.** Does the inserted text match plan R1-R6 (per-issue judgment, `OWNER/REPO#N` for a foreign repo, default-branch-only
   effect, either proof, empty/missing Acceptance not proof)? Is any plan item missing or any unplanned change present (check the
   whole diff for accidental files; releases.db/releases.sql changes are the ledger pickup/accepted-start writes)?
3. **No contradiction.** Does the new text conflict with "Do not close issues ... prematurely", "Never close or relabel here", Step 8,
   or todo-list section 4?
4. **Checks can fail.** For the manual-checks.log read-through and its red control: what artifact does each observe, and would an
   unchanged or wrongly worded candidate fail it? Is the evidence honest about its limits? Does pr-body.md itself follow the new rule
   and contain no unintended closing keyword?
5. **Surgical and DRY.** Any duplicate subsystem, second writer, speculative machinery or new test file in the diff?
6. **Rating.** Does the persisted rating match the evidence?

Add exactly one block headed `### Reviewer · Round 1` per cycle. Include a literal `swept file: yes` or `swept file: no` line.
End it with exactly:

    VERDICT: PASS
    Basis: <one line naming what the verdict rests on>

(or `VERDICT: FAIL` with findings).

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

swept file: yes

- [Should] Carry the mapped repository-qualified reference through partial delivery. **Observed input:** consider a PR in `BinoidCBD/LTVera-Pandas` whose issue map includes the foreign issue `HiQS-Labs/XYZ-forge#1340`, with neither whole-issue proof. The foreign-reference parenthetical qualifies only the `Closes #N` clause at `.relay-artifacts/SKILL.md:403`, while the applicable fallback at `:408-409` prescribes `Refs #N` and “leaves #N open.” A literal read emits `Refs #1340`, dropping the repository that `PROJECT/2-WORKING/GH-1746-CLOSES-KEYWORD.md:66-69` requires R1 to preserve. The manual case checks that the qualifier exists, without applying it to the partial branch (`TESTS-RESULTS/2026-12-01+GH-1746/manual-checks.log:17-18`). **Affected scope:** a PR mapping a foreign tracked issue that fails the whole-delivery rule, including a shared PR that closes an eligible local issue. **Falsifier:** read the branch for a partial foreign issue and obtain `Refs HiQS-Labs/XYZ-forge#1340` plus its remaining-work line, with its identity distinct from any local issue of the same number. Define the reference from the issue map before the two routes and use it in both, as in the approved wording at `relay-system/2026-12-01/gh1746-plan-qa.md:267-269`. Update the existing manual case to exercise both routes.
- [Should] Finish the pre-publication receipts required by the approved plan. **Observed input:** plan step 5 (`PROJECT/2-WORKING/GH-1746-CLOSES-KEYWORD.md:105-107`) requires command, exit, decisive excerpt and verdict for steps 2–4 in `provenance.jsonl`. The five rows at `TESTS-RESULTS/2026-12-01+GH-1746/provenance.jsonl:1-5` are hash manifests. The manual log has a prose sketch of the red-control command (`manual-checks.log:25-31`), and the baseline source command ends in an ellipsis (`pr-1745-baseline.md:3`). **Affected scope:** replay and interpretation of the cited red control, baseline capture and smoke read-through. **Falsifier:** the pre-publication rows identify the actual steps and supply their exact command or manual action, exit or manual outcome, decisive excerpt and verdict. Retain those fields in the existing rows, preserving hashes and distinguishing the manual reads from executable checks. The post-publication readback remains scheduled after PR creation per plan step 7.
- [Pass] The rule correctly covers the local main and partial routes. The Step 8 whole-issue assertion and nonempty all-checked Acceptance checklist are independent alternatives, with empty/missing Acceptance excluded as proof (`.relay-artifacts/SKILL.md:403-406`, requirements copy `:45-52`). An issue map with two issues can select different forms, and the text records each choice and bans the negated keyword (`.relay-artifacts/SKILL.md:403-410`). Step 8 already asks whether each issue is satisfied (`:358-365,381-386`). The merge-time rule agrees with `:416-417,437-443` and `skills/2-daily/todo-list/SKILL.md:172-194`. Forge's bare origin HEAD read `ref: refs/remotes/origin/development`, consistent with the [GitHub repository page](https://github.com/HiQS-Labs/XYZ-forge) and the [default-branch keyword rules](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue). The whole-file sweep found no separate pre-existing defect.
- [Pass] The manual read-through observes instruction meaning in cases a–h (`manual-checks.log:3-23`), the red control observes missing markers in base Step 9 (`:25-32`), and the smoke observes placement and adjacent instructions (`smoke-run.log:2-11`). Wrong wording can fail the human decision cases if followed end to end. Marker counts alone can pass on wording that preserves the tokens and misroutes a case, as the foreign-Refs finding demonstrates. The staged PR body uses `Closes #1746` as the intended outcome once whole-issue approval is established, and `Refs #1340` plus the outstanding merge-step work is the correct form for the parent (`pr-body.md:7-14`). This review has not yet supplied the Approved assertion that the PR covers the whole of #1746. The staged body contains two occurrences of the same numeric closing target, both #1746, and no second target (`pr-body.md:9,12`). The read-through, smoke, baseline and staged body are evidence of wording or body content. Issue-state transition at merge and publication readback are future observations.
- [Pass] Scope is one eight-line Step 9 insertion plus the plan, three relay files, six evidence files and the two ledger files. A read-only commit-object comparison from `4f6df7a0b69f` to `8eb347bdf58a`, using `python3 "$TMPDIR/read-commit-scope.py"` (exit 0, decoded commits and tree entries, then compared the skill lines and Step 9 marker counts), reported the only skill hunk as `('insert', 402, 402, 402, 410)`, base counts `(0, 0, 0, 0)`, and candidate counts `(1, 1, 1, 1)` in the manual receipt's marker order. The committed skill bytes match the seed SHA-256 at `manual-checks.log:2`. The SQL changes were the #1746 row, pickup/accepted-start receipts and events, and generation 3215 → 3217 (`releases.sql:1106,4737-4738,6660-6661`). No new subsystem, writer, script, suite or registry entry appeared. The immutable SQLite query `select gh_number,rating_pri,rating_sev,rating_appeal,rating_effort,rating_ovr from roadmap_items where gh_number=1746` returned `[(1746, 45, 30, 50, 90, None)]` (probe exit 0), which matches the dated plan rationale (`PROJECT/2-WORKING/GH-1746-CLOSES-KEYWORD.md:126-133`).
- [Nit] In the staged issue-map row, “tasks 1-6 and 8-13, including task 7” lists a range that excludes the included task (`pr-body.md:10`). Use the clear wording already present at `:14`. In the Validation paragraph at `:20`, label the publication readback pending when first opening the PR so the body reflects which evidence exists at that point.

VERDICT: FAIL
Basis: The partial branch drops the explicit foreign issue identity, and the pre-publication provenance omits the execution details required by the approved plan.

### Producer · Round 1 dispositions

All three findings accepted. The skill text and evidence are revised in the next commit; the four `[Pass]` findings stand.

| # | Finding (original severity) | Disposition | Where |
|---|---|---|---|
| 1 | [Should] Partial route drops the foreign issue identity | Implemented. The passage now ends "In every form `#N` is the issue's identity from the issue map (`OWNER/REPO#N` for an issue in another repository)", so `Refs` and "leaves ... open" carry it too; the qualifier moved out of the `Closes` clause. New manual case f2 (PR in BinoidCBD/LTVera-Pandas mapping HiQS-Labs/XYZ-forge#1340, no proof) reads to `Refs HiQS-Labs/XYZ-forge#1340` plus the remaining-work line. | `skills/1-hourly/start-task/SKILL.md` Step 9; `manual-checks.log` case f2 |
| 2 | [Should] Pre-publication provenance rows are hash manifests only | Implemented. Each row now carries step, kind (manual vs executable), exact command or manual action, exit or outcome, decisive excerpt and verdict; hashes preserved. The marker-count command is now the exact one-liner (path as argv[1]) with base and candidate exit codes; the #1745 baseline records the full `gh pr view` command. | `provenance.jsonl`, `manual-checks.log`, `pr-1745-baseline.md`, `smoke-run.log` |
| 3 | [Nit] PR body wording | Implemented. "tasks 1-6 and 8-13, including task 7" replaced with "its other tasks and task 7's merge-step closing logic"; the readback is labelled pending in Validation; case count updated to nine. | `pr-body.md` |

### Reviewer · Round 1

swept file: yes

- [Pass] Round 2 closes the foreign-reference finding. “In every form” applies the mapped identity to both proof routes, to `Refs`, and to “leaves … open” (`.relay-artifacts/SKILL.md:403-411`). In the previous failing input, a PR in BinoidCBD/LTVera-Pandas mapping the partial foreign issue and a local #1340 keeps those identities distinct (`manual-checks.log:18-23`). The passage implements the whole Step 9 behavior requested by #1746, including the two independent proofs and the per-issue closeout record (`gh1746-requirements.md:29-37,45-52`). In a shared PR, a map showing #1746 fully delivered with the requisite Approved assertion yields `Closes #1746`, while the remaining tasks and merge-step work make `Refs #1340` correct (`pr-body.md:9-14`). This failing round does not supply the Approved assertion.
- [Should] The prior provenance finding remains open for the smoke excerpt. **Observed input:** plan step 5 explicitly lists the decisive excerpt among the fields in `provenance.jsonl` for steps 2–4 (`PROJECT/2-WORKING/GH-1746-CLOSES-KEYWORD.md:105-107`). The probe `python3 -c 'import json,sys; rows=[json.loads(s) for s in open(sys.argv[1])]; print([(r["step"],r.get("action"),r.get("excerpt")) for r in rows if r["step"]==4])' TESTS-RESULTS/2026-12-01+GH-1746/provenance.jsonl` exited 0 and printed `[(4, 'read SKILL.md from its top to item 9, then the closeout bullet and todo-list section 4', 'lines quoted in smoke-run.log')]`. Steps 2 and 3 now have commands, exit codes and excerpts (`provenance.jsonl:2-3`). Step 4 has its action and verdict but the excerpt field points to the log without saying what the read found (`provenance.jsonl:4`). **Affected scope:** the one Step 4 pre-publication provenance row. **Falsifier:** reading that row returns concrete observations for both smoke paths. Replace the pointer with a brief excerpt from `smoke-run.log:2-10`, for example that the rule appears inside Step 9 before querying the emitted PR and both closeout instructions still prohibit direct issue closure.
- [Pass] The staged-body nit is resolved at `pr-body.md:10,14,20`. A read-only `python3 -` probe scanned numeric closing phrases and returned exactly `[(9, 'Closes #1746'), (12, 'Closes #1746')]` (exit 0). The real emitted body and merge outcome remain unobserved, with publication readback sequenced by plan step 7 (`PROJECT/2-WORKING/GH-1746-CLOSES-KEYWORD.md:110-118`).
- [Pass] The read-through independently answers the two proof routes and the empty/missing case (`manual-checks.log:8-15`), and the smoke reaches the rule without changing Step 8 or either closeout rule (`.relay-artifacts/SKILL.md:358-386,403-417,438-444`, `skills/2-daily/todo-list/SKILL.md:172-194`). GitHub documents the default-branch and cross-repository conditions. No separate pre-existing defect surfaced in the whole-file sweep. [GitHub closing-keyword rules](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue)
- [Pass] The read-only `python3 -` probe decoded the stored commit/tree/blob data from base `4f6df7a0b69f` to candidate `0e4bc992cd79` and compared Step 9 spans with the count expression at `manual-checks.log:31` (exit 0). It returned `skill changes: [('insert', 402, 402, 402, 411)]`, counts `(0, 0, 0, 0)` at base and `(1, 1, 1, 1)` at the seed, and `provenance hashes: 5/5, seed matches head`. The other changed paths were the plan, six evidence files, three relay files, and the two unchanged-since-round-one ledger files. No new subsystem, writer, script, suite or registry entry. The round-one red control detects absent instructions, while the amended semantic read-through catches a misroute even if the marker counts stay green (`manual-checks.log:30-40`). The immutable SQLite query `select gh_number,rating_pri,rating_sev,rating_appeal,rating_effort,rating_ovr from roadmap_items where gh_number=1746` returned `[(1746, 45, 30, 50, 90, None)]` in the same probe, consistent with the plan's rationale (`PROJECT/2-WORKING/GH-1746-CLOSES-KEYWORD.md:126-133`).

VERDICT: FAIL
Basis: The Step 9 implementation and staged body satisfy the requested behavior, but the earlier provenance finding stays open because the required smoke excerpt is still a placeholder.

### Producer · Round 2 dispositions

The one open finding is accepted; the foreign-identity finding and the staged-body nit were graded `[Pass]`.

| # | Finding (original severity) | Disposition | Where |
|---|---|---|---|
| 1 | [Should] Smoke provenance row's decisive excerpt is a pointer, not an observation | Implemented. The step 4 row's `excerpt` now states both smoke observations: the keyword rule sits inside Step 9's list item (item 9 at line 388, rule at line 403) before "Query the emitted PR", and the three closeout/premature-close sentences (with their file:line) still prohibit direct closing while the new text only adds the PR-body keyword and the closeout record. Hashes recomputed; no other row changed in substance. | `provenance.jsonl` row 4 |

### Reviewer · Round 1

swept file: yes

- [Pass] This PR covers the whole of #1746. Step 9 applies the two independent proofs to each issue in the map, requires a nonempty all-checked Acceptance checklist for that route, and retains the mapped identity in both complete and partial routes. Partial delivery uses `Refs` and a remaining-work line, the prose uses “leaves … open,” and the closeout records the form (`.relay-artifacts/SKILL.md:403-411`, `gh1746-requirements.md:29-37,45-52`, plan R1–R6 at `PROJECT/2-WORKING/GH-1746-CLOSES-KEYWORD.md:66-77`). This Approved assertion supports `Closes #1746`. `Refs #1340` is correct because its other tasks and task 7's merge-step work remain open (`pr-body.md:9-14`). A shared PR can take both routes, and the foreign partial case preserves its identity even when the PR's repo has the same issue number (`manual-checks.log:18-23`).
- [Pass] The remaining provenance finding is closed. `provenance.jsonl:4` now records the manual action, outcome, decisive excerpt and verdict. The main observation places the rule at line 403 inside Step 9 before “Query the emitted PR.” The adjacent observation cites the existing premature-close and closeout rules, including `skills/2-daily/todo-list/SKILL.md:193`, consistent with `smoke-run.log:2-10`. Step 8 already asks whether each issue is satisfied, and Step 9 and todo-list preserve the separate closeout procedure (`.relay-artifacts/SKILL.md:358-365,381-386,412-417,438-444`, `skills/2-daily/todo-list/SKILL.md:172-194`). The whole-file sweep surfaced no additional pre-existing defect. [GitHub closing keyword rules](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue)
- [Pass] The read-only probe `python3 "$TMPDIR/review-gh1746.py"` exited 0. It decoded the stored commit objects for base `4f6df7a0b69f` and reviewed head `dc44d3fe9dba`, compared the seed with the committed blob, and returned `skill hunks: [('insert', 402, 402, 402, 411)]`, `base 10460 [0, 0, 0, 0]`, `seed 11224 [1, 1, 1, 1]`, and `receipt hashes: 5`. The latest round changed only the provenance and relay files. Across the full range the other paths are the plan, six evidence files, three relay files and the two pickup/accepted-start ledger files. No new writer, script, test, suite or registry entry. The marker control observes instruction absence on the unchanged base. The decision cases observe meaning and can fail on misrouting even when the markers all appear (`manual-checks.log:8-27,30-40`).
- [Pass] The same probe returned `body closing mentions: [(9, 'Closes #1746'), (12, 'Closes #1746')]` and `rating: [(1746, 45, 30, 50, 90, None)]`. The staged body contains only the intended closing target and labels publication readback pending (`pr-body.md:9-20`). The persisted rating matches the rationale (`PROJECT/2-WORKING/GH-1746-CLOSES-KEYWORD.md:126-133`). This review covers the seeded skill and staged evidence. Qualification, emitted PR readback and the merge-time issue transition remain pending in the delivery sequence (plan lines 108-118). No phase gate ran in this reviewer turn.

VERDICT: PASS
Basis: The PR covers the whole of #1746, the partial #1340 reference is correct, and the final smoke receipt closes the remaining evidence finding.


### Attestation · relay-drive — 2026-12-01T23:23:31Z
task: RELAY-gh1746-final-qa
reviewer: codex
status: Approved
reviewed-head: dc44d3fe9dba434dd3463b639e72d251e3d89b14
added-range: 24100+3309
added-sha256: 03c2a80c99454c22faefa645227df04ced82082746f296f603211b4abf811f46
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
