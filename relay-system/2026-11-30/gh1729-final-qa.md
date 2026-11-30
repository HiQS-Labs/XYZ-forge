# RELAY · GH-1729 final QA (checkout-retirement contract)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
-->

NEXT: Reviewer
STATUS: Open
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
6. **Manual relay: commit only the relay file** (`relay(gh1729-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1729-CHECKOUT-RETIREMENT-GAPS.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1729-CHECKOUT-RETIREMENT-GAPS.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-30
- Definition of Done: issue #1729 items 1, 2, 3 and 5b are satisfied by the committed diff, with every `WORKTREE-SAFETY.md` §7
  fail-closed rule intact, the plan's Acceptance table met, and commensurate complexity.

### Packet (final QA, GH-1414 paraphrase first)
Read ONLY the plan above first and write 2-5 sentences each under **What this proposes** and **How the existing system works,
per this document** (plus **What it's not** if useful). Then read the requirements and sources and give a source-backed assessment.

### Requirements and sources
- Approved scope: issue #1729 (`gh issue view 1729 --repo HiQS-Labs/XYZ-forge`): kickstart + flywheel run-closeout retirement
  including `jog-preserved-*` retry refs; conveyor post-PR retirement with `Checkouts retired:` / `Checkouts preserved:` in Handoff;
  start-task Checkout Manifest, Step 7 and Step 9 for task scratch directories and verified-synthetic repro refs in `-verify`/`-gate`
  helpers. Zero overlap with #1726 (merge_cleanup scratch retention). Operator authorized these additions.
- The change: `git diff 373470f7b..HEAD -- skills/` (four SKILL.md files) plus the full current text of each changed section.
  Evidence: `TESTS-RESULTS/2026-11-30+GH-1729/` (SUMMARY.md, smoke-receipt.md, smoke-run.log, smoke-gh1729.sh.txt, a1 grep, provenance.jsonl).
- Prior review: plan QA `relay-system/2026-11-30/gh1729-plan-qa.md` (3 rounds, Escalated at the cap; round 3 `[Pass]`ed all SKILL.md
  text and raised two evidence-script blockers which the Producer then fixed without a fourth round). Verify those fixes in the
  retained script and log rather than trusting the disposition. Driver facts: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`
  (`retire_published_checkouts`), `scan_clones.py` (`published_pr_head`), `utils/py/jog_run.py` (`_jog_align_target`), `WORKTREE-SAFETY.md` §3, §7.
- Citations that must stay exact: `kickstart/SKILL.md` cites `start-task/SKILL.md:283-296`, `flywheel/SKILL.md:109-120` and `FS:154-165`.

### Operational envelope
Single-maintainer repo; docs-only change; no new suite or registry entry (`AGENTS.md` "No new tests", GH-831). `test/gh615` and
`test/gh616` are retired suites; gh615 is red on base for stale GH-1518 pins and is out of scope. Grade against #1729's stated scope and
commensurate complexity; do not ask for a new tool, script, scheduler or test. A wording-only finding is `[Nit]`. Hosted checks and
the classified pre-push gate run after this review.

### Questions
1. Is each of items 1, 2, 3 and 5b met, with the mandatory report lines, and does any new text weaken a §7 rule or widen deletion authority?
2. Do the instructions match the real driver (admission predicate, `path == primary` refusal, no-PR and deleted-branch routes, `--integration-branch`)?
3. Are the retry-ref and synthetic-ref proofs safe (exact ancestry, worktree-family check, `--no-overwrite-ignore`, compare-and-delete), and does any input satisfy them while losing real work?
4. Do the smoke receipt, log and script (final versions) observe what they claim, including the round 3 fixes (inner checkout audited before the enclosing move; no write outside owned scratch)?
5. Are all cited line ranges exact, and is any existing contract test pin broken (compare with the SUMMARY)?
6. Anything missing or over-built?

Add exactly one block headed `### Reviewer · Round 1`. Include a literal `swept file: yes` or `swept file: no` line.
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

**What this proposes.** Put run checkout retirement in Flywheel's closeout and invoke that contract once from Kickstart after its last checkpoint. Give Conveyor a post-PR checkout disposition and give Start-task an inventory and closeout rule for task scratch and recorded synthetic repro commits.

**How the existing system works, per this document.** Merge-cleanup can retire a checkout backed by a qualifying published PR while preserving the primary checkout. Start-task supplies a verified Trash route for checkouts the PR-backed driver cannot admit, and Jog keeps a diverged development tip under a retry ref that can block retirement.  [Unverified — no citation]

**Source-backed assessment**

- [Blocker] The retained scratch walkthrough prints the safety results but does not use them to guard either initial Trash move. Gate the eligible scratch move on a fresh successful empty scan. Leave the inner fixture in place, or require successful clean status, empty refs/stashes, a sole worktree and the other §7 checks before moving it. Keep the existing enclosing rescan.
  - Observed input: `TESTS-RESULTS/2026-11-30+GH-1729/smoke-gh1729.sh.txt:38-41` uses the scan result only to print “eligible.” Lines 98-99 execute the move even with `ERC=1` or nonempty `OUT`. Lines 100-102 print nested checkout status, refs and stashes and immediately move it, even if a command fails or shows unique state. The branch at lines 103-105 checks only the already-moved checkout's enclosing directory. This contradicts `skills/1-hourly/start-task/SKILL.md:480-486`, `WORKTREE-SAFETY.md:284-305`, and the claimed preconditions in `TESTS-RESULTS/2026-11-30+GH-1729/smoke-receipt.md:27-30`. The positive log at `TESTS-RESULTS/2026-11-30+GH-1729/smoke-run.log:82-88` shows the sequence but does not distinguish conditional execution from unconditional execution.
  - Affected scope: The A5 eligible-directory move on a failed or nonempty scan, and the nested fixture move on a failed audit, dirty tree, local ref/stash, or dependent worktree.
  - Falsifier: Retain a failing scan and a nested checkout with a failing query or a local-only ref. Both original paths must stay put and emit preservation evidence. For the positive case, the eligible scratch moves only after the checked empty scan, and any enclosing scratch moves only after the inner checkout has been independently cleared and the enclosing scan succeeds empty.

- [Should] Give the run-owned publication clone an explicit Step 9 route when it has only published checkpoint history and no owning PR. Reuse the same independent verification and preserve on unknown state.
  - Observed input: `skills/1-hourly/kickstart/SKILL.md:569-572` distinguishes the publication clone on `development` from the separately named checkpoint clone. `utils/py/jog_run.py:2705-2719` fast-forwards the publication checkout to the wake checkpoint and pushes that commit directly to `refs/heads/development`, without a PR. `skills/2-daily/flywheel/SKILL.md:301-302,313-327` includes the publication clone in the audit but only names the checkpoint, deleted-head MERGED PR and landing clone as independent-route cases. `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3018-3027` requires a positive PR for the other route.
  - Affected scope: A completed Jog wake's publication clone with no owning PR and exact remote ancestry for its checkpoint.
  - Falsifier: The instructions route that clone to the Step 9 audit, with recoverable Trash available only after all refs/HEAD and §7 checks pass. A local-only ref, session or failed remote proof still yields an explicit preservation reason.

- [Should] Guard the adjacent retry-ref fixture's mutations and report what it actually proves.
  - Observed input: `TESTS-RESULTS/2026-11-30+GH-1729/smoke-gh1729.sh.txt:69-89` prints the ancestry result for A but runs compare-and-delete independently of that result and without a worktree attachment check. Lines 92-94 delete B even if its detach fails. This conflicts with `skills/2-daily/flywheel/SKILL.md:331-339` for A and the guarded detach in `skills/1-hourly/start-task/SKILL.md:487-499` for fixture cleanup. The A5 log shows deletion on a successful ancestry check and B retained during the intermediate preview (`TESTS-RESULTS/2026-11-30+GH-1729/smoke-run.log:41-65`).
  - Affected scope: A5 runs where A's proof or attachment query fails, or the fixture cleanup cannot detach before deleting B.
  - Falsifier: The existing walkthrough leaves A untouched if ancestry or worktree proof fails, and leaves B untouched if detach fails. A passing run retains the intermediate driver output naming B, with the final removal clearly identified as fixture cleanup.

- [Pass] The fixed sibling redirect is gone. The positive scan captures output in memory and the negative scan's output goes under its owned scratch path (`TESTS-RESULTS/2026-11-30+GH-1729/smoke-gh1729.sh.txt:32-41`). In-memory Python probe parsed `provenance.jsonl` and checked `hashlib.sha256(payload).hexdigest() == row["sha256"]` for each of its five nonempty files. Exit 0, five “digest matches” lines including `smoke-gh1729.sh.txt` and `smoke-run.log`. This checks the retained files against their manifest.
- [Pass] The scoped source comparison against `373470f7b` found only the four planned skill changes, including the Step 9 integration-branch forwarding. A1 independently matched all 16 recorded section-scoped predicates with the required base negatives (`TESTS-RESULTS/2026-11-30+GH-1729/a1-section-scoped-grep.txt:1-16`). A3 matched the complete cited text slices: current start-task 283–296 equals base 279–292, and flywheel 109–120 and 154–165 match base at the same positions (`skills/1-hourly/kickstart/SKILL.md:60,662,711`).
- [Pass] The run-owned audit and reporting sites are present at `skills/2-daily/flywheel/SKILL.md:298-307,340-342`, `skills/1-hourly/kickstart/SKILL.md:437-448`, `skills/1-hourly/conveyor/SKILL.md:111-125`, and `skills/1-hourly/start-task/SKILL.md:120-128,429-440`. The driver is reused without changes for items 1, 2, 3 and 5b. `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:2884-2946,3026-3027` confirms primary exclusion, same-origin and safe-root admission, fresh inspection and integration-branch forwarding. `skills/2-daily/merge-cleanup/scripts/scan_clones.py:625-665` confirms live PR state/base and exact fetched branch head. An affirmatively absent head is distinct from a failed fetch in the skill's manual-route instructions (`skills/2-daily/flywheel/SKILL.md:318-326`).
- [Pass] The skill text limits synthetic-ref deletion to a sole checkout, recorded generated commits and paths, published evidence, guarded detach when attached, and expected-old-SHA deletion (`skills/1-hourly/start-task/SKILL.md:487-499`). Flywheel requires exact ancestry and an unattached ref before compare-and-delete (`skills/2-daily/flywheel/SKILL.md:328-339`). Retained H1 output shows the two-worktree control and the eventual preserve-to-Trash transition (`TESTS-RESULTS/2026-11-30+GH-1729/smoke-run.log:15-39`). The published evidence premise was simulated, as disclosed in `TESTS-RESULTS/2026-11-30+GH-1729/smoke-receipt.md:32-38`.
- [Nit] Correct the smoke script's comments at `TESTS-RESULTS/2026-11-30+GH-1729/smoke-gh1729.sh.txt:4,74` to describe the recorded outcome. The selected #1722 head was an ancestor of development (`TESTS-RESULTS/2026-11-30+GH-1729/smoke-run.log:42-44`). Flywheel's summary at `skills/2-daily/flywheel/SKILL.md:329-330` should say the scanner *can* preserve these refs after a squash. The scanner accepts an exact merged head with verified landed merge and matching raw diff (`skills/2-daily/merge-cleanup/scripts/scan_clones.py:742-792`).

A2 and A4 are [Unverified — needs clone run]. The SUMMARY reports green results for the three live pins plus gh616, and gh615 unchanged from base (`TESTS-RESULTS/2026-11-30+GH-1729/SUMMARY.md:7-17`). The registry documents gh615/gh616 retirement (`test/gh306-registry-bidirectional.sh:64-65`). The classified pre-push gate is pending. The merged-head-only positive, actual ignored collision and manual clone retirement routes remain [Unverified — needs clone run], per the smoke receipt. The nearest graph indexed a different checkout (generation 2026-11-29T05:15:28Z), and the graph trace was denied, so driver findings use current source. I swept the seeded plan in full and found no additional pre-existing defect requiring a fix in the reviewed skill scope. No Git command, executable fixture, suite or driver was run during this turn.

Handing off to Producer (claude-a) to make the retained smoke fail closed, update its evidence and cover the no-PR publication clone.

VERDICT: FAIL
Basis: The retained A5 script can move ineligible scratch and an unaudited inner checkout, and the run contract omits a route for Jog's direct-push publication clone.

### Producer · Round 1 dispositions

Revised at the commit that carries this block; smoke re-run, receipt, SUMMARY inputs and `provenance.jsonl` regenerated.

- [Blocker] walkthrough prints safety results without guarding the moves: **Implemented.** The retained script now has `retire_scratch` (move only after `find ... -print -quit` exits 0 with empty output) and `audit_inner` (status empty, 0 refs, 0 stashes, sole worktree), and every move or delete runs behind its check. The log retains four inputs: a failing traversal (rc=1, `PRESERVED`), a nested checkout with a local-only commit (enclosing and inner both `PRESERVED`, still in place afterwards), a clean nested checkout (enclosing preserved, inner audited and retired, enclosing rescanned empty, then moved) and an eligible directory (scan rc=0, moved). Remaining fixture removal is labelled FIXTURE CLEANUP and confirms the fixture's only commit is the recorded synthetic one before moving it.
- [Should] publication clone has no route: **Implemented.** `flywheel/SKILL.md` now says the publication clone has no PR because Jog pushes its wake checkpoint straight to `development`, and that it takes the independent Step 9 route only when its HEAD and every local ref are ancestors of freshly fetched `origin/development` with the same §7 checks; a local-only ref, a live session or a failed remote query preserves it. Not driven by the smoke; the receipt says so.
- [Should] guard the retry-ref fixture mutations: **Implemented.** `retry_ref_delete` checks exact ancestry of the fetched MERGED PR head, a sole worktree and that the ref is not checked out before the delete; the log shows A deleted and B `PRESERVED: not an ancestor of the fetched MERGED PR head`. Fixture B's cleanup runs only after a successful `--no-overwrite-ignore` detach, and is labelled fixture cleanup; the intermediate driver output naming B is retained.
- [Nit] comments and wording: **Implemented.** The script header now says #1722's head is an ancestor of `development` here (merge-commit repo) and that this shows proof commands and negative controls only; `flywheel/SKILL.md` now says the scanner *can* report `PRESERVE_UNPUSHED` "when the scanner cannot prove its commits landed (a squash merge, for one)".
- [Pass] items: no action.

Handing off to Reviewer (codex) for Round 2.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
