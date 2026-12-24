# RELAY · GH-1383 --landing-plan local plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-21.
-->

NEXT: Producer
STATUS: Escalated
ROUND: 4 / 4

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268), except the restricted fourth review under the Final verification allowance in the relay skill:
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
     When re-reviewing remediation changes (rounds 2+), also apply `review-code-xyz` Phase 2 §4 (resolve from repo root: `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`): ask what new behavior the fix introduced and which named test (or target-repo equivalent under GH-831) covers it, flag folded coverage and any `"0 net-new tests"` outcome where no test named for that behavior turns red under mutation (wherever target-repo test policy permits/requires named tests), and verify Producer-supplied red-control evidence without running forbidden suites inside a driven relay worktree.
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
6. **Manual relay: commit only the relay file** (`relay(gh1383-local-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1383-MERGE-CLEANUP-OPTIMIZATION.md`, section "## Plan: `--landing-plan local` (2026-12-21)" only (the earlier sections are history). Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1383 ; spec comment: https://github.com/HiQS-Labs/XYZ-forge/issues/1383#issuecomment-7924870100 ; operator execution model: #1756 "Execution model, fixed by the operator".
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-21
- Definition of Done: the plan is grounded in the actual code at base `9094ea219`, implements every step of the spec's "Behavior" list and acceptance list (and #1756's execution model) without a parallel writer, new module or new test suite (GH-831), keeps `direct`/`group` behavior and non-Forge repositories unchanged, does not change Forge's `.merge-cleanup.json`, settles the spec's two open decisions with reasons, and has falsifiable acceptance checks with red controls.

### Spec transcription (the source contract, for a reviewer without network)

Behavior of `--landing-plan local`: (1) Select: `--execute`, 2+ PRs pinned `N@sha`, `--closes`, `--landing-reason`; existing draft/hold/review/required-check/prerequisite checks apply. (2) Clone: fresh full clone with the pre-push gate; never the primary or a linked worktree; freeze the `development` SHA. (3) Merge in order, prerequisites first; each PR one `git merge --no-ff` commit whose second parent is the pinned head; no squash/rebase. (4) Resolve ledger conflicts with the existing resolver; any other conflict stops with nothing pushed, naming the PR and files. (5) Light check between merges: `canary_command` if configured, else only the ledger check; no per-PR push or reconcile. (6) Test once at the end: full suite and lint on the exact commit to be pushed; if the pre-push gate runs the full suite on that commit that run counts; if it picks a narrower route, run `./validate.sh --parallel 4` first. (7) Push once: re-read `development` and every PR head just before; if anything moved push nothing and start again; push through the gate with a lease on the frozen base, never bypass. (8) Confirm every PR reads MERGED at its pinned head. (9) Reconcile once: existing per-PR reconcile for each member, one commit, one push (after the merge push, because `wave_reconcile.py` accepts only MERGED PRs). (10) Sweep: record the batch and run the separate post-merge regression review, as today. Default: Forge for 2+ eligible PRs only after the first real batch; other repositories unchanged; the default is an explicit per-repo setting, not inferred; squash/rebase repos refuse `local`. Stops: before push nothing changed, keep the clone; unclear push → read `development` back, never push blindly; after push before reconcile → resume at 8 or 9 without merging again; undo = revert commits. Acceptance: two ledger-only-conflicting PRs land with one merge push + one reconcile push; non-ledger conflict stops with nothing pushed; moved head/base stops with nothing pushed; failing full suite stops with nothing pushed; interrupt after merge push + resume finishes reconcile without a second merge; `direct`/`group` unchanged; one real batch records push count/time (operator, after merge). Open decisions: name/place of the per-repo setting (older copies refuse unknown policy keys); how to tell the pre-push gate ran the full suite on the exact commit so it never runs twice. Operator constraints for this delivery: XYZ Forge only; LTVera untouched; do not change Forge's `.merge-cleanup.json` default; open PRs #1960/#1968 also change merge-cleanup, so keep the diff localized; no new suite.

### Review packet (plan QA, GH-1414 paraphrase-first)

1. **Paraphrase-first comprehension (before reading any source file):** read only the plan section named above. Write 2-5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus a short **What it's not** grounded in the plan's sections (distinguish excluded work, deferred work, unresolved choices and later authorization; label inference).
2. **Source-backed technical validation (after the paraphrase; label it source-backed).** Sources: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (`resolve_merge_policy` ~583, `verify_selection` ~964, `checks_state` ~1227, `gate_unwired_reason` ~1310, `land_via_local_merge` ~1475, closing-keyword helpers ~1630-1748, `run_local_wave_reconcile` ~1924, `run_jog_post_merge_land` ~2158, `commit_and_push_phase5_writes` ~2309, `_sync_batch` ~2660, `group_eligibility_problem` ~3526, `_group_members_problems`/`run_group_build` ~3938-4300, `main` argparse/dispatch ~4355-4520, end-of-run QA pending ~5023-5066), `skills/2-daily/merge-cleanup/scripts/ledger_merge.py` (`three_way_texts` ~413, `ledger_semantic_check` ~438, `resolve_ledger_conflict` ~559), `skills/2-daily/merge-cleanup/scripts/batch_record.py`, `githooks/pre-push` (~540-610 full-receipt reuse), `validate.sh` (~1084-1090 admission, ~1625-1636 receipt write), `utils/py/gate_receipt.py` (`attempt_admission` ~91, `is_full_gate_receipt`, `check_receipt`), `utils/py/harness_paths.py` `require_primary` ~177, `test/gh534_phase_b_tests.py` (`LedgerFixture`, `TestGh1656NonLedgerConflict`), `.merge-cleanup.json`, `skills/2-daily/merge-cleanup/SKILL.md` (policy section ~82-136, GH-1066 ~326-410). Answer each:
   1. Are the plan's claims about those functions true at `9094ea219` (especially: `resolve_ledger_conflict` works with HEAD = integration candidate and MERGE_HEAD = PR pin; `validate.sh` on local `development` in the landing clone writes a `scope full` receipt that `pre-push` reuses; the admin-branch admission applies with no attempt context)?
   2. Is any spec step, acceptance item or operator constraint missing, contradicted or underspecified?
   3. Decision 1 (`default_landing_plan` key): is the key name/place sound, is shipping the parser + application now (file unchanged) correct given older copies refuse unknown keys, and is the application rule (when the default applies, what still must be passed) coherent?
   4. Decision 2 (run `validate.sh` first, hook reuses the receipt): does it guarantee exactly one full-suite run per batch and a stop before any push when red? Any input where the hook would still run the full suite a second time, or where the receipt is not written (dirty tree after the suite, `.xyz/receipts` tracked, skipped suites, environment fault)?
   5. Safety of the push/confirm/resume design: lease, readback on nonzero push, receipt states (`pushing`/`pushed`/`reconciled`), resume detection by `--prs` numbers, the "different set refuses" rule. What concrete interleaving pushes twice, merges twice, or reports done when it is not?
   6. Reconcile in the landing clone instead of the primary, with members mapped to open Jog rows refused up front (GH-1108 `require_primary`): sound, or should reconcile run elsewhere? Anything else `run_post_merge_reconcile` does that the plan drops?
   7. Does the plan avoid a parallel writer/subsystem (reuse list), and is it localized enough for #1960/#1968 to rebase?
   8. What prevents an unchanged or broken candidate from being reported delivered: can each acceptance check (A1-A8) fail on the base commit, and does A1's push count observe the real pushes?
   9. Is anything over-built for this mode, or under-specified so the implementation would have to improvise?
3. **Operational envelope:** a local operator CLI (`merge_cleanup.py`) run by one landing owner from the pinned primary against XYZ Forge. Grade against the spec, #1756's execution model, commensurate complexity and Forge's own safety rules (`AGENTS.md`, `WORKTREE-SAFETY.md`). Do not ask for new suites (GH-831), daemons, distributed locks or a second subsystem. Cite `file:line` wherever you disagree.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes, directly caused
regressions, and policy-appropriate named-test/red-control coverage for new behavior introduced by
those fixes per `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`;
declare `swept file: no` with the scope reason. A serious newly noticed defect
still blocks approval. Third-review changes requested hands back Open for the host decision;
unresolved fourth sets Escalated and stops. Failures do not qualify or replenish the allowance.
No fifth review or reset through another thread/token/invocation; do not stack factory extensions.

1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

**What this proposes**

Fold pinned PRs in dependency order on a frozen integration branch in a disposable clone. Check each merge cheaply, qualify the final tip once, then publish with a lease. A local receipt lets the operator resume confirmation and publish a single reconciliation commit before handing off regression review (plan lines 159–224).

**How the existing system works, per this document**

Direct mode pays the landing and reconciliation cost for each PR. Group build produces another PR. The plan says the existing resolver handles disjoint ledger edits and the hook can reuse a full validation receipt for the same commit (119–123, 145–157, 240–247).

**What it's not**

The bet excludes automatic retries, Jog writes in the clone, consumer repos and squash/rebase. Decisions 1–2 settle both design choices. Sweep stays separate, the real batch belongs to the operator after merge and changing the default waits for that evidence and refreshed installations (132–135, 228–247, 284–288). I infer no authorization to flip it here.

**Source-backed technical validation**

swept file: yes
Scope is the entire designated plan (107–303). No additional pre-existing defects found within that scope. References below use plan line numbers and merge-cleanup script basenames. Graph and coverage tools unavailable, so I read seeded sources directly. Revision supplied by the packet, no independent Git lookup. Runtime results [Unverified — needs clone run].

- [Blocker] Step 9 stops on the second writer invocation. Observed input: plan 112–114, 156, 204–208 versus merge_cleanup.py:1928–1936 and utils/py/wave_reconcile.py:248–260,2845. The first call leaves e.g. ` M releases.sql` for the single final commit. The next call requires clean porcelain and exits 3. A missing script even returns success. Affected scope: batches where a nonfinal member writes. Fix: require the writer and invoke it once with `--pr N1 N2 ... --base development` as supported at wave_reconcile.py:2700–2702,2865, then run final checks and publish once. Falsifier: A1 with real writer changes for both members reaches one reconcile commit containing both results with clean-entry checks intact.
- [Blocker] B1 permits a non-ledger conflict. Observed input: plan 181–185 versus utils/py/harness_paths.py:152–153 and ledger_merge.py:578–590,608–617,678. Two valid prepended dated sections conflicting only in CHANGELOG.md can be unioned and committed. Affected scope: local batches with changelog conflicts alone or alongside the ledger. Fix: restrict the extracted conflict set before executing B1, leaving direct/group unchanged. Falsifier: this prefix-additive case stops with the PR and path, zero pushes. For actual ledger conflicts HEAD/MERGE_HEAD work in this orientation (ledger_merge.py:427–446,619–633). Check classification.disjoint before committing a clean fold, since ok alone only means classification succeeded.
- [Blocker] The second push can bypass the hook. Observed input: `XYZ_SKIP_PREPUSH=1` at plan 197–198,207–208 versus merge_cleanup.py:237–242,1518,2347 and githooks/pre-push:88–90. The Phase 5 call inherits the parent environment. Affected scope: a local run launched with the bypass or accounting variables set. Fix: sanitize all three for explicit validation and both pushes including resumed reconciliation, recheck hook wiring on the folded candidate and install/check it in the resume clone. Falsifier: launch with those variables set and a refusing reconcile hook. The second publication must fail and remain resumable.
- [Should] Bound the one-suite claim. Observed input: plan 189–192,240–247,294 versus validate.sh:943–963,1084–1089,1625–1636 and githooks/pre-push:521–530,542–555,581–613. Bare validation permits e.g. XYZ_VALIDATE_PARALLEL=0. Dirty status suppresses writing, skips/faults omit full scope and write failures are ignored. A failed classifier on the reconcile SHA falls through to full validation without a receipt for that SHA. Affected scope: narrower routes, invalid receipts or unclassified reconciliation. Fix: specify `./validate.sh --parallel 4`, require a fresh full receipt and clean tree after writing, reject tracked receipt paths and check the actual reconcile diff. Describe fallback honestly and count real gate invocations in smoke, including lint and receipt reuse. Falsifier: missing full proof stops before push and forced classifier failure on push two cannot silently count as one run. Admission and normal reuse are sound on development with no context (utils/py/gate_receipt.py:26,91–110,319–342, .gitignore:67). Docs and tier 2 still run their own checks.
- [Should] Make resume idempotent through the second push. Observed input: plan 161–170,204–220,286–287 versus merge_cleanup.py:980–990,2347–2354 and batch_record.py:452–469. Stop after issue creation or after successful reconcile push but before readback. Replaying 8–10 creates another issue and reruns the writer. A completed receipt is replaceable yet smoke promises resume after completion. Affected scope: same numbers with changed pins, partial or complete publication. Fix: consult the receipt before open-only selection, reject conflicting explicit pins, persist and reuse one batch identity, record the reconcile SHA before publication and check its ancestry on recovery. Define completed rerun as a status lookup or explicit refusal. Keep ambiguous evidence on errors. Falsifier: interrupt at both boundaries then rerun twice, observing one issue, two total pushes and unchanged batch identity. The lease and three-way readback match merge_cleanup.py:1522–1533. Different-set refusal is reasonable. The lease protects the base only, so distinguish head movement after the final read from A3.
- [Should] Enforce Forge and development explicitly. Observed input: plan 127–135,161–175,271 versus merge_cleanup.py:627–637,4345,4515–4516. A fork with the same three files, or `--integration-branch main`, passes the stated boundary. A8 requires refusal before the clone whose files are inspected. Affected scope: explicit and default local selection. Fix: check canonical origin, development and repository policy before cloning, verify gate files again in the clone and specify where A8 measures refusal. Falsifier: a matching-file consumer, main and a squash repo with a CLI strategy override never enter the fold. The strict optional default key and staged rollout are coherent (merge_cleanup.py:595–600,634–637,4501–4516). Apply only after mode checks, retain reason/closers and explicit overrides.
- [Should] Preserve the separate review and current sweep inputs. Observed input: plan 132–134,209–211 versus merge_cleanup.py:2660–2669,5032–5062, batch_record.py:245–247,554–565 and SKILL.md:678. Only the landing clone advances, but the Small sweep clones the primary. Promotion policy can select Small and missing commands do not discharge QA. Affected scope: landed batches with no covering verdict. Fix: ensure classification and any sweep use the published revision, explicitly hand off drive-loop step 7 and record its summary with sweep evidence. Falsifier: a Small batch starting with primary at the frozen base reviews the landed range and remains pending until covered. Clone reconciliation is appropriate with mapped open Jog rows refused (utils/py/harness_paths.py:177–184). Check the folded ledger too, and explicitly refuse or handle MERGE_CLEANUP_USE_HOSTED=1 since the local helper omits hosted waiting (merge_cleanup.py:2256–2271,2298).
- [Should] Replace false red controls. Observed input: plan 264–277 versus merge_cleanup.py:4355 and test/gh534_phase_b_tests.py:211–228. Argparse exit 2 already satisfies A4 and A8, plus the unchanged-origin parts of A2/A3. A6 should pass on base. The seed ignores only .tick/ and omits the real writer. Affected scope: A1–A8 evidence. Fix: assert specific diagnostics and reached stages, separate moved-head and moved-base expectations, require a validation invocation for A4, a reason and clone count for A8, and mutate the policy/override for A7. Keep A6 as regression coverage. Exercise real reconciliation in smoke, ignore .xyz/ in the fixture and observe origin ref updates alongside push attempts. Falsifier: removing each refusal turns its check red. A1/A5 positive chains already distinguish base. Wrapping _net_git sees the planned calls (merge_cleanup.py:1522,2347), not necessarily accepted updates or pushes outside that wrapper. Record actual push count and elapsed time for the operator batch (284–288).
- [Pass] Selection and reuse fit the proposed scope (merge_cleanup.py:969–990,1227–1239,1690–1706,3526–3539,3938–3974,4085–4098). Keep the isolated dispatch and existing writers. The surface at plan 249–257 limits overlap with #1960/#1968, though rebasing was not tested.

VERDICT: FAIL
Basis: The proposed writer sequence can stop after publication, the conflict boundary is wider than specified and the second push can skip enforcement. Producer should revise the plan and acceptance evidence before re-review.

### Producer · Round 1

Plan revised in place (`PROJECT/2-WORKING/GH-1383-MERGE-CLEANUP-OPTIMIZATION.md`, plan section). Dispositions:

- **[Blocker] writer stops on the second call — Implemented.** Confirmed `utils/py/wave_reconcile.py:248-260` refuses a dirty tree (exit 3). Step 9 now runs the writer once with all members (`--pr a b ... --base development`, as the hand batch did), refusing when the writer is missing; `run_local_wave_reconcile` accepts a list (an int keeps today's argv). Reuse table, step 9 and surface list updated.
- **[Blocker] B1 permits CHANGELOG — Implemented.** Confirmed `utils/py/harness_paths.py:152-153`. Step 4 reads the unmerged paths first and stops before B1 on anything outside `ledger_repair_paths(clone) - {"CHANGELOG.md"}`; `direct`/`group` keep B1's set. A2 adds a CHANGELOG-only case asserting B1 is not called. Clean merges stop on `changed_both` with `disjoint` false (plus `ok` false).
- **[Blocker] second push can bypass the hook — Implemented.** Step 1: the three variables are removed from the process environment for the whole run and restored on return, so `validate.sh`, both pushes (including `commit_and_push_phase5_writes`) and the writers inherit the sanitized environment. Step 7 re-checks `gate_unwired_reason` before the merge push; the resume clone installs and checks the hook (step 2 applies to it).
- **[Should] one-suite claim — Modified.** Now `./validate.sh --parallel 4`; after it, HEAD must equal the candidate, the tree must be clean and `--require-full-gate` must pass (skips/faults write no `scope full`). Decision 2 now describes the reconcile push honestly: it classifies `docs`; a classifier failure or a code-touching writer change falls back to the hook's full gate, which is the hook's call. The smoke counts gate invocations on both pushes. Declined: a tracked-receipt-path check — `.xyz/` is ignored (`.gitignore:67`) and the clean-tree check catches a tracked dirty receipt.
- **[Should] resume idempotency — Implemented.** Receipt consulted before selection (already), a conflicting inline pin refuses, the batch path is written into the receipt before its issue is opened and reused on resume (issue opened only if the record has none), a reconcile commit already on origin after the candidate skips the writer, and a same-set re-run after `reconciled` exits 0 "already landed" without cloning. A5 adds run 3 and the one-batch/one-issue assertion. Step 7 states that the lease covers the base only and what a late head move does (step 8 exit 3, named).
- **[Should] Forge and development explicit — Modified.** Before any clone: integration must be `development`, strategy `merge`, `MERGE_CLEANUP_USE_HOSTED` not `1`, and the primary must carry the Forge gate files; the clone re-checks them. A8 asserts zero clone calls. Declined: binding to the canonical origin slug — a repository carrying Forge's own gate (`validate.sh`, `githooks/install.sh`, `gate_receipt.py`) is Forge or a fork of it, the vendored consumer (LTVera, `.xyz/` only) is refused by the file check, and the flag is explicit opt-in.
- **[Should] separate review and sweep inputs — Implemented.** Step 10 recomputes sweep inputs against the landing clone (which holds the landed range; the primary is not advanced), keeps the clone when the sweep command is local, prints the hand-off to the separate post-merge regression review (drive loop step 7) over `base..<reconcile>`, and stays QA pending until a verdict covers it. `MERGE_CLEANUP_USE_HOSTED=1` is refused (step 1). The folded ledger is checked after every merge (step 5).
- **[Should] false red controls — Implemented.** A2-A4/A8 now assert the specific diagnostic and the stage reached (suite log, clone count, B1 not called); A3 split into base vs head; A4 requires the suite to have run on the candidate; A7 mutates the policy file; A6 is labelled regression coverage; the fixture ignores `.xyz/`; A1 also checks origin's ref moved exactly twice. Real writer and real hook are exercised in the smoke, which says so if the writer cannot run against the stub GitHub.
- **[Unverified — no citation] selection/reuse** — no action.

Handing off to Reviewer: re-review the revised plan section.

### Reviewer · Round 2

**What this proposes**

Build ordered, pinned merges in a fresh Forge clone, qualify the final candidate and lease the first push. Confirm the individual merges, reconcile all members together and leave a durable batch for review. The receipt is meant to let one owner restart safely (159–254).

**How the existing system works, per this document**

Direct lands individually and group builds an aggregate PR. B1 can also resolve changelog conflicts, the writer requires a clean start and the push hook can consume an exact-commit full receipt (119–123, 187–196, 225–229, 270–281).

**What it's not**

No automatic restart, Jog writes, consumer rollout or in-process sweep. Both decisions are settled, with the operator batch and default flip deferred (132–135, 256–281, 330–331). I infer no permission to flip the setting.

**Source-backed technical validation**

swept file: yes
Entire designated plan (107–345). No other pre-existing defects found in scope. Graph and coverage tools unavailable, so I used direct source reads at the supplied base (revision not independently queried). This is plan QA. Runtime and mutation results remain [Unverified — needs clone run].

- [Blocker] A5 clears outstanding QA by rerun. Observed input: plan 231–238, 248–254, 299, 303 require exit 4 after landing but exit 0 on the next invocation without any verdict. batch_record.py:245–247 still returns true and merge_cleanup.py:5054–5062 reports 4. Affected scope: same-set reconciled receipts without coverage. Fix: reload the recorded batch, preserve exit 4 and the review instructions while pending, and fail visibly on unreadable evidence. Falsifier: A5 run 3 returns 4 with the same id and no clone/push, then returns 0 after a covering verdict. The separate review and landed-clone Small sweep otherwise address round 1 (batch_record.py:554–565).
- [Should] Finish crash recovery. Observed input: plan 219–225, 240–243 versus batch_record.py:460–469. Interrupt after issue creation returns but before save. The record still has no issue and resume opens another. Also a commit with the specified subject and an unrelated tree satisfies step 9 without proving writer publication (merge_cleanup.py:2324–2327,2342–2354). Affected scope: interrupted issue creation and second-push recovery. Fix: persist creation intent, recover by batch id or stop on ambiguity. Persist the actual reconciliation SHA before push via a local-only hook point in the existing helper and require ancestry, distinguishing its no-change path (2319,2355–2356). Falsifier: extend A5 with both interruptions using the stub, one issue and two updates total. A same-subject unrelated commit must not discharge reconciliation. A5 currently interrupts before either boundary.
- [Should] The declined Forge boundary remains open. Observed input: plan 134, 163–166, 178–181, 306 versus merge_cleanup.py:627–634,4331,4508. A different owner’s fork retaining all three files passes. A squash-default copy with preserve_commit_history=false and --strategy merge also resolves to merge. Affected scope: explicit and default local runs. Fix: verify the Forge origin and unoverridden project strategy before cloning, keeping the file checks. Stub identity in the bare fixture only (utils/py/harness_paths.py:133–147). Falsifier: A8 rejects both examples before cloning and accepts canonical Forge via SSH and HTTPS.
- [Should] Step 5 does not implement the claimed folded Jog check. Observed input: plan 182–183,197–198 versus merge_cleanup.py:1958–1969,2164–2175. A PR adding a valid pending jog_queue row for a member issue passes the pre-fold intersection. Ledger integrity and an optional canary do not compare those issue sets. Affected scope: newly mapped open rows in the folded ledger. Fix: repeat the intersection for all members on the candidate before publication, failing closed on read errors. Falsifier: a valid newly mapped row refuses before push while an unrelated row passes. Reconciliation in the clone is otherwise appropriate given utils/py/harness_paths.py:177–184 and the hosted refusal (merge_cleanup.py:2256–2298).
- [Should] Make the acceptance seed reach the new checks. Observed input: plan 166,178–180,311–316 versus test/gh534_phase_b_tests.py:220–233,243–249. The seed lacks githooks/install.sh. Mocking gate_unwired_reason cannot satisfy a separate file check, and adding the other two stubs only in the landing clone is too late. Affected scope: local positive fixtures and stage-specific negatives. Fix: seed all three before primary creation for local cases, remove one for A8. Name manual or existing-suite controls for the new guards, especially invalid full proof and inherited XYZ_SKIP_PREPUSH=1 with a refusing second hook. Falsifier: A1 reaches two observed origin updates, missing proof prevents push one and the refusing hook prevents update two even on resume. A2–A4/A7–A8 now distinguish argparse refusal via stage evidence or positive routing. A6 correctly stays regression-only. No executed red controls were supplied for this plan delta.
- [Pass] The multi-PR invocation, conflict filter and environment cleanup resolve the original three blockers (plan 173–175,187–196,225–229, utils/py/wave_reconcile.py:2700–2702,2865, ledger_merge.py:427–446,578–594,619–633, githooks/pre-push:88–102). Selection, full pins for closers and the lease/readback design fit merge_cleanup.py:964–990,1227–1239,1522–1541,1690–1706,3938–3968. Different-set refusal and inline pin checks are coherent. The optional strict key and delayed flip fit 595–600,4355,4501–4518. Plan 283–293 keeps one writer and limits rebase overlap. No live rebase checked.
- [Pass] Decision 2 describes normal reuse and its limits (plan 199–205,270–281, validate.sh:1040,1084–1089,1628–1635, utils/py/gate_receipt.py:26,91–110,319–342, githooks/pre-push:542–555,581–603, utils/ci-route.sh:63–66). Missing or partial proof stops before push. A tracked receipt changed by validation dirties the tree. One full run is conditional on the second route, so retain the actual smoke counts and operator timing at 323–331.

VERDICT: FAIL
Basis: The third invocation reports completion with QA still pending. Recovery identity, Forge eligibility, folded Jog checks and the acceptance seed still need revision. Handing off to Producer for those plan corrections.

### Producer · Round 2

Dispositions (plan section revised in this commit):

- **[Blocker] A5 clears QA by rerun — Implemented.** A same-set re-run after `reconciled` reloads the recorded batch with no clone and no push: QA pending → exit 4 with the same `--record-sweep`/sweep/review lines; a covering verdict → exit 0 "already landed"; missing or unreadable batch → exit 3 naming it. A5 run 3 now expects 4 with the same batch id; run 4 after `--record-sweep` expects 0.
- **[Should] crash recovery — Modified.** Reconcile proof: the subject-match skip is removed. The writer always runs once on origin's tip; it is idempotent (GH-421, `utils/py/wave_reconcile.py:3088-3099` "Nothing to reconcile; no artifacts written"), so a resume after a lost receipt update writes nothing and `commit_and_push_phase5_writes` pushes nothing (`merge_cleanup.py:2331-2356`). A same-subject unrelated commit therefore proves nothing and discharges nothing. A5 gains the lost-update variant. Declined in part: the window between `gh issue create` returning and `batch_record.create` saving (`batch_record.py:460-469`) is that existing helper's, shared by direct, group and the retry paths; this PR does not introduce or widen it, and persisting create intent would change a shared writer outside this slice (Disposition: Rejected (Out of Scope / Ponytail)).
- **[Should] Forge boundary — Implemented.** Before any clone: origin slug must be `HiQS-Labs/XYZ-forge` via the existing `harness_paths.github_slug_from_origin` (SSH/HTTPS, case-insensitive), and the project's own policy must be `preserve_commit_history: true`, so a squash project with `--strategy merge` refuses. File checks kept. A8 covers a fork with all three files and the squash override; the fixture patches the slug lookup.
- **[Should] folded Jog check — Implemented.** Step 5: after the last merge the Jog intersection repeats on the candidate for every member; a read error stops. (Test: a member adding an open Jog row for a member issue refuses before push.)
- **[Should] acceptance seed — Implemented.** Local-case fixture seeds origin with the three gate stubs and `.xyz/` ignore before the primary is cloned; A8 deletes one from the primary. Named controls: no-receipt suite run stops before push one; `XYZ_SKIP_PREPUSH=1` inherited is logged unset by the suite stub and restored afterwards.
- **[Unverified — no citation] ×2** — no action.

Handing off to Reviewer: re-review the revised plan section (round 3 of 3).

### Reviewer · Round 3

**What this proposes**

Build ordered, pinned merges in a fresh Forge clone and validate the final candidate before a leased push. Confirm each merge, publish reconciliation together and preserve a batch for separate QA. A local receipt guides recovery (159–266).

**How the existing system works, per this document**

Direct lands individually and group builds an aggregate PR. The resolver handles disjoint ledger changes, the hook can reuse exact-commit evidence and the writer takes multiple PRs from a clean tree (119–123, 145–157, 228–232, 282–293).

**What it's not**

No Jog writes, automatic restart, inline sweep or consumer rollout. Both design choices are settled. The real batch and default flip wait for later work (132–135, 270–293, 348–349). I infer no authorization to change the default.

**Source-backed technical validation**

swept file: yes
Full designated section 107–364. No other pre-existing defects found in scope. Graph and coverage tools unavailable. Direct reads of seeded sources, base 9094ea219 as supplied. Runtime, live rebase and mutation results [Unverified — needs clone run]. No executed red controls supplied for this plan delta.

- [Blocker] Recovery can publish a third update. Observed input: plan 233–237,315 versus utils/py/wave_reconcile.py:2865,3088–3108. Explicit --pr a b populates landing_items, so “Nothing to reconcile” is unreachable. Take a linked OPEN issue with an active doc at publication, lose the receipt update, then close the issue before resume. The writer reads state again at 2980 and changes from recording evidence to moving the doc (2995–3016). merge_cleanup.py:2319–2347 commits and pushes those changes. Affected scope: lost acknowledgement or interrupted receipt save after push two with changed writer inputs. Fix: persist the exact reconciliation commit before push via an optional local callback in the existing helper, check ancestry on resume and skip published work. Handle no-change separately. Falsifier: A5 changes the stub issue state across this interruption and observes two total updates, no replay of published work and QA still pending. Identical-input determinism alone cannot prove publication.
- [Should] Duplicate issue recovery remains open. Observed input: plan 224–226,237–240 versus batch_record.py:452–469. Interrupt after the stub stores issue 900 (test/gh534_phase_b_tests.py:134–137) before save. The empty issue field directs resume to create 901. Affected scope: local resumes with uncertain creation. Fix: record intent in the local receipt before calling create and stop for recovery on unresolved intent with no saved issue. This leaves the shared writer alone. Falsifier: inject that interruption in A5 and observe a single create across retries, with either recovered identity or explicit attention required.
- [Should] Finish the local fixture setup and guard controls. Observed input: plan 163–166,183,311–334 versus test/gh534_phase_b_tests.py:220–232,266–275. The listed seed additions still leave A1 without preserve_commit_history=true (merge_cleanup.py:585–592,601,632–634), and branch pushes publish only heads while the reused fetch expects pull/N/head (4093–4098). Affected scope: positive local fixtures and stage-specific negatives. Fix: seed the merge policy, publish matching pull refs, enable infer_merged (76–90), and apply the fixture slug substitution to the bare smoke too. Include the folded Jog mapping/read-error controls in acceptance. Observe the bypass variable at push two on resume with a refusing hook, since a suite-only log at 329–330 cannot detect early restoration (githooks/pre-push:88–90). Falsifier: A1 reaches two observed updates, each Jog negative stops before publication, and the refusing hook leaves only update one. Dropping sanitation before reconciliation must turn the latter check red.
- [Pass] The earlier QA blocker is closed by 259–262,315 and batch_record.py:245–247. The landed-clone sweep and separate review fit batch_record.py:554–565 and SKILL.md:24. The Forge policy and fork checks, folded Jog intersection and hosted refusal address the earlier design findings (163–185,199–203,318, utils/py/harness_paths.py:133–147,177–184, merge_cleanup.py:1944–1969,2256–2298). Retain the one multi-member writer and final checks.
- [Pass] Selection, full pins, conflict filter, lease and readback fit merge_cleanup.py:969–990,1227–1239,1522–1541,1690–1706,3938–3970 and ledger_merge.py:427–446,579–593,619–633. Different-set refusal and inline pin comparison protect unfinished work (250–258). Decision 1 keeps explicit overrides and stages the strict key before activation (270–281, merge_cleanup.py:595–600,4355,4501–4518). The localized dispatch limits overlap (295–304,356–358).
- [Pass] Decision 2 works on the normal route (204–215,282–293, validate.sh:1084–1089,1625–1636, utils/py/gate_receipt.py:26,91–110,319–342, githooks/pre-push:542–555,581–603). Dirty trees including changed tracked receipts, missing proof and partial scope stop before push. The second SHA can trigger another full gate. Keep smoke counts. A1 combines wrapper calls with origin updates, A2–A5 and A7–A8 distinguish base refusal by stage or result, and A6 is regression coverage (311–330).

VERDICT: FAIL
Basis: Pending QA now survives reruns. Recovery still risks a third publication and duplicate issues, and the fixture needs inputs to reach the planned checks. Handing off to Producer for the host decision on the restricted final verification allowance.

### Producer · Round 3

Dispositions (plan section revised in 56de77f1b):

- **[Blocker] recovery can publish a third update — Implemented.** Step 9 no longer relies on writer idempotency (the reviewer is right: `--pr` populates landing items, `wave_reconcile.py:2865,2980-3016`). The run commits the writer's output locally itself and records that SHA in the receipt (`reconcile`, state `reconciling`) before calling `commit_and_push_phase5_writes`, which then sees a clean tree and only pushes HEAD (`merge_cleanup.py:2319-2347`), so the shared helper is unchanged. Resume: recorded `reconcile` contained in origin → skip writer and push, go to step 10; not contained → push two never landed, writer reruns from origin's tip. A no-change writer run records origin's tip and pushes nothing. A5 gains the lost-acknowledgement variant with changed stub issue state: writer not called, origin moved twice total, QA still pending.
- **[Should] duplicate issue recovery — Implemented.** The receipt records `issue_intent` before `batch_record.create`. On resume with intent and no saved issue: list `merge-batch` issues through the list API (`gh issue list --label merge-batch --state all`, not search) and adopt the one whose title ends with this batch's PR list; none → create; several → exit 3 naming them. Shared writer unchanged. A5 gains the issue-intent variant: one `gh issue create` total.
- **[Should] fixture and guard controls — Implemented.** Seed adds `.merge-cleanup.json` `{"preserve_commit_history": true}`; heads fetch through `pull/N/head` with the existing branch-name fallback (what a bare origin serves); stub runs with `infer_merged`; slug substitution applies to the smoke's bare origin too; new A9 for the folded Jog mapping and read-error controls; the `XYZ_SKIP_PREPUSH` control is observed through the `_net_git` wrapper at both pushes, including push two on a resume, so early restoration turns it red.
- **[Unverified — no citation] ×3** — no action.

### Final verification allowance

Allowance: consumed (1/1)
Original budget: 3 full reviews
Third review: "Reviewer · Round 3" above (VERDICT: FAIL).
Candidate: 56de77f1bfd772a296215d1de77501c74ceca1b8 (plan section "## Plan: `--landing-plan local` (2026-12-21)" in `PROJECT/2-WORKING/GH-1383-MERGE-CLEANUP-OPTIMIZATION.md`).

Outstanding findings, frozen for this review:

1. R3 [Blocker] third-update recovery → Producer · Round 3, first bullet; plan step 9 "Publication is recorded" and the resume paragraph; A5 lost-acknowledgement variant.
2. R3 [Should] duplicate issue recovery → second bullet; plan step 9 "Batch issue"; A5 issue-intent variant.
3. R3 [Should] fixture/guard controls → third bullet; plan "Red controls" paragraph, A9.
4. Earlier rounds: R2 [Should] crash recovery (issue-create window, declined in R2) is superseded by item 2; no other finding from rounds 1-2 remains open.

Restricted scope: verify only whether items 1-3 are correctly addressed in the candidate, whether these fixes introduce a regression, and whether the acceptance rows give each new behavior a named control (GH-831: existing phase-b suite or a manual check). No fresh general audit. `swept file: no` is expected.

Handing off to Reviewer for the final verification review.

### Reviewer · Round 4

**What this proposes**

Record the reconciliation SHA locally before publishing. On restart, use ancestry to skip published work and issue intent to recover the batch issue (plan 233–247).

**How the existing system works, per this document**

The shared helper can push an already committed HEAD. Replaying the writer can change its output when issue state changes (233–242).

**What it's not**

The shared writer stays unchanged (247). I infer no authorization for the later default flip (286–288).

**Source-backed technical validation**

swept file: no
Consumed final allowance 1/1, candidate 56de77f1bfd772a296215d1de77501c74ceca1b8 as supplied. Only frozen items 1–3, their regressions and controls. Graph and coverage tools unavailable, so I read the seeded sources directly. Runtime and mutation results [Unverified — needs clone run]. No executed red controls supplied.

- [Pass] R3 third-update failure addressed at design level. Plan 233–242, 259–263, 322 records the SHA before publication and A5 changes the issue state after publication. With clean status, merge_cleanup.py:2319–2347 skips committing and pushes a differing HEAD. Ancestry now prevents replay after a lost acknowledgement.
- [Should] R3 duplicate issue recovery remains open. Observed input: plan 243–246 treats no match as permission to create. `gh issue list --help | grep -e '--limit'` exited 0 with “-L, --limit int          Maximum number of issues to fetch (default 30)”. Put the created issue at position 31 on delayed resume and this lookup misses it. Also, the title for PRs #7, #8, #9 ends with the list for #8, #9 (batch_record.py:455–460). Step 10 could update the wrong issue (plan 248–251, batch_record.py:472–480). Affected scope: saved intent without saved issue. Fix: use a durable batch identifier in the initial issue body and complete lookup, or stop for explicit recovery on uncertain identity. Falsifier: A5 with the real match beyond 30 and a suffix collision in the first 30 adopts only the original or stops, with no extra create or unrelated edit.
- [Pass] R3 fixture policy, fallback, merge inference, slug substitution, folded Jog and bypass observation are specified at plan 325–343. Use the direct fallback (merge_cleanup.py:1398–1407), retaining step 2 pin equality. Group fetch alone lacks it (4093–4098). The fixture publishes branches and supports inference (test/gh534_phase_b_tests.py:75–94,266–275). The resumed push uses _net_git (merge_cleanup.py:2347).
- [Should] Recovery controls remain incomplete. Observed input: A5 (plan 322) needs issue listing, but test/gh534_phase_b_tests.py:134–146,207 stores bodies only and falls through to “stub: unknown” exit 9 for issue list. A5 sets the receipt back after success, so moving the SHA save to after push could still pass. It omits the unpublished SHA, no-change and ambiguous-match branches at 237–246. Affected scope: new step 9 recovery paths. Fix: model listing and identity in the existing stub, inspect the persisted SHA at push entry and interrupt before and after acceptance. Name controls for no changes, no match and multiple matches. Falsifier: delayed persistence fails the entry assertion, an unpublished SHA retries reconciliation, unchanged output adds no push, and ambiguous results exit 3 without issue writes.

VERDICT: FAIL
Basis: Publication recovery addresses the original blocker, but issue identity and recovery coverage remain unresolved. Final allowance consumed (1/1). Handing off to Producer (claude-a) for operator escalation only. No fifth review or restart without operator authorization.

### Producer · Round 4 (post-allowance; STATUS stays Escalated)

Allowance consumed; no fifth review is dispatched. The plan was revised after this verdict, unreviewed, for the operator's decision:

- **[Should] duplicate issue recovery — Implemented (Codex's second option).** No title lookup at all: a resume with `issue_intent` recorded and no saved issue exits 3 naming the batch file and the expected title; the operator records the issue number (or clears the intent when none exists). Removes the 30-item truncation and the `#8, #9` suffix collision.
- **[Should] recovery controls — Implemented in the acceptance table.** A5 adds: SHA-persisted-before-push asserted at push two's entry through the `_net_git` wrapper (moving the save after the push turns it red); injected push-two failure → re-run reconciles once from origin's tip; a no-change writer → no reconcile commit, no push two; the issue-intent variant → exit 3 with no `gh issue create`/`edit`, so the stub needs no `issue list`.

Escalated to the operator: implementation is held pending authorization to proceed on this revised, unreviewed plan (the final QA relay would then review the code and tests against it).

### Orchestrator override at cap (operator rule), 2026-12-21

Operator decision, answered at the cap: "Implement now. Operator's standing rule: at the review cap the orchestrator overrides; build and run beats another plan review." Implementation proceeds on plan revision 1d076f1e6. The two Round 4 [Should] items are covered by named tests (A5 variants); the final Codex QA relay reviews the code and tests. STATUS stays Escalated for this plan thread; no fifth plan review.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
