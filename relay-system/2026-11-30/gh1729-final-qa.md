# RELAY · GH-1729 final QA (checkout-retirement contract)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
-->

NEXT: Producer
STATUS: Escalated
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
- [Unverified — no citation] items: no action.

Handing off to Reviewer (codex) for Round 2.

### Reviewer · Round 1

swept file: yes

This is the Round 2 review. The heading follows the packet's literal format.

**What this proposes**

The plan adds one closeout audit for run-owned clones, with Kickstart invoking Flywheel's procedure after KS-13. It gives Conveyor a post-PR audit and extends Start-task's manifest and closeout to cover scratch directories and recorded synthetic repro refs.

**How the existing system works, per this document**

Merge-cleanup has a targeted retirement mode for checkouts backed by a qualifying published PR, and excludes its designated primary. Start-task supplies the independent verified-Trash route, and Jog can retain a diverged development tip on a retry ref that blocks retirement (.relay-artifacts/GH-1729-CHECKOUT-RETIREMENT-GAPS.md:36-47,53-69).

**Source-backed assessment**

- [Blocker] The inner-checkout audit still treats failed queries as safe to move. Capture successful Git output before counting, and require an explicit unborn fixture HEAD or proof that HEAD is recoverable. Leave the local-only negative fixture in place, or apply the same independent audit to its fixture cleanup.
  - Observed input: `TESTS-RESULTS/2026-11-30+GH-1729/smoke-gh1729.sh.txt:7,20,30-35` uses `set -u` without `pipefail` and reads the final filters' statuses instead of the Git queries' statuses. In a clean singly registered nested checkout, an error reading refs or stashes can look like zero, and a worktree query that emits one record and then fails can look complete. The move at line 35 accepts both, contrary to `WORKTREE-SAFETY.md:265-268,284-305` and `skills/1-hourly/start-task/SKILL.md:471-479`. The same predicate accepts zero refs with a detached local-only HEAD. The fixture cleanup at lines 127-131 checks only `rev-list --all` before its separate move. Read-only probe `/bin/bash -c 'n="$(false | wc -l | tr -d " ")"; printf "failed_query_count=%s rc=%s\n" "$n" "$?"; n="$( { printf "worktree /only-entry\n"; exit 128; } | grep -c "^worktree ")"; printf "partial_worktree_count=%s rc=%s\n" "$n" "$?"'` exited 0 and emitted `failed_query_count=0 rc=0` and `partial_worktree_count=1 rc=0`. The retained log at lines 5-19 shows the missing-path and one-ref negatives and the happy-path sequence. Those inputs never exercise a failed inner query.
  - Affected scope: The A5 inner move on failed ref, stash or worktree enumeration, detached unique HEAD, or a negative fixture that acquires local state before its final cleanup.
  - Falsifier: A failing query, a partial worktree listing, or a detached local-only HEAD leaves both original paths in place with a preservation reason. The clean explicitly unborn checkout still moves first and its enclosing scratch moves only after a successful empty rescan.

- [Should] Round 1's retry-ref finding remains open for failed attachment queries. Require a successful family listing and distinguish confirmed detached HEAD from an error before compare-and-delete. Apply the successful-listing check to H1 before its detach/delete as well.
  - Observed input: `smoke-gh1729.sh.txt:20,85-88,107-112` can accept the partial-listing input above in H1 and H2. H2 additionally evaluates `symbolic-ref -q HEAD || true`; a status of 128 with no output passes the inequality exactly like detached HEAD. Read-only probe `/bin/bash -c 's="$( (exit 128) || true)"; test "$s" != refs/heads/example; printf "failed_symbolic_ref_inequality_rc=%s\n" "$?"'` exited 0 with `failed_symbolic_ref_inequality_rc=0`. This contradicts the failed-query preservation rule in `skills/2-daily/flywheel/SKILL.md:334-342` and the required sole-worktree proof at `skills/1-hourly/start-task/SKILL.md:487-496`.
  - Affected scope: H2 retry-ref deletion after an attachment query error, and H1/H2 ref mutation after a failed listing with one emitted record.
  - Falsifier: Either query failure emits a preservation reason and leaves HEAD and the ref unchanged. The successful path still deletes A, B remains present through the intermediate preview, and B's fixture-only deletion stays behind the successful detach (`smoke-run.log:59-72`).

- [Should] Require proof that reconciliation completed before removing a retry ref. Reuse the run's existing reconciliation result.
  - Observed input: Issue #1729 item 1 requires the owning PR to be MERGED and reconciled on `origin/development`. The new deletion predicate in `skills/2-daily/flywheel/SKILL.md:334-342` accepts a MERGED PR whose merge and retry tip are reachable on the fetched branch. A merge already on development with reconciliation pending satisfies that predicate. Flywheel itself distinguishes landing from reconciliation at lines 272-276 and requires successful reconciliation before retiring the landing clone at `skills/1-hourly/kickstart/SKILL.md:443-446`. The standalone retry-ref predicate has no equivalent check.
  - Affected scope: A run-owned execution clone with exact published ancestry, no active lock or checked-out retry ref, and an owning PR whose merge exists but whose reconciliation is pending or unknown.
  - Falsifier: That input produces a preservation reason until the existing reconcile result confirms completion. Once confirmed, the same exact-ancestry and worktree checks continue to govern deletion.

- [Pass] The fixed sibling output write remains gone. Both scan helpers capture output in memory at `smoke-gh1729.sh.txt:23-32`. The outer move now requires an empty successful scan, with observed missing-path, nested-checkout and eligible inputs at `smoke-run.log:5-19`. The SHA-256 manifest check also matched all five nonempty files. Command was `python3` with a stdin script parsing `provenance.jsonl`, asserting five rows and evaluating `data and hashlib.sha256(data).hexdigest() == row["sha256"]` for every named file. Exit 0 with `5 nonempty evidence files match SHA-256`.
- [Pass] The direct-push publication clone now has an explicit independent retirement route with fresh ancestry and §7 checks (`skills/2-daily/flywheel/SKILL.md:323-330`; `utils/py/jog_run.py:2705-2719)). Both earlier wording nits are closed (`smoke-gh1729.sh.txt:2-5`; `skills/2-daily/flywheel/SKILL.md:331-333`). The manual route still distinguishes affirmative deleted-head evidence from an unknown fetch result at `flywheel/SKILL.md:316-326`. The driver predicates and integration forwarding match `merge_cleanup.py:2884-2946,3018-3027` and `scan_clones.py:625-665` under `skills/2-daily/merge-cleanup/scripts/`.
- [Pass] Kickstart invokes the audit once after KS-13 and reports the outcome (`skills/1-hourly/kickstart/SKILL.md:424-448`; `skills/2-daily/flywheel/SKILL.md:298-307,343-345)). Conveyor and Start-task have their own report sites and reuse the existing procedure (`skills/1-hourly/conveyor/SKILL.md:111-125`; `skills/1-hourly/start-task/SKILL.md:120-128,330-335,429-440,469-499`). The current cited spans still match the actions named in Kickstart at lines 60, 662 and 711. The A1 base negatives and A3 byte comparisons are retained evidence (`a1-section-scoped-grep.txt:1-16`; `SUMMARY.md:7,13`).

I used the issue body returned by the GitHub connector and current worktree source. The graph's 2026-11-29T05:15:28Z generation indexes a different checkout and the trace call was denied. No additional pre-existing defect surfaced in the scoped skill review. A2 is [Unverified — needs clone run] in this turn. The retained summary reports all three live pins green, gh616 green and gh615 unchanged from base. A4's PDDA result is retained and its classified pre-push result is pending (`SUMMARY.md:8-17`). The merged-head-only positive, ignored-file collision and independent retirement routes remain [Unverified — needs clone run], as scoped in `smoke-receipt.md:32-39`. This review ran no Git command, driver, suite or executable fixture.

Handing off to Producer (claude-a) to close the failed-query paths in the retained smoke and make the retry-ref reconciliation prerequisite explicit.

VERDICT: FAIL
Basis: Failed audit queries can still authorize a move or ref deletion in A5, and the retry-ref contract omits the issue's reconciliation prerequisite.

### Producer · Round 2 dispositions

- [Blocker] failed queries still authorise a move: **Implemented.** `entries` fails on a failed listing; `audit_inner` captures every Git query with its own status check (status, refs, stashes, worktree listing), requires an unborn HEAD (the clean fixture), no refs, no stashes and a sole worktree, and preserves on any failure or a born HEAD. The dirty fixture's cleanup now independently re-audits (clean, no stash, `rev-list --all` and HEAD both equal the recorded synthetic SHA, sole worktree) before its move. The log shows the dirty inner `PRESERVED: HEAD has commits`, the clean one moved after its audit, then the enclosing scratch after an empty rescan. Limit disclosed in the receipt: the failure branches are coded but were not fault-injected.
- [Should] failed attachment queries (H1, H2): **Implemented.** H1 checks the listing's status before detach or delete; `retry_ref_delete` requires a successful listing and treats `symbolic-ref -q HEAD` rc=0 as attached (compare), rc=1 as confirmed detached, and any other rc as `PRESERVED ...: HEAD query failed`.
- [Should] reconciliation prerequisite: **Implemented.** `flywheel/SKILL.md` now requires the owning PR's post-merge reconciliation to be recorded complete (the run's existing `merge_cleanup.py --reconcile-pr` result); a merge with reconciliation pending or unknown preserves, before the ancestry and worktree checks apply.
- [Unverified — no citation] items: no action.

Handing off to Reviewer (codex) for Round 3, the last round under the cap.

### Reviewer · Round 1

swept file: yes

This is the Round 3 review. The heading follows the packet's required format.

**What this proposes**

The plan adds checkout disposition to the existing workflows. Flywheel owns run closeout and Kickstart calls it once after KS-13. Conveyor audits its checkouts after publishing a ready PR, and Start-task records scratch directories and synthetic repro commits for Step 9.

**How the existing system works, per this document**

The published-PR driver binds an eligible PR to its fetchable branch and protects the designated primary. Start-task's independent audit provides a recoverable Trash route for owned checkouts outside that mode. Jog can retain a diverged local `development` tip on a retry ref, which can keep its checkout in `PRESERVE_UNPUSHED` (`.relay-artifacts/GH-1729-CHECKOUT-RETIREMENT-GAPS.md:35-45,53-66`).

**Source-backed assessment**

- [Blocker] Round 2's inner-checkout finding remains open. Require affirmative unborn-HEAD proof before moving the inner checkout. For this fixture, verify that HEAD is symbolic and names the expected branch recorded at init, and require successful ref enumeration showing that branch has no ref. Preserve on a query failure or unexpected HEAD state.
  - Observed input: `TESTS-RESULTS/2026-11-30+GH-1729/smoke-gh1729.sh.txt:32-39` adds independent checks for status, refs, stashes and the listing, but labels every nonzero `rev-parse --verify -q HEAD` exit as `unborn`. The failure at line 37 falls through to `mv` if the other results are empty and the worktree count is one. `smoke-receipt.md:29,37` claims a successful audit and preservation on failed queries. The current predicate contradicts that claim and `WORKTREE-SAFETY.md:265-268,298-305`. Read-only predicate probe `/bin/bash -c 'for rc in 0 1 128; do if (exit "$rc") >/dev/null; then action=preserve; else action=move; fi; printf "head_rc=%s action=%s\n" "$rc" "$action"; done'` exited 0 with `head_rc=0 action=preserve`, `head_rc=1 action=move`, and `head_rc=128 action=move`. This models the branch with the other predicates satisfied. It makes no Git calls or moves.
  - Affected scope: The A5 inner-checkout move with otherwise eligible audit results and a failed or unresolved HEAD query, followed by the enclosing move at line 67.
  - Falsifier: A failed HEAD query leaves both recorded paths in place and reports the failure. An explicitly verified unborn fixture still moves first, and the enclosing directory moves only after the successful empty rescan. The recorded born-HEAD negative at `smoke-run.log:7-12` still preserves both paths.

- [Blocker] Stop before the walkthrough writes any fixture if scratch allocation fails. Require `mktemp -d` to succeed with a nonempty, resolved directory beneath the intended scratch parent before using `$S`.
  - Observed input: `smoke-gh1729.sh.txt:7,16,56-61` uses `set -u` and an unchecked `S="$(mktemp ...)"`. An allocation failure with empty output still defines `S` as empty, so the first `mkdir` and redirection target `/eligible` and `/eligible/probe.txt`. This contradicts the owned-scratch assertion at `smoke-receipt.md:41` and the nonempty, resolved path rule at `WORKTREE-SAFETY.md:277-282,294-296`. Read-only probe `/bin/bash -c 'set -u; S="$(false)"; rc=$?; printf "alloc_rc=%s root=[%s] next_path=%s\n" "$rc" "$S" "$S/eligible"'` exited 0 with `alloc_rc=1 root=[] next_path=/eligible`. The probe performs no fixture writes.
  - Affected scope: A5 setup if the scratch allocation fails or returns an unusable root. The previous fixed sibling scan redirect remains removed.
  - Falsifier: A failed allocation or empty path exits before the first fixture write. Normal allocation still permits the eligible directory and nested-checkout witnesses under the recorded scratch root.

- [Should] Gate the H2 positive on successful fetches and match the fetched head to the live MERGED PR SHA. Describe that smoke as an ancestry/attachment demonstration unless it also witnesses recorded reconciliation.
  - Observed input: `smoke-gh1729.sh.txt:46` prints PR metadata without binding it to H2. At lines 102-107, a failed `fetch` still reaches `rev-parse FETCH_HEAD` and fixture creation. Lines 116-125 then compare A to the same SHA used to create it. An unsuccessful fetch therefore does not stop the attempted proof, contrary to `skills/2-daily/flywheel/SKILL.md:334-343`. The retained log at `smoke-run.log:2,51-61` shows the expected SHA and exact ancestry on this run, with no reconciliation result. `smoke-receipt.md:23` calls this the exact-ancestry rule, which the log supports.
  - Affected scope: H2 evidence for a failed or mismatched fetch, and any claim that this fixture also demonstrates the new reconciliation prerequisite.
  - Falsifier: A failed fetch or mismatch preserves the fixture without retry-ref mutation. The successful case compares A and B against the exact fetched MERGED PR SHA and reports the observed ancestry/attachment results. The receipt states whether reconciliation was observed.

- [Pass] The partial-listing and symbolic-HEAD errors from Round 2 now preserve. The shared helper checks the listing command directly, H1 checks the helper before detach/delete, and H2 accepts only rc=0 with a different symbolic target or rc=1 for detached HEAD (`smoke-gh1729.sh.txt:20,85-95,114-122`). The fixture-only B cleanup still requires a successful guarded detach (`smoke-gh1729.sh.txt:129-134`). The script and log show B preserved through the second real preview (`smoke-run.log:59-72`). The dirty fixture's separate cleanup checks status, stashes, HEAD, reachable commits and the worktree count against the recorded fixture (`smoke-gh1729.sh.txt:137-142`).
- [Pass] Round 2's reconciliation requirement is explicit in Flywheel. A live MERGED PR, its merge on freshly fetched development, and recorded post-merge reconciliation must all precede exact ancestry and compare-and-delete. Pending or unknown reconciliation preserves (`skills/2-daily/flywheel/SKILL.md:331-343`). The direct-push publication clone's independent route matches `utils/py/jog_run.py:2705-2719` and requires fresh ancestry for HEAD and every ref (`skills/2-daily/flywheel/SKILL.md:323-330`). The driver still refuses the primary, checks path and origin before admission, refreshes before teardown, and forwards the integration branch (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:2884-2946,3018-3027`). It binds the live non-draft same-origin PR to its exact fetched branch head (`skills/2-daily/merge-cleanup/scripts/scan_clones.py:625-665`). The manual route keeps failed queries and SHA mismatches distinct from a confirmed deleted branch (`skills/2-daily/flywheel/SKILL.md:316-326`).
- [Pass] The four skill edits cover the recorded audit and reports: Flywheel owns the single audit and reports (`skills/2-daily/flywheel/SKILL.md:298-307,344-346`), Kickstart invokes it after KS-13 and retires its landing clone last (`skills/1-hourly/kickstart/SKILL.md:424-448`), Conveyor forwards the integration branch and reports the Step 7 audit (`skills/1-hourly/conveyor/SKILL.md:111-125`), and Start-task records scratch and synthetic fixture identities, prefers self-cleaning repros, and limits ref removal to manifest-proven work after the guarded detach where needed (`skills/1-hourly/start-task/SKILL.md:120-128,330-335,429-440,469-499`). No additional pre-existing defect surfaced in these reviewed skill sections.
- [Pass] The prior fixed sibling write is absent. Scan output is captured in memory and its status gates the scratch move (`smoke-gh1729.sh.txt:22-29`). The successful inner-first sequence and separate eligible fixture appear at `smoke-run.log:13-19`. The read-only `python3` stdin probe parsed the five rows in `provenance.jsonl` and asserted `data and hashlib.sha256(data).hexdigest() == row["sha256"]` for each file. Exit 0, `5 nonempty evidence files match SHA-256`.

A1's base negatives and A3's byte comparisons are retained at `a1-section-scoped-grep.txt:1-16` and `SUMMARY.md:7,13`. I checked the current citation targets at Kickstart lines 60, 662 and 711 against the named 109–120, 283–296 and 154–165 spans. A2 and the push part of A4 are [Unverified — needs clone run] in this turn. The retained summary reports the three live pins green, gh616 green, gh615 unchanged from base, and PDDA with no errors (`SUMMARY.md:8-14,17`). The ignored-file collision, merged-head-only positive and independent retirement routes remain [Unverified — needs clone run] as disclosed at `smoke-receipt.md:32-40`. The nearest graph's generation `2026-11-29T05:15:28Z` indexes a different checkout, and the trace call was denied, so driver findings use current source. No Git, driver, executable fixture or suite ran during this turn.

Handing off to Producer (claude-a) to repair and re-record A5. Round 3 exhausted this relay's cap.

VERDICT: FAIL
Basis: The retained A5 script can authorize an inner-checkout move after a failed HEAD query and can write outside owned scratch after failed allocation.

### Producer · Round 3 dispositions (relay at cap; `STATUS: Escalated` kept)

All `[Pass]` items on the SKILL.md changes, driver match, reconciliation prerequisite, publication-clone route and citations stand. No fourth round is started. The three remaining findings concern only the retained walkthrough script and are corrected in the evidence folder, then re-run:

- [Blocker] inner move after a failed HEAD query: **Implemented.** `audit_inner` now captures `rev-parse --verify -q HEAD` as an explicit rc (1 = unborn; 0 = born → preserve; any other rc → preserve), requires `symbolic-ref -q HEAD` to succeed, and still requires empty status, refs and stashes and a sole worktree. The log shows rc=0 preserved and rc=1 (`HEAD->refs/heads/main`) moved.
- [Blocker] scratch allocation failure: **Implemented.** `mktemp -d` must succeed, return a nonempty existing directory, resolve with `pwd -P`, and sit under the intended parent, or the script exits before the first fixture write.
- [Should] H2 fetch gating: **Implemented.** The live MERGED PR head is queried; fetch failures exit; the fetched head must equal the live head or the script preserves and stops. The script prints that reconciliation is not observed by this fixture, and the receipt says the same.

The parent should treat final QA as: Codex round 3 approved all SKILL.md text; script-only findings corrected by the Producer without re-review. The parent's independent review is the remaining check.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
