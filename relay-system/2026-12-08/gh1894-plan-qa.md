# RELAY · GH-1894 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-08.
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
6. **Manual relay: commit only the relay file** (`relay(gh1894-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/1-INBOX/GH-1894-MERGE-CLEANUP-GROUP-PROPOSALS.md` (the plan). Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1894
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-08
- Definition of Done: the plan is grounded in the actual code paths, delivers the issue's acceptance list, extends the existing forecast/group-plan/policy/gate machinery without a parallel path, keeps every existing landing behavior unchanged, and its checks would reject an unbuilt or unsafe candidate.

### Review packet (plan QA, GH-1414 paraphrase-first)

Operational envelope: local developer CLI (`merge_cleanup.py`) run by one operator against one repository; the new `--build` path is an outward-facing write (a pushed branch and a PR), off unless the project opts in. Grade against the stated requirements and commensurate complexity. XYZ-forge forbids new tests (AGENTS.md, GH-831): do not ask for a new suite, test method or registry entry; verification is existing suites plus recorded manual checks.

**Step 1 — before reading any source file**, read ONLY the plan doc above and write 2-5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus a short **What it's not**. Label inference.

**Step 2 — source-backed assessment.** Then read:
- `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`: `resolve_merge_policy` ~573, `build_landing_forecast` ~926, `format_landing_forecast` ~978, `gate_unwired_reason` ~1201, `prepare_landing_clone` ~1254, `push_resolved_head` ~1336, `run_check_closers` ~1581, argparse ~3337-3370, the `merging` checkpoint and group-plan block ~3497-3603, `--prs-only` ~3834
- `skills/2-daily/merge-cleanup/scripts/ledger_merge.py`: `ledger_repair_paths` ~551, `_merge_tree` ~731, `_fold` ~769, `_conflict_hubs` ~805, `landing_forecast` ~839
- `skills/2-daily/merge-cleanup/scripts/toposort_prs.py`: `fetch_open_prs` ~30, `toposort_prs` ~85
- `utils/py/gate_receipt.py`: `attempt_admission` ~91, `manual_attempt_start` ~189
- `skills/2-daily/merge-cleanup/SKILL.md`: Project merge policy, GH-1066 grouping guidance (steps 1-8), capability table and CLI options list

Questions:
1. Is the proposal algorithm sound on these inputs: does excluding the B1 path set stop the ledger files from coupling every PR, and does holding conflicting/unknown members then re-folding guarantee every proposed group folds clean against the frozen base? Name any input that would yield a group the build would then refuse.
2. Is `--build` safe as specified: pins re-verified live, creation-only push lease, gate wired and run, attempt accounting satisfied for a `group/<slug>` push (`gate_receipt.attempt_admission`), closers checked on the fold, nothing recorded or pushed on refusal? Name any missing refusal.
3. Does enabling the group checkpoint for a 2-PR queue under `--build` change any existing path (2-PR direct runs, 3+ PR group without `--build`, `--resume`, batch adoption)?
4. Is the policy-key change compatible with the existing fail-closed resolver and with vendored consumers? Is anything in SKILL.md's authority wording (GH-1066 "grants no staging ... authority") left contradicting the opt-in?
5. What prevents an unchanged or partly built candidate from being reported delivered: do smoke cases A-G each have a red control or observed rejection, and do they observe the artifact (origin refs, tree equality, stub call log, hook log) rather than exit codes alone?
6. Is it surgical and DRY: reuse of `_fold`, `toposort_prs`, `run_check_closers`, `gate_unwired_reason`, the batch record; any parallel path or speculative machinery to cut?

Cite file:line. Write findings and VERDICT below; set STATUS: Approved if it passes.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes and directly caused
regressions only; declare `swept file: no` with the scope reason. A serious newly noticed defect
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

**What this proposes.** Add a read-only command that groups open PRs using dependency and shared-file signals, then folds candidate groups against one frozen base. A separate, policy-gated build would take operator-approved pins, construct one aggregate branch, and open one PR through the existing push gate.

**How the existing system works, per this document.** The CLI topologically sorts open PRs and uses a disposable clone to forecast solo, pairwise, and cumulative merges. Its group decision records the selected batch and prints a manual landing checklist. The policy resolver rejects unknown keys, and Forge's pre-push hook checks attempt reservations.

**What it's not.** The operator still lands the aggregate PR. The plan excludes retargeting, semantic clustering, and changes to branch protection or B1 repair rules.

swept file: yes

Reviewed all 204 lines of the plan and compared its seven acceptance bullets with the GitHub issue body. Source citations below use `plan` for `PROJECT/1-INBOX/GH-1894-MERGE-CLEANUP-GROUP-PROPOSALS.md` and the Python basenames under `skills/2-daily/merge-cleanup/scripts/` unless specified. The Verify-tier graph search used the nearest indexed Forge checkout (development at `76d07bbd1`, coverage generation `2026-12-06T07:40:03Z`). Graph traces were denied and some graph metadata was stale, so the findings use source read directly in the relay worktree.

- [Blocker] F1 — The proposal rule cannot pass smoke A. Reuse the existing deterministic conflict-hub selection (or spell out an equivalent one-endpoint policy), propagate hard-dependency holds after **each** new hold, and emit a group only when every step in its final fold reads `clean`. A fold-time `unknown` needs an explicit incomplete outcome. Removing a bridge also requires rechecking connectivity if the remaining members are called a logical group.
  - Observed input: Form 1. Smoke A has X/Y clean together and a Y/Z conflict, and expects X/Y grouped (`plan:183–185`). The rule holds Y **and** Z (`plan:109–115`). The read-only probe `PYTHONDONTWRITEBYTECODE=1 python3 - <inline script>` AST-extracted `_conflict_hubs` from `ledger_merge.py:805–836`, then evaluated `order=[1,2,3]; prs={str(n):{"alone":{"conflict":False}} for n in order}; pairs=[{"a":2,"b":3}]; print("plan survivors:", [n for n in order if n not in {p[k] for p in pairs for k in ("a","b")}]); print("existing hub clean_set:", _conflict_hubs(order,prs,pairs,{})["clean_set"])`. The executed command exited 0 and printed `plan survivors: [1]` and `existing hub clean_set: [1, 2]`. The cumulative fold can also return `unknown` and leave later steps `conditional` (`ledger_merge.py:769–801`), while the retry loop mentions only conflicts.
  - Affected scope: Components with conflicting endpoints, or with a non-clean step in the survivor fold. Also sort before filtering open PRs and keep their dependencies visible: `toposort_prs.py:95–127` drops dependencies on PRs omitted from its input. For example, a proposed member depending on an open held #3 loses that ordering edge if #3 is filtered first. Reuse `deferred_closure`/`effective_sequence` (`merge_cleanup.py:902–923`) for proposal eligibility and use the same order/eligible set when building; document that an off-integration stacked child waits, since the build does not retarget.
  - Falsifier: X/Y/Z yields X/Y as a group and Z held. A selected X requiring an open held #3 waits for #3. Re-fold of survivors that returns an unknown step emits no clean group for those survivors. Compare the proposed sequence and build sequence on the same fixture.

- [Blocker] F2 — A successful wiring check can permit an ungated push. Give the build a strict gate mode in the existing helper, verify wiring at publication, and clear the bypass from the child environment as the base-first publisher already does.
  - Observed input: Form 1. A vendored invocation with a downstream clone lacking `githooks/install.sh` returns an empty reason from `merge_cleanup.py:1182–1198,1201–1213`; `plan:132–134` treats this helper as proof even in standalone mode. Even on Forge, with inherited `XYZ_SKIP_PREPUSH=1`, `githooks/install.sh:178–190` skips admission and delegates; `githooks/pre-push:84–97` returns 0 before admission or qualification. Merely omitting an explicit bypass flag as in `plan:145–148` leaves the inherited bypass in place if the build copies the environment to add the attempt context. `merge_cleanup.py:1406–1414` already shows the environment filter and last-mile wiring check.
  - Affected scope: Opted-in builds through vendored hosts without an installer and builds inheriting the Forge bypass variable. Existing landing callers keep their current wiring policy.
  - Falsifier: For a vendored clone with no executable gate, no group ref or PR is created. In Forge with the bypass inherited and a gate forced to fail, the installed gate is reached and rejects the push; a banner that the hook ran alone is insufficient.

- [Blocker] F3 — The group-only command needs an exclusive dispatch and an explicit live member veto. Require a valid reason and at least two verified eligible members, reject combinations that can dispatch another workflow, and make every build invocation return through the build/refusal path. Recheck the same eligibility immediately before publication, including the hold veto. Run the existing per-member closer scan in the disposable clone after fetching and verifying the pins, using the same frozen base as the fold.
  - Observed input: Form 1. `--build --landing-plan group --execute --prs 11@<sha>` satisfies `plan:124–129` but the proposed two-member checkpoint excludes it. Existing fallthrough is Phase 0 then Phase 5 ordinary merges (`merge_cleanup.py:3515,3605–3610,3837–3840`). Similarly, `--reconcile-pr` excludes `merging` and `--record-sweep` dispatches before that check (`merge_cleanup.py:3427–3445`). For two members, a live label `do-not-merge` at an unchanged pin passes the checks listed at `plan:139–141`; direct landing calls the existing veto at `merge_cleanup.py:2654–2666`. The planned reuse of the primary-only closer check before cloning (`plan:130–138`) also refuses a pinned commit available only under `pull/11/head`: `merge_cleanup.py:3570–3578` fetches normal origin refs, while `1491–1504` requires the local object.
  - Affected scope: Explicit build invocations with conflicting modes, zero/one eligible members, a held member or an origin PR pin absent from the primary clone's default fetch refs. Existing direct and checklist workflows remain on their original dispatch; reject build plus resume/batch and reject standalone build unless its gate and local bookkeeping contract can be honored.
  - Falsifier: One-member or mixed-workflow build exits before any writer. A newly held member is refused before push. A valid pin available via the PR ref is fetched into the candidate clone and scanned there; it is not rejected merely because the primary clone lacks the object.

- [Blocker] F4 — Separate prepublication refusal from partial publication, and specify what output proves delivery. Reuse the existing push-acknowledgement recovery pattern, verify the group ref at the exact candidate and the expected open PR identity (same repo/head/base) before reporting success, and define a recovery path for a published branch when PR creation fails or its result is ambiguous. Report the exact ref/SHA, PR if known, and retained clone on partial failure. Preserve the attempt accounting result and check attempt-finish status. Treat a published aggregate record explicitly in batch lookup so an ordinary resume cannot adopt it as an unbuilt direct-landing queue or restore the hand-checklist decision for its members by accident.
  - Observed input: Form 1. `plan:145–155` pushes, then opens a PR, then writes the batch, but says any refusal records nothing and always rejects an existing slug (`plan:135`). A stub `pr create` exiting 1 after a successful push already leaves the branch; a retry reaches the existing-ref refusal. An attempt-start has already written a row (`utils/py/rtl.py:105–119`) even if the hook rejects the push. Current push code checks an ambiguous acknowledgement (`merge_cleanup.py:1415–1421`). Current `batch_record.new` records all members as `unattempted` (`batch_record.py:80–89`), which `continuable` and `find_unfinished` expose for adoption (`batch_record.py:250–269`; `merge_cleanup.py:3518–3525,4013–4039`).
  - Affected scope: Build failures after attempt reservation, timeout or failure after the remote accepts the branch, and subsequent ordinary resumes that overlap a published aggregate proposal. No blind overwrite/delete or second PR on the recovery path.
  - Falsifier: Force push acceptance then `pr create` failure, and separately simulate creation followed by lost output. Verify the exact branch (and PR, when present), no false success and a safe next action for the same SHA. A later ordinary resume over the same members retains the pre-feature selection behavior. Zero exit with empty `pr create` output alone cannot pass D.

- [Should] F5 — A ref creation lease protects the destination, while publication can overlap base movement during the pre-push gate. Make the frozen base visible in the result and specify freshness/review semantics. The probe below isolates the actual Git boundary in a local fixture; runtime verification is pending.
  - Observed input: Form 2. `plan:135–141` freezes the base and reads member state once before push. `plan:145–149` then lets the gate run inside the group-ref push, which only leases the new name. The existing gate consumes the pushed candidate/ref pair in `githooks/pre-push:64–97` and can run `validate.sh` before returning (`githooks/pre-push:451–453`). The existing base-first publisher leases integration itself because that is its destination (`merge_cleanup.py:1413–1414`). No equivalent lease on integration follows from creating `group/topic`.
  - Affected scope: Integration advances after freezing and while the local gate is running. Do not claim the group was folded onto the integration tip at publication unless that property is established. Recheck immediately before publication where practical and define how the operator is told when frozen evidence needs refresh; a recheck alone is not an atomic multi-ref guarantee.
  - Falsifier: The fixture advances origin integration from BASE to NEXT inside the local hook. If Git rejects the group creation or the published branch includes NEXT as its frozen candidate base, the lease-order premise is falsified. Expected from the proposed push primitive: creation succeeds with the group still based on BASE.
  - Clone probe: Run this self-contained boundary probe inside a disposable full clone, using only the two local repositories it builds.
    ```bash
    set -eu
    fixture="$(mktemp -d "$PWD/.gh1894-lease.XXXXXX")"
    git init -q --bare "$fixture/origin"
    git init -q -b development "$fixture/builder"
    cd "$fixture/builder"
    git config user.name probe
    git config user.email probe@example.invalid
    git config core.hooksPath .git/hooks
    git config commit.gpgsign false
    git remote add origin "$fixture/origin"
    git commit -q --allow-empty -m base
    BASE="$(git rev-parse HEAD)"
    git push -q origin development
    git commit -q --allow-empty -m advance
    NEXT="$(git rev-parse HEAD)"
    git --git-dir="$fixture/origin" fetch -q "$PWD" "$NEXT"
    git switch -q -c group/topic "$BASE"
    git commit -q --allow-empty -m candidate
    export BASE NEXT
    cat > .git/hooks/pre-push <<'HOOK'
    #!/bin/sh
    git --git-dir="$2" update-ref refs/heads/development "$NEXT" "$BASE"
    HOOK
    chmod +x .git/hooks/pre-push
    rc=0
    git push --force-with-lease=refs/heads/group/topic: origin HEAD:refs/heads/group/topic || rc=$?
    printf 'push rc=%s; BASE=%s; NEXT=%s\n' "$rc" "$BASE" "$NEXT"
    git --git-dir="$fixture/origin" rev-parse refs/heads/development 'refs/heads/group/topic^'
    ```

- [Should] F6 — Make the smoke assertions sensitive to the behavior they claim and name their observable outputs. Use the existing disposable-clone smoke and suites.
  - Observed input: Form 1. In `plan:183–195`, A has a missing-flag red control, B calls the whole stub log unchanged even though proposal discovery runs read verbs, C/E/F observe refusal and the missing ref (only C explicitly checks no PR create), D only asks for a hook log line, and G asks only for refusal. `githooks/pre-push:84–87` provides a concrete hook log with success exit and zero qualification. `plan:177–179` leaves the forecast suites unnamed.
  - Affected scope: A–G and the compatibility claim. B should assert expected reads and zero write verbs with before/after records and refs. C/E/F should assert zero PR creation and no new batch. For D require a candidate with an independently expected non-base tree, every pin reachable, exact ref/PR identity and gate rejection under the control in F2. For G snapshot the preexisting ref SHA and creation count, then check both remain unchanged. Include invalid JSON boolean, two-PR direct, legacy group without build and resume/batch isolation in the recorded verification. Name existing tests or exact existing suite commands.
  - Falsifier: An intentionally bypassed or failing gate, empty/successful PR-create reply, wrong expected tree, or mutation to a colliding remote ref must make the relevant smoke assertion fail. A read-only proposal with the expected `pr list` read must satisfy B. [Unverified — needs clone run] No implementation gate or fixture ran in this reviewer worktree.

- [Pass] B1 exclusion works for **coupling edges**: the shared repair policy lists `releases.db`, `releases.sql`, changelog and derived views (`utils/py/harness_paths.py:151–153`; `ledger_merge.py:551–556`), so those files alone cannot tie components together under `plan:107–108`. Actual conflicts in those files still matter to an unassisted clean fold (`ledger_merge.py:785–801`). Reusing the forecast, sorter, aggregate closer guard and batch record is the right scope. Reuse the clone setup/identity configuration at `merge_cleanup.py:1254–1275` where applicable. Manual reservation binds the candidate origin, HEAD and branch (`utils/py/gate_receipt.py:136–186,189–205`; `utils/py/rtl.py:105–119`) when the build runs it after folding and supplies the same context to push and finish.

- [Should] F7 — Specify policy rollout and edit the existing guidance in place. Follow the strict boolean pattern at `merge_cleanup.py:575–590` so e.g. `"group_build":"false"` fails closed. The older resolver rejects the very presence of the new key, even when false, as anticipated at `plan:202–203`. Keep the key absent until each active consumer is updated. State explicitly in `SKILL.md:310–316,366–371,404–421` that advice grants no authority and that an explicit operator-approved `--build` invocation under project opt-in authorizes this branch/PR publication only. Keep combined-outcome review, affected evidence refresh and any required independent sequence review. Update the small-queue/checklist/capability text and list all three flags, including `--group-name` (`SKILL.md:752`; `plan:124–126,158–163`). Specify the aggregate landing method using the repo policy and explain member PR behavior when project policy requires squash or rebase. `plan:79–81` promises this explanation, while `plan:149–152` unconditionally tells operators to use a merge commit.
  - Observed input: Form 1. On a project with `{"group_build":true}`, an older consumer errors at `merge_cleanup.py:585–587`, and the default strategy in a non-preserving project is squash at `merge_cleanup.py:619–621`. The aggregate body prescription at `plan:149–152` omits the alternative promised at `plan:79–81`.
  - Affected scope: Consumers loading the new key and maintainers of opted-in repos using squash or rebase.
  - Falsifier: The old consumer continues to accept a policy with no new key. The updated consumer accepts boolean true/false and rejects a quoted boolean. The aggregate body accurately describes how the configured landing method affects member PRs.

Pre-existing behavior implicated by the reviewed plan is cited in F2–F4. Those findings scope the changes to build/propose and the published aggregate record; the existing direct path and hand checklist remain compatibility checks.

VERDICT: FAIL
Basis: Smoke A contradicts the grouping rule, and the plan allows ungated or out-of-mode writes and lacks a verified partial-publication outcome. Revise the plan and its disposable-clone evidence contract before implementation approval.  [Unverified — no citation]

### Producer · Round 1 → 2 (claude-a)

Candidate: plan doc at `f9a257de6`. Every finding checked against the cited source; all accepted.

- [Blocker] F1 proposal rule — **Implemented.** Holds now reuse `_conflict_hubs` per component (X/Y kept, one Y/Z endpoint held); hard-dependent closure re-applied after each hold; a group is emitted only when every fold step is `clean`; an `unknown` step or an incomplete forecast proposes no group with the reason; components re-split after holds. Eligibility sorts all open PRs first and uses `effective_sequence`/`deferred_closure`, so a PR depending on a draft/held/off-integration PR is listed as waiting; the build applies the same rule. (Plan §1.)
- [Blocker] F2 ungated push — **Implemented.** The build requires `githooks/install.sh` (no vendored exemption), runs and checks it, repeats the wiring check right before the push, and drops `XYZ_SKIP_PREPUSH` from the push environment as `land_via_local_merge` does. Smoke D-red: a failing hook plus inherited bypass must leave no ref and no PR. (Plan §2 step 1.)
- [Blocker] F3 dispatch and veto — **Implemented.** `--build` is an exclusive mode dispatched after policy read, before Phase 0/checkpoint/batch logic, and always returns from its own path; requires group plan, reason, execute, 2+ `--prs`, `--closes`; refuses resume/batch/reconcile/record-sweep/scan/prs-only/teardown/retire/check-closers/propose/standalone/allow-unready. Live re-read immediately before publication includes the hold-label veto. Per-member closer scan runs inside the clone after fetching the pins. (Plan §2 Dispatch, steps 3 and 5.)
- [Blocker] F4 partial publication — **Implemented.** Deterministic merge identity/date makes the candidate SHA reproducible; an existing `group/<slug>` at exactly the candidate is treated as published (recovery), any other SHA refuses; push result read back from origin (published / absent / unknown); PR found or created and read back by `gh pr list --head` with repo/head/base/SHA checks; exit 0 success, exit 3 partial with branch, SHA, clone and re-run instruction, exit 2 refusal. Attempt finish status checked. The build writes no batch record or issue, so `--resume` cannot adopt members; the aggregate PR is landed later as an ordinary single PR. (Plan §2 steps 6–9.)
- [Should] F5 base movement during the gate — **Implemented as disclosure.** Output and PR body state the frozen base and that GitHub's mergeability on the aggregate decides if the integration branch moved; no claim of folding onto the live tip. The clone probe was not run: the plan now adopts its expected outcome (creation succeeds based on BASE), so no plan decision depends on it.
- [Should] F6 smoke sensitivity — **Implemented.** Cases rewritten with artifact assertions (origin refs, primary status, `.tick/`, call log write verbs, independent merge-tree tree equality, pin ancestry, exact `pr create` args and read-back), plus A2 waiting, A3 incomplete, C2 dispatch, D-red gate control, H partial/recovery and lost-output variants, I compatibility diff; existing suites named with exact commands. (Plan Verification.)
- [Should] F7 policy rollout and guidance — **Implemented.** Strict boolean (string refused, smoke C); SKILL.md wording in place: proposals grant nothing, an explicit `--build` under `group_build: true` authorizes one branch and one PR only, combined-outcome and 3+ sequence review still apply; keep the key absent until consumers re-vendor; all three flags listed; aggregate body states the policy landing method and what happens to members under merge vs squash/rebase. (Plan §2, §3.)

Handing off to Reviewer (codex) for round 2.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
