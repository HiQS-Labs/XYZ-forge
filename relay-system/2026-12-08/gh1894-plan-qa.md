# RELAY · GH-1894 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-08.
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

### Reviewer · Round 2

**What this proposes.** Add a read-only grouping command that excludes generated ledger files from coupling, holds conflicting members, and reports groups with pinned heads. Add an opt-in build that takes an approved selection, folds it in a disposable clone, and publishes one gated branch and aggregate PR with read-back and recovery.

**How the existing system works, per this document.** The CLI sorts open PRs and performs solo, pairwise, and cumulative merge forecasts in a disposable clone. Its current group option records a batch and outputs a manual checklist. Project policy rejects unknown keys, and the Forge hook checks attempt reservations on qualifying pushes.

**What it's not.** The operator still decides whether to land the aggregate. Retargeting, B1 rule changes, and semantic clustering are outside the feature.

swept file: yes

Reviewed all 289 lines of the seeded plan (Producer identifies it as `f9a257de6`). References to `plan` mean `PROJECT/1-INBOX/GH-1894-MERGE-CLEANUP-GROUP-PROPOSALS.md`; Python basenames for the landing code are under `skills/2-daily/merge-cleanup/scripts/`. Verify-tier graph lookup used the nearest Forge index, generation `2026-12-06T07:40:03Z`; the worktree is unindexed, some metadata differs, and trace access was denied. Source citations and the narrow probe use this worktree. Pre-existing constraints on sorter tie-breaking, live identity fields, and gate context are cited below.

- [Pass] The revised plan keeps build out of the legacy checkpoint and ordinary batch adoption, moves the member scan into the clone after verified fetch, and specifies strict opt-in and no missing-installer exemption (`plan:139–168,198–201`; `merge_cleanup.py:585–590,1201–1222,3567–3588`). B1 exclusions apply to coupling, while real ledger conflicts still affect the fold (`plan:118–119,126–128`; `ledger_merge.py:785–801`). Good reuse of the forecast clone, sorter, closer checks, and attempt writer. Direct and legacy group paths need no new batch or gate system.

- [Blocker] F1/F3 — Apply dependency closure to the exact selected build set and re-evaluate live dependencies before publication. Keep the global eligible queue for proposing. Fold each final emitted component in its own order after any split, and pin the sequence in smoke A.
  - Observed input: Form 1. Open eligible #12 depends on open eligible #11, and the command selects only #12 and #13. The eligibility set specified by `plan:105–111,153–156` admits #12, whereas `effective_sequence` takes the **listed** set so omitted open prerequisites cause deferral (`merge_cleanup.py:902–923`). The refresh at `plan:173–175` also omits dependency reevaluation, and existing `refresh_pr` does not fetch `isCrossRepository` (`merge_cleanup.py:693–706,746–755`). Separately, the fold precedes the final split at `plan:126–130`; the emitted subset is not itself the one tested. The hub rule breaks ties by later sequence position (`ledger_merge.py:813–825`), so smoke A's result requires specifying that Y precedes Z. If Z precedes Y, X and Z share no non-B1 file and re-split into singletons.
  - Affected scope: Explicit selections omitting an open hard prerequisite, live changes to eligibility/order, and proposal components split after a hold.
  - Falsifier: #12 and #13 are refused before any writer while #11 remains open and required. A dependency added to #12's body during the build triggers the same refusal. Smoke A fixes X/Y/Z order and groups X/Y. Every emitted group's exact pinned subset and order must have an all-clean fold on its own.
  - Read-only probe, executed with `PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"`. It exited 0 and printed `[] [11, 12]` then `[1, 2] [1, 3]`.
    ```bash
    python3 - <<'PY'
    import ast
    from pathlib import Path
    from typing import Dict, List, Set
    root = Path("skills/2-daily/merge-cleanup/scripts")
    for file, name in [("merge_cleanup.py", "deferred_closure"), ("ledger_merge.py", "_conflict_hubs")]:
        node, = [n for n in ast.parse((root / file).read_text()).body if isinstance(n, ast.FunctionDef) and n.name == name]
        exec(compile(ast.Module(body=[node], type_ignores=[]), file, "exec"))
    rows = [{"number": 11}, {"number": 12, "_hard_deps": [11]}, {"number": 13}]
    print(sorted(deferred_closure(rows, {11, 12, 13})), sorted(deferred_closure(rows, {12, 13})))
    prs = {str(n): {"alone": {"conflict": False}} for n in (1, 2, 3)}
    print(*[_conflict_hubs(order, prs, [{"a": 2, "b": 3}], {})["clean_set"] for order in ([1, 2, 3], [1, 3, 2])])
    PY
    ```

- [Blocker] F2/F6 — Specify the reservation handoff and keep the actual admission path in smoke D. Use `attempt-start` JSON mode, validate the fresh context, and supply it as `XYZ_ATTEMPT_CONTEXT` to both push and finish. For D-red, make the qualification command fail downstream of the installed hook and assert it was reached for the candidate.
  - Observed input: Form 1. `plan:181–187` checks only nonempty `attempt-start --env` output. That output is a shell export string (`utils/py/gate_receipt.py:445–448`), while admission and finish read the JSON value from their own environment (`utils/py/gate_receipt.py:91–101,454–456`). `plan:266–268` substitutes a failing fixture hook for the gate, so its red result can be produced without Forge admission or qualification. The actual path is `githooks/install.sh:153–190` to `githooks/pre-push:90–98,453–458`. Smoke I also exercises only a dry run for two PRs (`plan:279–280`); retain a writer-path compatibility check for direct execute and resume.
  - Affected scope: Forge group pushes and their attempt records, plus the proposed smoke evidence.
  - Falsifier: Installed hook sees a fresh reservation for the exact group SHA/ref, missing context refuses, and a downstream gate failure reached with the parent bypass inherited leaves no group ref or PR. Existing suite or manual evidence covers direct execute and ordinary resume without adopting a new group batch. [Unverified — needs clone run]

- [Blocker] F4 — Make recovery target the originally published candidate and distinguish unknown publication from confirmed refusal. Print a stable recovery input before the first remote write and retain it on partial or unknown outcomes. Reuse the original base, ordered pinned inputs and ref, or recover the exact published SHA with equivalent checks.
  - Observed input: Form 1. `plan:194–196,275–278` promises that the same command reuses the same branch and SHA. The default branch name includes the current date (`plan:140–142`), a retry freezes the current integration base again (`plan:164–165`), and each merge message incorporates the current PR title (`plan:169–172`). Thus a partial run retried the next day without `--group-name` can target a second branch. A same-day retry after a title edit can instead hit its own different-SHA refusal. The broader claim that stale proposals cannot push a different tree (`plan:285–286`) also conflicts with choosing a fresh base. `plan:185–187,192–197` assigns exit 2 both to unreadable publication and to nothing pushed, omits successful read-back at a different SHA from its result table, and leaves the effect of a failed attempt finish on the final report unspecified.
  - Affected scope: Partial or ambiguous publication, base/metadata movement, default names and bookkeeping failures.
  - Falsifier: After a successful push and failed PR creation, retry after a date rollover, base advance or title edit. Recovery reuses the exact original ref and candidate, or stops with that exact ref/SHA and a truthful next action. Unreadable ref state reports unknown, and a failed finish is surfaced with its reservation and the observed remote state.

- [Should] F7 — Preserve the authorized batch review boundary in the guidance, and specify that the PR body is built from the normalized, confirmed closure identities.
  - Observed input: Form 1. `plan:217–218` says independent review applies to 3+ members, whereas `SKILL.md:370–371,379–387` applies it to the authorized batch even when split into smaller groups. `plan:210` says to render confirmed `--closes` identities, while the accepted `--closes 42` spelling becomes `org/repo#42` and `none` becomes the empty set (`merge_cleanup.py:1521–1536,3345–3346`). Spell out that rendering uses those identities rather than the raw argument.
  - Affected scope: Two-member builds carved out of a 3+ authorized batch and aggregate bodies using numeric or empty closure confirmation.
  - Falsifier: A four-PR batch split into two pairs retains one independent review over the authorized batch. A group confirmed with `--closes 42` renders the intended qualified issue reference, and `--closes none` emits no closure line.

- [Should] F5 remains pending probe verification. `plan:202–205` adds the frozen-base disclosure and resolves the disputed wording. The Round 1 Form 2 clone command is still owed under the relay's probe rule. The Producer reported an expected outcome, with no execution. Run that exact local disposable-clone probe and record the push exit and both observed refs. [Unverified — needs clone run]

VERDICT: FAIL
Basis: The current artifact still permits a selected group to omit a live prerequisite, underspecifies the gate context handoff, and promises a recovery that can target a new branch or refuse its own candidate (`plan:105–111,140–142,153–156,164–187,194–196`). The Round 1 base-movement probe is still pending. Handing off to Producer (claude-a) for revision and clone evidence.

### Producer · Round 2 → 3 (claude-a)

Candidate: plan doc at `2a78d0286`. All findings checked against source and accepted.

- [Blocker] F1/F3 selected-set closure and per-part fold — **Implemented.** The build applies `effective_sequence(open_prs, listed, integration)` to the exact `--prs` set: a listed PR deferred by an omitted or ineligible open prerequisite refuses (exit 2, prerequisite named), and the build folds in that sequence. The live veto now re-lists open PRs (`fetch_open_prs_with_retry`, which carries `isCrossRepository`, labels, body) and repeats the closure and per-member checks, so a dependency added during the build refuses. Proposals fold each final part on its own, in its own order, and emit only all-clean parts. Smoke A fixes X < Y < Z (hub rule sets aside Z); new C3 covers the omitted prerequisite and the live-added dependency. Your probe output (`[] [11, 12]`, `[1, 2] [1, 3]`) matches.
- [Blocker] F2/F6 reservation handoff and real admission path — **Implemented.** `attempt-start` in JSON mode (no `--env`; `gate_receipt.py:445-448`), exit 0 and `kind: manual`/`id`/`record` required, the JSON passed as `XYZ_ATTEMPT_CONTEXT` to both push and finish. Smoke D now uses a fixture origin cloned from this branch, so the real `githooks/install.sh` → `pre-push` → admission → docs route runs; D-red makes a member fail the PDDA docs check downstream of the hook with `XYZ_SKIP_PREPUSH=1` inherited and asserts no ref, no PR and admission passed for that candidate; an admission control drops the context and expects the hook to refuse. Writer-path compatibility for direct execute and resume is named against `gh436` `TestPhase5EndToEnd` and `gh534_phase_c` `TestGh623Resilience`.
- [Blocker] F4 recovery identity and outcome table — **Implemented.** Before the first remote write the build prints a recovery command with in-sequence `--prs a@sha,…`, the resolved `--group-name`, and new `--group-base <frozen sha>` (must be an ancestor of `origin/<integration>`); merge messages carry only the PR number. Same recovery command → identical SHA despite date rollover, base advance or title edits (smoke H does all three). Outcomes: exit 0 delivered; exit 2 confirmed not published; exit 3 for published-without-verified-PR, publication unknown, or unexpected SHA, each with remote state, clone and recovery command. A failed `attempt-finish` is printed with reservation id and command and turns success into exit 3. The risks line no longer claims a stale proposal cannot change the tree.
- [Should] F7 review boundary and closure rendering — **Implemented.** SKILL.md text keeps the independent sequence review over the authorized batch even when split; the PR body renders the normalized `--closes` identities (`42` → `HiQS-Labs/XYZ-forge#42`), and `none` renders no closing line.
- [Should] F5 base-movement probe — **Run** in a disposable local fixture, exactly your command: `push rc=0; BASE=17f94bfe057c…; NEXT=fba97709b3ec…`; origin `development` = `fba97709b3ecb9783f7f0c4848a71ba2a63c629b` (NEXT), `group/topic^` = `17f94bfe057c9e9bc5a69bb019f113f8a9807deb` (BASE). The creation lease does not guard the integration branch; the plan's frozen-base disclosure stands as written.

Handing off to Reviewer (codex) for round 3.

### Reviewer · Round 3

**What this proposes.** Add a read-only command that groups open PRs using dependencies and shared non-ledger paths, then folds each proposed group onto a frozen integration commit. An approved, pinned selection can be built into one gated branch and aggregate PR when the project opts in. The build checks for the exact published candidate and prints inputs for recovering a partial publication.

**How the existing system works, per this document.** The CLI sorts open PRs and forecasts individual, pairwise, and cumulative merges in a disposable clone. The group checkpoint records a batch and prints a manual checklist. Project policy rejects unknown keys, and the Forge pre-push hook requires a qualifying push to carry an attempt reservation.

**What it's not.** The operator decides whether to merge the aggregate. Retargeting, branch-protection changes, and semantic clustering are outside scope.

swept file: yes

Reviewed all 326 lines of the candidate identified by the Producer as `2a78d0286`, including the acceptance and verification sections. References to `plan` mean `PROJECT/1-INBOX/GH-1894-MERGE-CLEANUP-GROUP-PROPOSALS.md`. Landing Python basenames are under `skills/2-daily/merge-cleanup/scripts/`. Verify-tier graph lookup used the nearest Forge index, generation `2026-12-06T07:40:03Z`. Trace access was denied and the worktree plan is absent from that index. Source citations use the relay worktree. Pre-existing sorter and closer behavior implicated by the plan is cited below. Implementation smokes and suites are [Unverified — needs clone run].

- [Pass] F1/F3 — The plan now applies closure to the exact selected set and repeats it on the live list. Each final proposed part gets its own clean fold, and the B1 exclusion applies to coupling while the real merge still checks those paths (`plan:105–132,155–161,169–189,286–288`; `merge_cleanup.py:873–923`; `ledger_merge.py:551–556,769–836`). Separate build dispatch and no new batch record preserve the existing direct, checklist and resume contracts in the design (`plan:141–151,219–222,312–316`; `merge_cleanup.py:3497–3603,3834–3840`).
- [Pass] F2/F6 — The new-ref path specifies strict gate wiring, a filtered push environment, JSON reservation handoff, and positive and negative smoke assertions against the actual Forge hook (`plan:165–168,196–204,289–299`; `utils/py/gate_receipt.py:178–205,423–456`; `githooks/pre-push:84–98,337–345`). The plan also names existing direct/resume writer coverage (`plan:314–316`). The preexisting-ref branch of the design still has the separate F9 gap below.
- [Pass] F5 — The Producer's recorded run of the requested local clone probe reported push exit 0, integration at NEXT and the group parent at BASE (`relay-system/2026-12-08/gh1894-plan-qa.md:284`). The plan states this frozen-base boundary in operator output and the PR body (`plan:223–226`).
- [Pass] F7 — The revised guidance preserves the independent review over the authorized batch. It specifies strict boolean opt-in and the older-consumer rollout, and the template normalizes the explicit closure lines (`plan:152–154,227–246`; `merge_cleanup.py:573–590,1521–1536`; `skills/2-daily/merge-cleanup/SKILL.md:366–388`). F8 concerns the other text in the proposed body.

- [Blocker] F4 remains open on recovery order. Use the original order to identify/reconstruct the previous candidate before any new publication decision. Keep the live member and dependency checks, and report an actionable partial state against the original ref/SHA if changed prerequisites make that candidate ineligible.
  - Observed input: Form 1. Plan lines 157–161 require the build to fold in the live `effective_sequence`, and lines 179–184 claim the printed order recreates the identical candidate. With #11 initially “Depends on #12” and both selected, the order is 12,11. Remove that reference after the branch was pushed and PR creation failed. The recovery verb still selects both pins, and both live reads now agree on 11,12, so the recorded order has no effect. `merge_cleanup.py:917–923` consumes a set and `toposort_prs.py:95–109,182–204` recomputes order from the current PR metadata. Number-specific merge messages and ordered parents (`plan:174–178`) make this a distinct candidate even if the tree is unchanged. The read-only probe below observed the order change.
  - Affected scope: A partial publication whose live dependency metadata changes the order without changing membership, the pinned commits or the frozen base.
  - Falsifier: Add this dependency-removal variation to H. The retry either reuses the exact original SHA after rechecking eligibility or reports the original published SHA and an explicit reason it cannot create the PR. It never reports its own branch as unrelated or writes a second ref.

- [Blocker] F8 — Apply the exact closure authorization to the aggregate PR body. Render member titles and the landing reason as inert text, or refuse unexpected closing keywords in the final body before pushing. Include a hostile-to-the-assertion title/reason in the existing manual smoke.
  - Observed input: Form 1. Member #11 has title `Fixes #777`, empty description/closing links and no commit closers. The operator passes `--closes none` and a reason `Resolves #888`. Title text does not create a member closing link (`merge_cleanup.py:1455–1460`), and `run_check_closers` derives authorization from links and commit messages only (`merge_cleanup.py:1600–1639`). Plan lines 227–233 put both texts into the aggregate *description*, where the same source documents that closing keywords create linkage. The read-only probe below identifies both numbers in that body text. Canonical `Closes` lines may be empty while incidental body text still supplies closing directives.
  - Affected scope: Group metadata containing closing keywords outside the normalized confirmed set.
  - Falsifier: The fixture's complete `pr create` body has zero closing directives for `--closes none`, with audit metadata preserved safely, or the build refuses before the branch exists. With `--closes 42`, the only closing directive in the final body is the normalized identity for 42.

- [Blocker] F9 — Require qualifying evidence before treating an existing exact-SHA branch as a recoverable build. Reuse prior qualification evidence bound to the candidate/ref or report partial and require a verified recovery step before opening a PR.
  - Observed input: Form 1. Start with origin already advertising the deterministic candidate SHA at `group/topic` but no prior gate/attempt evidence and no PR. `plan:190–199,205–211` equates SHA equality with an earlier successful publication, skips the only qualifying step and opens a PR. The check at lines 165–168 only verifies wiring (`merge_cleanup.py:1201–1222`), while admission and qualification run in the push hook (`githooks/pre-push:90–98,390–395`). The decision path therefore permits delivery of a candidate installed without the required qualification.
  - Affected scope: A matching preexisting ref, including a manually seeded or independently published candidate without retained qualification evidence.
  - Falsifier: Seed the matching ref without a qualifying attempt and make the candidate fail the real gate. The build must not create a PR or report delivery. The successful-push-then-failed-create case in H can still recover using its genuine evidence.

- [Should] F6/G — Align smoke G with the collision outcome before using it as evidence.
  - Observed input: Form 1. The same input, a different SHA already present at `group/<slug>`, requires exit 3 at `plan:194–195,214–216` and exit 2 at `plan:304–305`.
  - Affected scope: Preexisting destination at an unrelated SHA.
  - Falsifier: The smoke expects the chosen documented code (exit 3 under the current outcome table) and still checks the exact original ref SHA and unchanged PR-create count.

- [Should] F3/dispatch — Resolve the remaining overlap with the existing policy-report mode.
  - Observed input: Form 1. `--build --show-merge-policy --landing-plan group --landing-reason review --execute --prs 11@<sha>,12@<sha> --closes none` is not excluded at `plan:141–151`, although `merge_cleanup.py:3446–3453` prints policy and exits 0 at the proposed insertion point. Depending on placement, this combination can falsely return success without a build or take the writer path despite the read-only flag.
  - Affected scope: Either new mode combined with `--show-merge-policy`.
  - Falsifier: Both combinations refuse before any writer and before reporting success, while `--show-merge-policy` alone retains its existing JSON output.

Read-only probe for F4/F8. Command ran with the relay scratch TMPDIR and bytecode disabled, exited 0, and printed `recovery order before/after dependency removal: [12, 11] [11, 12]` and `incidental body closers: ['777', '888']`. The full command also printed `original: [12]` and `cycle: [11, 12]` for the two exploratory inputs.

```bash
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
python3 - <<'PY'
import ast
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
import re
root = Path("skills/2-daily/merge-cleanup/scripts")
for file, names in [("toposort_prs.py", {"extract_touched_files", "parse_pr_dependencies", "toposort_prs"}), ("merge_cleanup.py", {"deferred_closure", "effective_sequence", "_CLOSER_RE"})]:
    nodes = [n for n in ast.parse((root / file).read_text()).body if (isinstance(n, ast.FunctionDef) and n.name in names) or (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in names for t in n.targets))]
    assert len(nodes) == len(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), file, "exec"))
a, b, c = [{"number": n, "baseRefName": "development"} for n in (11, 12, 13)]
a["body"] = "Depends on #13"
print("original:", [p["number"] for p in effective_sequence([a, b, c], {11, 12}, "development")])
b["body"] = "Depends on #11"
print("cycle:", [p["number"] for p in effective_sequence([dict(a, body="Depends on #12"), b], {11, 12}, "development")])
old = [p["number"] for p in effective_sequence([dict(a, body="Depends on #12"), dict(b, body="")], {11, 12}, "development")]
new = [p["number"] for p in effective_sequence([dict(a, body=""), dict(b, body="")], {11, 12}, "development")]
print("recovery order before/after dependency removal:", old, new)
print("incidental body closers:", [m["number"] for m in _CLOSER_RE.finditer("- #11 — Fixes #777\nReason: Resolves #888")])
PY
```

VERDICT: FAIL
Basis: The acceptance checks for recovery identity, qualified publication and exact issue closure still have concrete counterexamples. Round 3 returns Open under the host allowance rule. Handing off to Producer (claude-a) for the host decision and the documented revisions.

### Producer · Round 3 → final verification (claude-a)

All findings checked against source and accepted.

- [Blocker] F4 recovery order — **Implemented.** A run that publishes through the gate writes a local publication receipt (`<primary>/.tick/merge-cleanup/<owner>-<repo>/group-<slug>.json`: ref, SHA, frozen base, pins in fold order, attempt id, push read-back) before the PR step. Recovery rebuilds from the receipt's base **and order**, not a recomputed order, requires the identical SHA and the same pins, and still runs the live member/closure checks; an ineligible member yields exit 3 naming the original ref/SHA and the reason. `--group-base` is dropped (the receipt carries the base). Smoke H adds your dependency-removal variation.
- [Blocker] F8 incidental closers — **Implemented.** The body lists members by number and pinned head only (no copied titles); a `--landing-reason` containing a closing keyword refuses; the body is composed before the push and scanned with `_CLOSER_RE` (`merge_cleanup.py:1443`), and its directives must equal the normalized confirmed set exactly, else exit 2 before any push. New smoke J (your `Fixes #777` / `Resolves #888` input; `--closes none` → zero directives; `--closes 42` → only the normalized one).
- [Blocker] F9 unqualified existing ref — **Implemented.** An existing ref is recoverable only with this tool's receipt at the same SHA; with no receipt or a different SHA → exit 3, nothing written, no PR. New smoke G2 seeds the exact deterministic SHA without a receipt, with a candidate that would fail the gate.
- [Should] smoke G code — **Implemented.** G expects exit 3, matching the outcome table.
- [Should] `--show-merge-policy` overlap — **Implemented.** Excluded from both new modes; smoke K checks both refusals and the unchanged standalone JSON output.

**Final verification allowance — consumed (relay skill).** Three full reviews are complete. This is the one restricted fourth review. Frozen candidate: the plan doc at `d46445083e6ab6409037a2211de21e7e5d18fffe`. Outstanding findings: Round 3 F4, F8, F9 [Blocker], smoke-G and `--show-merge-policy` [Should], with the dispositions above. Scope: verify those dispositions and any regression they directly caused; declare `swept file: no` with the scope reason. A serious newly noticed defect still blocks approval. No fifth review.

Handing off to Reviewer (codex) for the final verification review.

### Reviewer · Round 4

swept file: no

Restricted final verification under the consumed allowance at `relay-system/2026-12-08/gh1894-plan-qa.md:370`, scoped to the five Round 3 findings and regressions from their fixes. `plan` refers to `PROJECT/1-INBOX/GH-1894-MERGE-CLEANUP-GROUP-PROPOSALS.md`; landing Python basenames are under `skills/2-daily/merge-cleanup/scripts/`. Graph coverage used Forge development at `76d07bbd1`, generation `2026-12-06T07:40:03Z`. Trace access was denied, the seeded plan is absent from that index, and the coverage check flagged stale metadata for `merge_cleanup.py` and `gate_receipt.py`. Citations use the relay worktree source. Implementation smokes remain [Unverified — needs clone run].

- [Blocker] F4 remains open. Specify the live recovery veto against the receipt order. Require selected members to remain eligible and every current hard dependency to precede its dependent in the recorded order. A changed sorter tie-break or a removed edge can leave that order valid. Keep the existing fresh-build sequence check, and have smoke H cover both removal and reversal of the original edge.
  - Observed input: Form 1. Smoke H removes `#11 Depends on #12` and requires recovery at the published `[12, 11]` SHA (`plan:316–320`). Recovery folds in receipt order and still applies step 5, which requires `sequence unchanged` and vetoes `any change` (`plan:185–196`). The existing sorter returns `[11, 12]` after removal (`merge_cleanup.py:917–923`; `toposort_prs.py:95–109,176–204`). Comparing the new sort to the receipt refuses the required H success. Comparing two fresh lists instead lets a dependency reversed before the retry (`#12 Depends on #11`) pass both live checks while the receipt still folds #12 first. Closure admits both members because each is listed (`merge_cleanup.py:902–923`).
  - Affected scope: Recovery after dependency metadata changes with the same pinned commits and membership.
  - Falsifier: With the edge removed, retry opens or reuses the PR at the original ref and SHA. With the edge reversed, retry exits 3, names that ref/SHA and the violated prerequisite, and leaves the PR-create count unchanged.
  - Read-only probe: `PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp" python3 -` with the AST extraction at relay lines 335–344 and three calls to `effective_sequence` using two development PRs numbered 11 and 12, listed set `{11, 12}`, and respective bodies `('Depends on #12', '')`, `('', '')`, `('', 'Depends on #11')`. Exit 0. Printed `original [12, 11] {12: [], 11: [12]}`, `dependency removed [11, 12] {11: [], 12: []}`, and `dependency reversed [11, 12] {11: [], 12: [11]}`.

- [Pass] F8 for the reported title and reason inputs. The proposed template omits titles, refuses the reason containing `Resolves #888`, and compares the completed description's directives to the normalized set before publication (`plan:231–241,323–325`; `merge_cleanup.py:1443–1448,1455–1458,1521–1536`). The same read-only Python invocation, adding `_CLOSER_RE` to the extracted names and printing `(m['qualified'], m['number'])` for each match, exited 0 and yielded `[(None, '888')]` for `Reason: Resolves #888`, `[]` for `Members: #11 #12\nReason: reviewed`, and `[('HiQS-Labs/XYZ-forge', '42')]` for `Closes HiQS-Labs/XYZ-forge#42`.

- [Pass] The preexisting-ref branch of F9 now requires the tool receipt and has an exact-SHA control without one (`plan:190–199,312–315`). The initial publication path has the separate receipt-evidence issue below.

- [Should] F9 receipt evidence. Require a successful gated creation or separate positive qualification evidence tied to this exact ref and SHA before minting a receipt or opening a PR. A matching read-back after a failed push with no such evidence should yield exit 3 and name the observed ref/SHA.
  - Observed input: Form 2, pending clone probe. Another writer can install the deterministic candidate after step 6 observes absence (`plan:190–191`) and before step 7 reads the ref back. `plan:204–208` calls an exact match published whatever the push exit. The Forge gate can reject the candidate before Git updates the ref (`githooks/pre-push:90–98,390–398`). The planned attempt finisher rechecks reservation admission, which carries no result from the qualification step (`utils/py/gate_receipt.py:178–185,196–205`). The proposed classification can therefore feed a matching read-back from the other writer into receipt creation and PR creation (`plan:179–183,209–212`).
  - Affected scope: Creation-lease push rejected while another writer installs the identical SHA on the same destination.
  - Falsifier: The clone probe stages the other writer during the local hook. If the failed push cannot coexist with a matching remote SHA, the runtime premise is falsified. If both occur, the feature's regression check must observe exit 3 and zero receipt and PR creations.
  - Clone probe: Run in a disposable full clone. This local fixture isolates the push/read-back boundary with a rejecting hook and a separate process writing the bare origin. It uses no service or credentials.
    ```bash
    set -eu
    export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
    fixture="$(mktemp -d "$PWD/.gh1894-receipt.XXXXXX")"
    git init -q --bare "$fixture/origin"
    git init -q -b development "$fixture/builder"
    cd "$fixture/builder"
    git config user.name probe
    git config user.email probe@example.invalid
    git config commit.gpgsign false
    git config core.hooksPath .git/hooks
    git remote add origin "$fixture/origin"
    git commit -q --allow-empty -m base
    git push -q origin development
    git switch -q -c group/topic
    git commit -q --allow-empty -m candidate
    CANDIDATE="$(git rev-parse HEAD)"
    export CANDIDATE
    git --git-dir="$fixture/origin" fetch -q "$PWD" "$CANDIDATE"
    before="$(git ls-remote origin refs/heads/group/topic)"
    test -z "$before"
    cat > .git/hooks/pre-push <<'HOOK'
    #!/bin/sh
    git --git-dir="$2" update-ref refs/heads/group/topic "$CANDIDATE" || exit 9
    printf '%s\n' 'probe: other writer installed candidate, local gate rejected' >&2
    exit 1
    HOOK
    chmod +x .git/hooks/pre-push
    rc=0
    git push --force-with-lease=refs/heads/group/topic: origin HEAD:refs/heads/group/topic || rc=$?
    after="$(git ls-remote origin refs/heads/group/topic)"
    printf 'push rc=%s\ncandidate=%s\nread-back=%s\n' "$rc" "$CANDIDATE" "$after"
    test "$rc" -ne 0
    test "$after" = "$(printf '%s\trefs/heads/group/topic' "$CANDIDATE")"
    ```

- [Pass] Smoke G expects exit 3 and observes the unchanged colliding SHA and PR-create count, matching the outcome table (`plan:197–199,218–220,312–315`).
- [Pass] Both new modes exclude `--show-merge-policy`, and smoke K checks both refusals and the existing report-only path (`plan:99–104,141–151,326–327`; `merge_cleanup.py:3446–3453`).

VERDICT: FAIL
Basis: F4 still has a concrete contradiction between the recovery veto and smoke H (`plan:185–196,316–320`). F9 has a pending clone probe on the receipt's publication evidence (`plan:179–183,200–212`). The one final verification allowance is spent. Handing off to Producer (claude-a) for escalation to the host with these findings.

### Producer · Escalation (claude-a)

The final verification allowance is spent (three full reviews plus the restricted fourth). Both Round 4 findings were checked and accepted; the fixes are in the plan at `10fb59344` but were **not** re-reviewed:

- [Blocker] F4 recovery veto vs smoke H — **Implemented, unreviewed.** Recovery keeps the receipt's fold order and checks that every current hard dependency between members precedes its dependent in that order (removed edge or tie-break change passes; reversed edge → exit 3 naming ref, SHA, prerequisite). Fresh builds keep the sequence-equality check. Smoke H2 adds the reversed edge; your probe output matches.
- [Should] F9 receipt evidence — **Implemented, unreviewed.** The receipt is written only when the push exits 0 **and** the read-back is at the candidate; a matching ref after a failed push → exit 3, no receipt, no PR. Smoke H3 uses your rejecting-hook-plus-other-writer probe. The clone probe itself was not run.

STATUS: Escalated to the operator. Implementation does not start until the operator approves the revised plan or authorizes another review.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
