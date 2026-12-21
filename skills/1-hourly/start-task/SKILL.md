---
name: start-task
description: >-
  Start one task or a batch of GitHub issues and carry it through fresh full clones,
  repo-governed intake, grounded recon, surgical DRY planning, Codex relay plan QA,
  execution, verification, final relay QA, and ready PRs. Use for /start-task,
  "start these issues", or requests to clone, register, execute, QA, and make a PR.
  Works across repos, and leaves a closeout comment on each tracked issue. For
  diagnosis alone use workhorse; for landing existing PRs and retiring clones use
  merge-cleanup.
---

# Start task

Own the lifecycle from the operator's request to reviewed, ready PRs. Reuse the
repository's existing execution, governance, and relay tools. Keep the canonical
plan resumable so another session can continue without reconstructing chat.

**Commensurate Complexity Mantra:** Machinery, defensive handling, and test
suites must remain strictly commensurate with the scale and role of the core code
being produced. An 80-line sync script or local utility must not become entangled
with multiple layers of complexity and enterprise-grade fail-safes unless the
operator explicitly specifies it.

Invoking this workflow to execute work authorizes its ordinary steps through
issue creation, task branches, commits, pushes, Codex QA, and opening PRs. Preserve
explicit limits such as "plan only", "hold after QA", or a different reviewer.
Discovering this skill during discussion does not authorize external writes.
Ask only for missing scope, a consequential unresolved decision, or a real blocker;
do not repeat permission questions already answered. Merge and deployment remain
separate actions unless the operator includes them. Successful PR-ready publication
authorizes automatic retirement of this workflow's task checkout and disposable helpers
through Step 9's published-PR mode or its scoped helper procedure, without waiting for merge. Preserve
anything local-only, active, depended on, or unverifiable; this is not a broad clone sweep.

---

## Skipped independent review

Use a short, neutral note in PRs, issues, receipts and handoffs: **Independent review did not run.**
Add one brief factual reason only when needed for the next action or required by the platform.
Missing review alone is not a code finding: do not assign defect severity, infer operator/setup
failure, or create/escalate a blocking issue from it. Downstream agents must not upgrade this
note into a defect. Keep approval status truthful; report actual code findings and explicit
repository gates separately.

## Recite this — verbatim, as the first thing in your first response

> **Start-Task Discipline:**
> 1. **Resolve intake & isolate in a fresh clone (Steps 1–3).** Verify the canonical remote/issue, provision a fresh full clone and task branch under the target policy, and record intake and task ratings under that repo’s governance.
> 2. **Ground in recon & draft a surgical plan (Steps 4–5).** Trace live entry points, state writes, and blast radius before proposing changes; design the leanest DRY plan that extends existing subsystems with falsifiable acceptance checks.
> 3. **Pre-implementation plan QA (Step 6).** Run a Codex relay review on the plan, adjudicate findings against ground-truth evidence, and iterate until approved before writing production code.
> 4. **Execute & deterministically verify (Step 7).** Build the reviewed scope, commit structured checkpoints, and execute all required test suites and repo gates in safe isolation, then smoke-run the change on its main path and one adjacent path.
> 5. **Final relay QA, ready PR & retire published checkouts (Steps 8–9).** Run final Codex relay QA on the completed diff and test evidence; upon approval, apply the target’s qualification policy before pushing, open the PR against its integration branch, and audit all task and disposable helper checkouts. Retire safe checkouts without waiting for merge, including on resume after hosted CI turns green, and report the checkout audit line in the handoff.
>
> **Overall Goal:** Issue implemented to spec, validated through double-relay QA (plan + final), and submitted as a verified, conflict-free PR ready for merge.

Then begin work.

---

## Target repository qualification

Choose the qualification policy once from the verified canonical target repository
in Step 1. Apply it during clone provisioning, final verification and every push.

- **XYZ Forge (`HiQS-Labs/XYZ-forge`):** In each fresh full clone, run
  `bash githooks/install.sh` and then `bash githooks/install.sh --check` before
  beginning work (GH-549). Run the check immediately before every push (GH-1576).
  A nonzero exit blocks work or push at that checkpoint until the hook is repaired
  and the check passes. Never use `--no-verify` or `XYZ_SKIP_PREPUSH` to get past it.
- **Consumer repositories:** Resolve the target's required hooks and qualification
  commands from its startup instructions and CI, including when it vendors Forge
  in `.xyz/`. Run any target-required hook setup during provisioning and follow the
  target's own pre-push policy. Run its verified qualification commands on the final
  revision and record their results. If no applicable gate is documented, ask the
  operator to decide which checks are required before proceeding. Forge's hook
  installer and attempt accounting apply only to Forge. Failed or skipped checks
  must be recorded as such, and required checks must pass before delivery.

## Workflow

1. **Resolve the request and the target repo.** Read its startup instructions
   (`ROUTER.md` where present), `AGENTS.md`, `SOP.md`, guiding principles, active
   roadmap, and relevant project docs. Resolve issue numbers against the actual
   remote; use full repo/issue URLs across repos. Inspect existing issues, PRs,
   plans, and active work before creating anything (`python3 utils/py/prior_art_recon.py --query <seam>` where available;
   add `--repo OWNER/NAME` per sibling repo). It also reports recently merged PRs and matching issues in any state.
   Reuse an existing issue and its canonical plan; never create duplicate intake for an already tracked ask.
   If it lists an `existing_fix_candidates` entry (a merged PR or an issue closed as completed) that may
   already solve the ask, stop and confirm with the user before planning: the fix may only need verifying,
   deploying or reopening. Where the scan reports a GitHub error, run the same searches by hand.
   Follow the target repo's branch and governance contracts. Missing PDDA or
   RELEASES infrastructure is not permission to install it or invent a substitute.
   Record which local equivalent applies or that the repo has none.
   Read relevant entries in `LESSONS-LEARNED.md` (when present at the repo root) whose `cue` matches the task.

2. **Group and order the work.** For multiple issues, keep a compact table in the
   canonical plan: issue URL, scope, dependencies, clone/branch, plan location,
   acceptance check, RELEASES rating/rationale pointer, current state, and PR URL
   when available. Group tightly
   related issues that change the same seam into one clone/branch/PR; separate
   independent work. Execute groups serially in dependency order unless parallel
   execution was explicitly requested. Track every issue even within a shared PR;
   map its requirements to the shared plan instead of copying the plan per issue.
   After recon and rating, order unblocked work by the existing RELEASES rank,
   subject to explicit user ordering; dependencies remain hard constraints.
   Do not silently omit failed, blocked, or deferred items.
   A dependency cycle needs a grouping/replan decision before dependent execution.
   If a prerequisite is still unmerged in a separate PR, finish that PR and mark
   its dependents blocked until it lands, then fetch and rebase their plans on the
   new base. A user-authorized stacked-PR workflow can override this; do not merge
   a prerequisite just to keep going. Continue other unblocked requested groups.

3. **Provision isolated work and register intake before implementation.** Create
   a fresh **full clone from the canonical remote**, verify origin and base SHA,
   and create the task branch under repo policy. In XYZ Forge the branch is cut
   off `origin/development`. Apply [target repository qualification](#target-repository-qualification)
   for provisioning before beginning work. Preserve the primary checkout and other sessions.
   Keep a running **Checkout Manifest** with the task plan (in durable handoff state for
   simple tasks). For a tracked plan, reference the manifest by task ID and keep its live
   entries in private handoff state outside the checkouts. Record each created or reused
   checkout's absolute path, including linked worktrees. On resume reconcile entries with
   sibling clones, Git's worktree list and any recorded external helper locations.
   Also list every task-created scratch directory outside a clone (for example
   `mktemp -d /tmp/xyz-gh<N>.*`) by absolute path, and any synthetic repro ref made in a
   `-verify`/`-gate` helper by ref name, every generated commit SHA and fixture path the moment
   it is created (GH-1729).
   **Clone and branch names are a formula, not a choice (GH-970).** Resolve the
   tracking issue first, so the number is known before anything is named:
   - Folder: `<repo-name>-gh<issue>-<very-short-desc>-<yyyy-mm-dd>`, e.g.
     `XYZ-forge-gh789-merge-cleanup-repairs-2026-10-05`. `<repo-name>` is the
     GitHub repo name with its exact case. `<very-short-desc>` is the issue's
     capture-doc slug lowercased (`GH-1234-SHOWME-COMMAND.md` → `showme-command`);
     where the repo has no capture doc, pick 2–4 lowercase kebab words once and
     record them in the task plan. The date is the machine's local date on the day
     the clone is first provisioned, and it never changes on resume.
   - A task exempt from tracked intake (no issue) uses no `gh<issue>` segment:
     `<repo-name>-<very-short-desc>-<yyyy-mm-dd>`.
   - Location: the same top-level folder as the parent repo, i.e. a sibling of
     the primary clone (`$(dirname <primary>)/<folder>`). Never `/tmp`, a
     scratchpad, another workspace root, or a linked worktree.
   - Branch: the same string with a type prefix, `<type>/<folder>`, where
     `<type>` is `feat`, `fix`, `chore` or `docs`.
   - A multi-issue group uses its primary (lowest) issue number. A disposable
     gate or verification clone for the task is `<folder>-gate` / `<folder>-verify`,
     in the same location. A helper keeps the canonical origin (clone the task clone,
     then `git remote set-url origin <origin URL>`), or Step 9 retirement preserves it (GH-1493).
     A smoke cell clone is `<folder>-smoke-<cell>`, in the same location, with the same canonical origin (GH-1840).
   - Before creating anything, list `<repo-name>-gh<issue>-*` siblings, ignoring
     `-gate`/`-verify`/`-smoke-*` helpers (never resume implementation in a helper). Exactly
     one task clone → this is a resume (below). Two or more task clones, or only
     helpers → inspect each (branch, remote branch, PR, HEAD), reconcile, and ask
     the operator if it stays ambiguous; never pick one arbitrarily. Never create a
     numbered or renamed duplicate.
   **Resume Reconciliation Protocol:** An explicit resume must locate and verify the
   existing task clone, branch, remote branch, remote PR status (`gh pr list --head <branch>`),
   and live HEAD commit rather than duplicating clones, creating redundant branches, or
   overwriting valid working state. On transport drops or reconnects, ascertain remote execution
   state before retrying mutations.
   Create any missing issue first. Follow the target's intake lifecycle. In Forge,
   capture it in `1-INBOX`, then use the rated pickup operation described below at
   selection and promote the capture before execution. Read `PROJECT/PDDA.md` and the repo's RELEASES
   documentation for actual verbs and formats. Use the existing CLI to write
   the DB, dump, and generated views; never hand-edit them or add another write
   path. Check registration by reading back the issue, doc pointer, and ledger.
   The genuinely trivial intake exemption follows the repo's policy; it does not
   remove the requirement to rate the task. Apply the rating policy below after
   recon, persist/read back each tracked task's score before plan QA or execution,
   and keep each issue separately rated even when several share a PR.

4. **Ground the plan in initial recon.** Observe the current artifact or behavior
   and identify the existing implementation before proposing changes. For code,
   trace the relevant entry point through callers/callees to state writes and
   visible outputs; inspect tests, configuration knobs, and likely affected
   consumers. Run `python3 utils/py/prior_art_recon.py --query <seam>` (where available) to inspect
   open and recently merged PRs, issues, the `releases.db` roadmap, and existing utilities (`lib/*`,
   `utils/py/*`) before authoring new utilities. Import existing helpers rather
   than reinventing them. Prefer the repo's graph tools where available, falling back
   when coverage is insufficient. Trace enough to size the change; name untraced paths
   and uncertainty rather than claiming an exhaustive audit.
   Inspect recent same-class issues and recurrence evidence for severity/priority
   ratings; distinguish actual new incidents from duplicate reports.
   Record observations, file/symbol references, base SHA, relevant probes, and
   what the findings change in the canonical project plan. For documentation-only
   work, trace the instruction/consumer path; do not manufacture runtime recon.
   Before Step 5, run [`triangulate`](../triangulate/SKILL.md) on the plan, reusing
   the recon above. Its routing (Step 0a) decides whether and which lenses apply,
   its Step 0b decides whether the mechanism needs to exist at all, and its evidence
   floor (Step 2) decides how much proof to buy. If its Step 0b rules the mechanism
   out, or its disproof kills the plan's load-bearing belief, revise the plan or stop
   before Step 5. Record its routing line or outcome in the plan (for a simple change
   with no written plan, in the task notes). Explicit `/debug-mantra` and `/ponytail`
   tags still load those skills (an installation may name the latter
   `ponytail-refined`); use debug-mantra's plan pivot when available for acceptance
   criteria. If an explicitly requested skill cannot be located, report that
   dependency instead of claiming it ran. `workhorse` is available for deeper
   diagnosis/design; invoking this lifecycle does not require its entire consult
   ladder on every routine task.

5. **Write a surgical plan for anything beyond a simple change.** A simple change
   is obvious, local, reversible, and requires no design decision or uncertain
   behavior change; a small diff alone does not qualify. Features, multi-issue
   work, schema/shared-contract edits and uncertain fixes need a written plan.
   Use the existing project plan or create the repo-governed one. Include the
   observed problem, per-issue requirements, smallest affected surface, explicit
   non-goals, dependencies, risks/rollback, bounded test scope (with explicit
   test non-scope: no speculative test frameworks, synthetic runners, or fuzzers
   outside stated acceptance criteria; test footprint must scale to implementation
   size; and where the repo forbids new tests (XYZ-forge: `AGENTS.md` *No new tests*,
   GH-831), no new suites or registry entries, with verification through existing
   suites or manual checks recorded under `TESTS-RESULTS/`), and one ordered
   implementation list with verification inline. Name the
   existing subsystem and canonical writer being extended. Keep changes surgical
   and DRY: reuse and extend the existing system, without similar subsystems,
   duplicate modules, parallel write paths, speculative abstractions, or unrelated
   refactors. Do not impose every SOLID principle as a checklist. If the existing
   design cannot carry a requirement, show the traced constraint and propose the
   smallest change to it; do not quietly build a second system. Acceptance checks
   must detect the actual failure, reject empty input where relevant, and specify
   a red control for new/changed gates. Where the repo forbids new tests
   (XYZ-forge: `AGENTS.md` *No new tests*, GH-831), witness it on an existing suite or record it as a manual check. Scale the detail to the task and obey
   repo-specific arc planning when applicable.
   - **The Preflight Bet Check (Solution-Fit):** Before committing to build, force the distinction between the requested feature and the underlying problem (invoke [`sanity-check`](../sanity-check/SKILL.md) — or `sanity-check` if installed flat — if the problem's necessity or priority is unproven):
     - *Outcome sought:* the specific user or system outcome, not merely the requested implementation.
     - *Smallest viable bet:* what will be built and explicitly what will NOT be built (non-goals).
     - *Alternatives rejected:* at least one simpler or existing alternative considered and why it was insufficient.
     - *Rollback / containment:* how the change can be cleanly reverted or contained if the assumption fails.

6. **QA the plan before implementation.** For every non-simple change, load
   `relay-xyz` and use its locator, prerequisite checks, thread protocol and
   shipped harness to run a **Codex** plan review unless the user names another
   reviewer. Commit review inputs so isolated reviewers can see them.
   **Paraphrase-first comprehension (GH-1414):** At the start of the existing
   independent plan-review turn, give the reviewer the plan without author
   conversation history. Before reading supplementary requirements or source
   files, have it write 2–5 sentences each under **What this proposes** and
   **How the existing system works, per this document**, plus a short
   **What it's not** where a consequential expectation could be mistaken.
   Ground exclusions in the plan's sections; distinguish excluded work, deferred
   work, unresolved choices and later authorization. Label inference and missing
   boundaries instead of inventing non-goals or narrowing acceptance criteria.
   Record the initial paraphrase and its input boundary in the existing relay
   receipt, then supply the requirements, source paths and recorded decisions for
   technical validation. Label the latter assessment as source-backed. A mismatch
   is a signal to investigate: adjudicate missing explanation versus reviewer error
   with evidence. This uses the existing reviewer and round budget; it adds no
   reviewer turn, approval authority or gate. Preserve original finding scope and
   severity alongside dispositions; reopen a purported fix if it recurs, while
   accepted risks or rejected findings stay settled absent materially new evidence.
   Never describe a same-context author read-through as independent review.
   Ask specific questions: Are claims grounded in the actual paths? Is any requirement missing?
   For each task, what prevents an unchanged, unfixed candidate from being reported as delivered—
   and where is the observed rejection? Distinguish admission probes from final acceptance;
   passing regression coverage alone does not establish defect detection.
   Identify the artifact or behavior each acceptance check observes and why its success
   establishes the requested outcome, rather than merely successful execution.
   Does the plan extend the existing subsystem and writer? Are blast radius,
   dependency ordering, rollback, and falsifiable checks sufficient?
   Include **Surface-triggered QA questions** matching the surfaces touched by the change:
   concurrency/locking/cache boundaries → TOCTOU interleaving across lock release and external I/O;
   deploys/IAM/sibling routes → warm-state upgrade coexistence and sibling-endpoint guard parity;
   modified or new tests, or fix deltas introducing new behavior → Test-Honesty body audit (real seam vs mocked away), historical-invariant test-inversion check, and fix-delta new-behavior named-test coverage ([`review-code-xyz` Phase 2 §4](../../2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage); flag folded coverage and any `"0 net-new tests"` outcome where no test named for that behavior turns red under mutation wherever target-repo policy permits/requires named tests, respecting GH-831);
   time- or state-derived cursors/watermarks → multi-invocation resume-key stability;
   new wrapper layers → native framework/runtime capability anti-reinvention check. Are per-task
   ratings grounded, recurrence claims supported, appeal neutral unless the user
   set it, and user overrides preserved? Give the reviewer the requirements and
   source paths, not just a summary of your design. Explicitly state the
   operational envelope in the review packet: instruct the reviewer to grade
   against the stated requirements, commensurate complexity, and the target
   repository's own stated threat model. Keep reviewer writes limited to the
   relay thread. Adjudicate findings against evidence, stated requirements, and
   repo principles via `/ponytail`. Reject unneeded machinery with a documented
   disposition (`Disposition: Rejected (Out of Scope / Ponytail)`). Record every
   disposition, revise, and re-review until Approved within the relay's configured
   cap (default three full review rounds for this workflow), with the relay protocol’s
   **Final verification allowance**: after addressing the third review, the host may automatically
   dispatch one restricted fourth review using relay-xyz’s single-review recipe. Record the consumed
   allowance, frozen candidate, outstanding findings and evidence in the same thread. This applies
   independently to plan QA and final QA; it is not a fourth general audit. Unresolved blockers
   after that fourth review,
   unavailable reviewers, containment failures or exhausted caps stop that group's
   implementation; record the exact failure and next action, and post the Step 9
   issue closeout for that group. Do not silently
   substitute a self-review or consult. A simple change may skip this stage with
   a brief reason; final QA still applies.

7. **Execute and verify the reviewed scope.**
   In XYZ Forge's deliberately migrated schema009 ledger, admit the task after
   Approved plan QA and before the first implementation write: resolve the exact
   full tracking issue URL in `roadmap list --json` to its owned row, then run
   `python3 utils/py/releases_app.py roadmap update --gid OWNED_ROW --accepted-start`.
   Registration/rating/QA are not starts. Refuse uncertain identity/native state;
   repeated admission preserves the original start. Do not install schema or
   enable connectors automatically, or impose this flag on other repositories.
   Where Forge's `gate_receipt.py attempt-start` is available, book manual implementation
   through that existing lane writer and retain its returned `XYZ_ATTEMPT_CONTEXT` through
   qualification and publication. Use the plan's separately verified maintained primary as
   `--accounting-root`, with the task clone as `--repo`, so retirement preserves accounting:
   `python3 utils/py/gate_receipt.py attempt-start --repo TASK --accounting-root PRIMARY --task GH-N-start-task --env`.
   Check the booking command's exit status and nonempty output before applying its export;
   an empty/failed command substitution must not be treated as successful booking. Pass the same context explicitly
   to disposable full qualification clones. If a parent already supplied a valid lane or
   merge-repair context, reuse/admit it instead of booking a second budget. Missing or
   exhausted accounting is a refusal, never permission to rename the task or reset history.
   Make the finish the explicit last step, run immediately after the final intended push
   succeeds (checkpoint pushes keep the reservation open; a rejected or failed push stays
   consumed): finish a standalone manual reservation with
   `gate_receipt.py attempt-finish --repo TASK --outcome completed`; a stopped failed episode
   uses `--outcome failed` and retains its consumed count. A published but unfinished row
   keeps counting against the budget (list rows: `gate_receipt.py attempt-status --task T
   --accounting-root PRIMARY`). Clear only the completed owned
   `XYZ_ATTEMPT_CONTEXT` from the caller environment before unrelated administrative work.
   Standard harnesses own their own
   reservation/completion lifecycle; do not manually finish a parent's record. Read-only
   recon and reviewer-only turns do not book build attempts. This is Forge-specific; do not
   install accounting infrastructure into another repository.
   Use the current agent or the repo's
   established builder/jog/marathon workflow as appropriate. Multiple issues alone
   do not require a new marathon, queue, daemon, or parallel executor. Preserve
   existing role splits, active-marathon limits, driver locks and retry limits.
   On network drops, command timeouts, or interrupted turns during branch creation, push,
   or external mutation, ascertain remote execution state before re-dispatching.
   Complete the ordered work and update per-issue state and recon findings in the
   plan as you go. Commit coherent checkpoints to the group's branch. Revisit
   plan QA if new evidence materially changes scope, architecture, or risk.
   Apply tiered verification discipline: during iterative implementation and
   relay review loops, run ONLY the focused target test suite. Do NOT re-run full qualifying test gates between
   review rounds when tweaking text or minor points. Run the required qualification
   on the final approved revision.
   - **Consumer repositories:** Use the [target repository qualification](#target-repository-qualification)
     commands and any pre-push policy resolved for that repo.
   - **XYZ Forge:** For focused verification, use `bash test/<target-test>.sh`
     or `./validate.sh --auto`. Select the final gate from the actual changed
     paths against the integration base using the existing classifier. Include
     both sides of renames and deletions. A docs route uses `utils/pdda/pdda.sh run`.
     A script, test or DB change, and protected Markdown such as
     `WORKTREE-SAFETY.md` or `skills/*/merge-cleanup/SKILL.md`, follow the classified route.
     After final review approval (Step 8), qualify the exact approved commit.
     When the full gate is required on the first push, run `ci-local.sh --fast`,
     then push from the disposable qualification clone in Step 9 so its installed
     hook runs the full `./validate.sh` suite once (GH-1518). The hook decides
     its route at push time and can fall back to the full gate (GH-1537). On a later
     push whose final diff requires the full gate, run `./validate.sh` once on the
     approved commit in the same clone you will push from so its hook can reuse the
     exact-commit receipt (`utils/py/gate_receipt.py`).
   In XYZ Forge, use a **separate disposable full clone** whenever a direct gate or
   a push will run mutation-heavy suites. Record gate, verify and smoke clones in the Checkout Manifest.
   For each smoke cell also record its base commit, its `TESTS-RESULTS/` receipt directory, its
   placeholder substitutions (private values stay in handoff state), and a typed **receipt map**
   pairing each output the run leaves in the cell with the receipt file that holds it: `snapshot`
   (a full copy of a file's working bytes) or `patch` (a local commit's
   `git show --format= --binary --no-textconv --no-ext-diff <commit>` output). For example: relay
   file → `relay-after.md` (snapshot), turn commit → `turn.diff` (patch). Step 9 uses it (GH-1840). Build synthetic repro commits in a
   throwaway repo that the probe script creates and tears down in its own `EXIT` trap on a
   canonicalized, non-empty path (`WORKTREE-SAFETY.md` §3), not on a helper clone's tracked branch,
   and commit the command, output and verdict as the durable evidence under `TESTS-RESULTS/`
   (GH-1729). Verify HEAD, `core.bare`, remotes and
   local `user.email` before and after the run. Drift invalidates its evidence. Retain required
   provenance with the PR. Failed/skipped checks remain failed/skipped; fix within
   scope or mark the group blocked. Do not pass dependents on a failing prerequisite.
   **Smoke the change before final QA (GH-1088).** Suites prove nothing regressed;
   they rarely drive the new behaviour the way an operator will. Run the changed
   entry point once on its **main path** and once on **one adjacent real-world path**:
   the nearest variation an operator will actually hit (a resume, a rerun, a second
   invocation, empty or already-done input). Record the commands, observed output and
   verdict as a manual check under `TESTS-RESULTS/<date>+GH-<n>/` with provenance; this
   adds no suite or test (GH-831). Mutating runs use a disposable full clone, as above.
   When changing shared provisioning or qualification instructions, use Forge and
   one representative consumer as the two smoke paths (GH-1594). Walk the changed
   instructions from target identification through the push decision in fresh full
   clones. Check that an unwired Forge clone is refused and a consumer without Forge
   hooks reaches its own qualification commands. Exercise those commands and retain
   the receipts. For other documentation-only work, read the changed instruction
   once from its consumer's entry point, or skip with a one-line reason. A smoke failure is a defect to fix (or
   a blocker to record) before final QA. The receipt is evidence for the reviewer; it
   never replaces or counts as the independent review (step 6). GH-1064's resume and
   rerun defects (#1074, #1084) passed suites and an approved review; one run past the
   happy path would have shown them.

8. **Run final Codex relay QA and resolve findings.** Use `relay-xyz` on the
   committed implementation, plan, per-issue acceptance map, and test evidence,
   including the step 7 smoke receipt.
   Frame the final review packet with the same commensurate operational envelope
   so verification checks actual acceptance criteria rather than demanding
   speculative layers of complexity. Ask whether each issue is satisfied, its
   persisted rating matches its latest evidence and user overrides, actual codepaths
   match the plan, a duplicate subsystem or writer slipped in, and checks
   substantiate the claims. In a repo that forbids new tests (XYZ-forge: `AGENTS.md` *No new tests*, GH-831),
   a new test file or registry entry in the diff is a finding. A textual review does not replace deterministic tests.
   Keep author and reviewer roles separate, adjudicate each finding against stated
   requirements (rejecting speculative scope creep with `/ponytail`), read any Form 2
   reviewer `Clone probe:` before running it (refuse any probe that reaches the
   network, credentials, or paths outside the disposable clone and record the refusal
   as `[Unverified — clone probe failed/unavailable]`), then execute safe probes in a
   disposable full clone listed in the Checkout Manifest (recording either a fix with before/after probe output,
   `Declined — falsified by clone probe: <cmd → exit + output>`, or keeping the
   finding OPEN as `[Unverified — clone probe failed/unavailable]` and blocking
   `STATUS: Approved` until re-run cleanly or escalated/parked when the probe errors,
   is refused, or the runtime is unavailable), apply
   surgical fixes and rerun affected focused checks and review within the bounded
   loop. Use three full review rounds plus at most the canonical relay **Final verification
   allowance** described in Step 6. The fourth review verifies dispositions, directly fix-induced
   regressions, and policy-appropriate named-test/red-control coverage for new behavior added by the
   fix per [`review-code-xyz` Phase 2 §4](../../2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage) and [`relay/SKILL.md`](../relay/SKILL.md#final-verification-allowance); serious newly noticed defects still block approval. It cannot trigger a fifth review,
   another repair/review cycle, a consult fallback, or a new thread/token to reset the budget.
   Failed reviews and explicit escalations stop rather than qualifying for this allowance.
   Prevent review thrashing; do not extend cycles for speculative edge cases. Require Approved and passing applicable gates for the final artifact
   revision. Changes after approval must receive appropriate fresh verification/review;
   do not reuse stale approval for a changed implementation. Classify single-review exits using
   relay-xyz's per-invocation stop receipt: exit 5 with `review-handback` and a substantive verdict
   is a completed changes-requested review, eligible within the first three rounds. It is never
   approval, and a fourth nonapproval still escalates and stops. Provider/dispatch errors (including
   exit 5 with `provider-quota` or `turn-error`), empty output, missing verdicts and other nonzero
   failures stop the group even if a transcript sounds positive. Preserve a resumable blocked state when review cannot complete,
   and continue independent groups.

9. **Open or update the ready PR and hand off.** Inspect the final diff for scope
   and accidental files. After final review approval, apply
   [target repository qualification](#target-repository-qualification) before pushing.
   For every Forge push, use a separate disposable full clone with the exact
   approved commit, verified canonical origin and the same attempt context. This
   keeps a full-gate fallback isolated even when the final diff routes to docs.
   Record the push clone and any later CI-remediation checkout in the Checkout Manifest.
   Install the hook there during provisioning and check it immediately before
   pushing. Compare clone identity before and after the hook runs as in Step 7.
   After required gates pass, open the ready PR against the target's integration
   branch (`development` in XYZ Forge). Reuse
   an existing PR for the branch. If a network interruption occurs during PR creation,
   query `gh pr list --head <branch>` to verify whether the PR was registered before
   re-executing. Include the problem/result, issue mapping,
   relevant validation and relay evidence, dependencies and remaining limitations.
   When the target's review-routing or Slow Path policy gates on a per-issue rating (for example
   PDDA frontmatter `risk` / `ratings_provisional`), read each tracked issue's value from the one
   place that policy names, never a copy (in a PDDA repo that is the plan doc's frontmatter, not
   `releases.db`), and state it in the PR body. When it is missing or provisional, name the route
   the policy assigns (for example its Human-Mandatory Floor) so the author can rate the plan doc
   before review (GH-1954). This writes no rating and changes no routing; with no such policy, skip it.
   For each tracked issue, write `Closes #N` only when the issue map shows it fully delivered
   and either proof holds: the Step 8 final review's Approved verdict, from a reviewer chosen
   and recorded as [merge-cleanup](../../2-daily/merge-cleanup/SKILL.md) Step 5 requires of an
   independent reviewer (a same-model orchestrator comment never counts), states the PR covers
   the whole of #N, or #N has a nonempty `## Acceptance` checklist with every item checked (an
   empty or missing list is not proof); for an issue HiQS-Labs/XYZ-forge#1328 P5 names, both
   also require that P5's own condition, read as written in #1328 (its order and per-issue
   conditions included), is met (#1328 G4/P5/C1); GitHub acts on the keyword only when the PR merges into the
   default branch, so it closes nothing early. Otherwise write `Refs #N` plus one line on what
   stays open and where, never "does not close #N" (GitHub still closes on it; write
   "leaves #N open"). In every form `#N` is the issue's identity from the issue map
   (`OWNER/REPO#N` for an issue in another repository), and the closeout comment records
   which form each issue used.
   Query the emitted PR to verify its base, head SHA, scope and readiness; verify
   hosted checks for that SHA when required by the repo. A configured workflow is
   not a completed run. A blocked group may have a clearly labelled draft when
   authorized, but cannot be reported ready. Keep issue/doc/ledger state truthful:
   "PR ready; awaiting merge" is not "shipped" or "completed" when governance
   requires landing first. Do not close issues or run post-merge reconciliation
   prematurely. Before handoff, read the task doc's own `## Lessons Learned`
   section (if present) as the candidate lesson, apply the `LESSONS-LEARNED.md`
   writer rules below, and either append one structured entry (`## <short title>`
   with `- **cue**:`, `- **lesson**:`, `- **evidence**:`, `- **confidence**:`,
   `- **area**:` [`relay | marathon | pdda | gate | skills | releases`],
   `- **source**:`, `- **date**:`, and optional `- **superseded-by**:`) to
   `LESSONS-LEARNED.md` in the PR or explicitly state `NO_ENTRY` in the handoff:
   - **Admission:** refuse an entry whose `cue`, `lesson` or `evidence` is empty. Adoption or a merge alone is not evidence. Writing `NO_ENTRY` is a valid outcome.
   - **Edit verdicts:** before drafting, write one row per changed component: `helped` / `hurt` / `no observed effect` / `confounded`. Use `confounded` when several things changed at once or a single run is the only support. A lesson resting only on `confounded` rows is refused.
   - **Public evidence:** use repo-relative paths to committed `TESTS-RESULTS/` receipts, stable IDs, or public issue/PR/commit links. Never paste DB narratives, transcripts, credentials, hostnames or absolute paths.
   - **ATE/fuzz evidence (Phase 6a):** it counts only after semantic replay, and the cited record must show the predicate and the clean/failing controls. A raw cluster, or a replay matched only by digest or exit code, is `confounded`.
   Report each issue/group's PR or blocker and QA/gate result.
   **Checkout Retirement Audit (every exit).** Reconcile every manifest path before final
   handoff and before posting the final closeout comment. On any early exit (for example, existing fix
   confirmed in Step 1, blocked plan QA, draft PR or operator pivot), retire verified-clean
   disposable helpers (manifest smoke cells only under the smoke-cell rule below) and preserve WIP with the reason and next resume or retirement action.
   For a ready PR, defer retirement only while hosted checks run or fixes are in flight.
   Record `Checkouts preserved: <paths> (awaiting hosted CI)` in the interim handoff and name the next action. If checks finish red and repair stops, audit as blocked.
   On PR-watch or resume, including after a later CI-fix push, verify green checks on the
   current PR head, then re-enter retirement below and update the closeout comment before final handback.
   **Close the loop on each tracked issue** with one comment, using the procedure in
   [`todo-list` §4](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/todo-list/SKILL.md#4-close-the-loop-on-github)
   (`skills/2-daily/todo-list/SKILL.md` here) with marker `<!-- start-task closeout: <branch> -->`:
   PR and head SHA, plan/final QA verdicts, gate and smoke results, plan decisions and why,
   what stays open. The next step is "awaiting merge" only for a verified ready PR. A group
   that stops earlier (plan QA unresolved, gate blocked, deferred) posts at that stop with
   its actual blocker and resume action. Never close or relabel here. Put the comment URL
   (or `unposted`) in the handoff. Both the marked comment and final operator handoff must
   include the audit result: `Checkouts retired: <paths>` and/or
   `Checkouts preserved: <path> (<exact reason + next action>)` for every manifest entry.
   Use unique checkout folder names or task-relative labels in GitHub comments and absolute
   paths only in the private handoff. If no checkout was created or reused, write `NONE_CREATED`; like `NO_ENTRY`, this result is mandatory.

   **Retire the recorded checkouts (GH-1059):**
   - Retain required plans, code, review receipts and verification evidence in the PR;
     push every intended local checkpoint and verify the exact live PR/branch head.
     A published draft, failed/skipped required gate, or unfinished review is not PR-ready.
   - Limit retirement to task-owned checkouts in the manifest.
     Resolve the protected primary separately as an absolute path; never infer it from a disposable clone.
     Preserve remaining local-only evidence, stashes, unrelated refs, peer claims/processes,
     dependent worktrees and unknown safety state, except a manifest smoke cell the operator
     approves under the smoke-cell rule below. Do not sweep other task folders.
   - Release only this workflow's completed claims and stop its own finished processes.
     Leave peer sessions untouched. Change the execution directory to the maintained
     primary or another directory outside every retiring checkout.
   - Set `$CLEANUP_DRIVER` to the first driver outside the retiring checkouts whose help lists `--retire-published-pr`.
     Check in order: the current Forge repo's `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`;
     then `merge-cleanup/scripts/merge_cleanup.py` under `~/.claude/skills/`, `~/.codex/skills/`,
     `~/.gemini/config/skills/` then the skills-army-hq Deployed Skills collection; then the same
     repo-relative script in the maintained local XYZ-forge primary clone. Preview
     the command below, repeating `--checkout` for exact task-owned helper paths, then
     add `--execute` for candidates the fresh inspection can retire. The mode proves
     live canonical origin/PR/head publication and reuses existing safety/removal paths;
     it neither merges PRs nor writes the primary working tree or governance.

     ```bash
     python3 "$CLEANUP_DRIVER" --primary "$PRIMARY_REPO" \
       --retire-published-pr "$PR_NUMBER" --checkout "$TASK_CHECKOUT"
     # Apply the same exact scope with --execute; the driver re-inspects before removal.
     ```

     Add `--integration-branch <branch>` when the target's integration branch is not `development`.

   - **Manifest smoke cells (GH-1840).** Never pass a manifest smoke cell to the `--execute`
     batch, the early-exit retirement or the out-of-scope fallback below. Give it a driver
     **preview only**, then this rule; it is an operator decision on a valued clone
     (`WORKTREE-SAFETY.md`, "Safety model"). Every kept cell goes in the closeout with its receipt path and
     the exact reason. The GitHub comment uses the task-relative cell label with labels and counts
     only; the exact path, comparison, content identities, approval and Trash path go in the
     private handoff. Any failed command, unexpected output or doubt below keeps the cell.
     1. **Live head, every pass.** `gh pr view <N> --json state,isDraft,isCrossRepository,headRefName,headRefOid`
        shows an open, non-draft, same-origin PR, and `git ls-remote <canonical origin> refs/heads/<headRefName>`
        prints the same full SHA `H`. Fetch `H` into the task clone (`git -C <task clone> fetch <canonical origin> <H>`;
        `git -C <task clone> cat-file -e <H>^{commit}`). Read receipts only as `git -C <task clone> show <H>:<receipt path>`.
        A failure keeps every smoke cell.
     2. **Preview.** The single-cell preview prints exactly one scan row and exits 1 (deliberate
        preserve) or 0 (`SAFE_REMOVE_CLONE`). A `PRESERVED <path>:` admission line, a missing or extra
        row, or another exit is binding. The disposition must be `SAFE_REMOVE_CLONE`, `PRESERVE_DIRTY`
        or `PRESERVE_UNPUSHED`, and "Refs to preserve" must be a number: `unknown` means the cell's
        own provenance query failed, which a dirty verdict masks. `1 (incomplete proof)` is accepted
        only when the ref inventory (step 5) shows the checked-out branch as the cell's only local
        ref outside `refs/remotes/` and origin-advertised tags: the unfinished landing search then
        concerns that branch alone, and step 6 shows each of its commits. Any other count with
        `(incomplete proof)` is binding.
     3. **Read-only.** Run every Git command against the cell as
        `GIT_OPTIONAL_LOCKS=0 git -c core.fsmonitor=false -C <cell> ...`; never fetch in, write objects
        to, or refresh the index of the cell. Patches always use `--no-textconv --no-ext-diff`.
     4. **Hidden state** (binding on failure): `.git` is a directory; `worktree list --porcelain`
        lists only the cell; `stash list` is empty; every status entry is a regular file.
     5. **Ref inventory.** List every `for-each-ref --format='%(refname) %(objectname) %(objecttype)' refs/`
        line, plus a detached `HEAD`. Related refs are only: the checked-out branch;
        `refs/remotes/origin/<X>` when `git -C <task clone> ls-remote --refs <canonical origin> refs/heads/<X>`
        advertises `R`, `R` and the ref's object are in the task clone, and
        `git -C <task clone> merge-base --is-ancestor <object> <R>` exits 0 (`origin/HEAD` is checked as
        its target); a tag whose exact name and unpeeled object ID origin advertises
        (`ls-remote --refs --tags`). Any other ref (unadvertised tag even at `<base>`, `refs/notes/*`,
        another branch, `refs/stash`, anything else) keeps the cell, with the ref named.
     6. **Comparison** (decision support, not proof). Show `H`;
        `status --porcelain=v2 --untracked-files=all --ignored`, every entry; every commit in
        `log --format='%H %s' HEAD --not <base>`. A local-only merge commit
        (`rev-list --merges HEAD --not <base>` non-empty) is binding. For each item: a `snapshot`
        is compared with the working bytes, and a differing staged blob (`show :<path>`) is reported
        separately; a `patch` is compared with `show --format= --binary --no-textconv --no-ext-diff <commit>`.
        Compare byte-for-byte after applying only the recorded placeholder substitutions to the cell
        side. Labels: `identical`, `differs`, `differs (mode)` (working mode differs from index or
        `HEAD`, per the v2 `mH`/`mI`/`mW` fields), `missing at H` (`git -C <task clone> cat-file -e <H>:<path>`
        exits non-zero with no other error), `not in receipt` (no map entry). Summarise nothing away.
     7. **Approval record.** For every item shown, record its identity: a working or untracked
        file's `hash-object --no-filters -- <path>` (no `-w`) plus working mode (`100644`/`100755`);
        a staged entry's `ls-files -s -- <path>` mode and blob; a commit's full SHA; each ref's name
        and object ID. With `H` and the disposition, this is the approval record.
     8. **Per-cell yes.** Show the comparison and the exact path; ask yes or no for that cell.
        Silence, a general approval or an earlier approval is a no: keep it as
        "kept: awaiting operator review".
     9. **Recheck, then Trash.** On yes, repeat steps 1-7 at once. Move the cell to recoverable Trash
        only when the disposition, `H`, the items, their labels and every identity equal the approval
        record, the CWD is outside the cell, and the path matches the manifest. Any change keeps the
        cell and re-presents the refreshed comparison for a new answer.

   - For a disposable helper outside the published-PR mode's scope (another repo's smoke
     clone or a probe/repro outside `primary_safe_roots`), independently
     verify ownership, CWD outside it, no live processes, a clean tree (including untracked
     files), and no unique or unpushed commits on HEAD or local refs against its canonical
     remote. Check for stashes, local evidence, peer claims, driver locks and dependent
     worktrees. Preserve linked worktrees with ignored files. Only after verifying all
     checks and the exact task-owned path, move a full clone to recoverable Trash or run
     plain `git worktree remove` for a linked worktree. Preserve on any uncertainty;
     a driver safety refusal is binding, except `PRESERVE_DIRTY`/`PRESERVE_UNPUSHED` on a
     manifest smoke cell the operator approves under the smoke-cell rule.
   - **Scratch directories and verified-synthetic repro refs (GH-1729).** Audit every manifest
     scratch directory in the same pass. Move one to recoverable Trash only when its exact recorded
     path resolves (no symlink alias) to an absolute directory under the task's scratch root that
     matches its manifest entry, is not the current directory or an ancestor of it, has no live
     process, and `find <dir> -name .git -print -quit` exits 0 and prints nothing. A nonzero `find`
     exit or any printed path means a checkout may be inside: leave the directory in place until that
     checkout has passed its own audit. Otherwise preserve it with the reason. A `-verify`/`-gate`
     helper that the preview preserves as `PRESERVE_UNPUSHED` solely for a synthetic repro ref is
     cleared only when all of these hold: the helper has no linked worktree and no other worktree has
     the ref checked out (`git worktree list --porcelain` shows only the helper itself); the ref and
     its SHA are in the manifest and unchanged; `git rev-list <PR head SHA>..<ref>` lists exactly the
     manifest-recorded generated commits and nothing else, and they touch only the recorded fixture
     paths; and the evidence they produced is committed under `TESTS-RESULTS/` at the live PR head
     verified on canonical origin. Check all of that before changing any state. Then, only if the
     helper's own HEAD is on the ref, run `git switch --detach --no-overwrite-ignore <PR head SHA>`;
     if that fails, stop and preserve with the reason, leaving ref and files untouched. Remove only
     that ref by compare-and-delete (`git update-ref -d refs/heads/<ref> <recorded SHA>`, never
     `git branch -D`), record ref and SHA in the audit, and re-run the preview so the driver's fresh
     inspection decides. Any other unpushed commit, a mismatch or doubt preserves the helper with
     the exact reason; real unpushed work is never discarded.
   - Full clones go to recoverable Trash; linked worktrees use native `git worktree remove`
     (which updates the parent's worktree metadata). Report the actual retired paths
     or the exact preservation reason and next action. An older driver, failed query,
     live session or local-only evidence means preserve (except a manifest smoke cell the operator
     approves under the smoke-cell rule); never fall back to a manual
     recursive remover, force flag or a fabricated safe disposition. Retrying later
     must repeat live publication and safety checks. Merge/reconciliation remain a
     separate handoff when requested; a missing local clone does not mean shipped.

## Task rating policy

Rate **every task**, using the existing XYZ RELEASES vocabulary and writer (the RELEASES ledger is the
Product Release System, PRS; [definition](https://github.com/HiQS-Labs/XYZ-forge/blob/development/HOW-TO-USE.md#glossary--the-five-terms-youll-hit-first)). The
canonical schema is four integer axes, **1–100**: `pri/sev/appeal/effort`, stored as
`rated N/N/N/N`. It is not a three-level scale. "Impact" describes the consequences
and reach used to assess severity and priority; do not invent an impact column or
another scoring subsystem. The fourth field is required by the existing schema.

| Axis | Assessment policy |
|---|---|
| Severity (`sev`) | Judge observed or credibly supported potential consequences, including data/work lost, affected users and recovery difficulty. Crashes, data corruption/loss, and work-blocking defects belong in the high band (80–100); do not average away a serious consequence because reports are rare. Within that band, distinguish a recoverable crash from irreversible corruption. Raise the assessment for a recurring same-class defect or rising incident rate; do not infer a shared root cause merely from similar labels. |
| Priority (`pri`) | Weight urgency strongly toward severity, consequence/reach, recurrence and blocked work, then incorporate the user's stated urgency, deadlines and ordering. Explain departures from severity-led ordering. Keep observed severity honest even when the user schedules something else first. This is LLM assessment of the existing priority axis, not a new ranking formula. |
| Appeal (`appeal`) | Use **50 (neutral)** unless the user explicitly supplies a score or desirability preference. Preserve a prior explicit user value on resume; if translating a qualitative preference into a number, label that interpretation. Do not infer appeal from bug severity, frequency, developer enthusiasm or apparent popularity. |
| Effort/cheapness (`effort`) | Retain an evidence-supported existing value or estimate delivery ease from recon. Higher means cheaper/easier, not more work: 100 is a quick win and 1 a multi-week architectural rewrite. Never copy a PDDA effort value into this axis. |

For recurrence, inspect a stated recent window (default: last 14 days versus the
preceding 14 days) in the target repo's issues, reopenings, relevant comments and
available incident/test evidence. Count distinct incidents where possible; one
incident cross-posted repeatedly is not growing velocity. Record the windows,
counts or concrete examples, links, and limits of coverage. Missing history means
**unknown trend**, not zero incidents and not a reason to downgrade a known crash
or corruption. A repeated bug class is a signal to assess, not a made-up numeric
multiplier. Reassess when new evidence or user input materially changes the task.

Keep a short dated rationale with each task's canonical plan/issue: the four
scores, consequence/impact, recurrence evidence, uncertainty and user overrides.
A displayed copy is a read-back of the DB, never a competing editable ranking.
A simple task exempt from tracked intake still gets its rating and rationale in
the task report. Repos without RELEASES use their existing task record; do not
install the ledger merely to score work.

In XYZ Forge, read `RELEASES-DB-FAQS.md` → "Roadmap Rating Vocabulary & Grammar"
and the current CLI help before writing. Under GH-1340 / GH-1345 decision 6, the row is created
at pickup/selection: use `python3 utils/py/releases_app.py roadmap pickup --issue-num N [--rated P/S/A/E]`
(creates the row if absent, validates real rating per Task 11, or reuses an existing row idempotently
preserving any prior operator `ovr`). If re-scoring an already rated row, use
`python3 utils/py/releases_app.py roadmap rate --issue-num N --rated P/S/A/E` (substitute actual values);
`--dry-run` previews it. Read the existing rating and its provenance first. Re-scoring uses `--force`
only deliberately with a recorded reason, never as an automatic response to an "already rated" refusal.
Preserve explicit user appeal/priority choices and any existing operator `ovr`; when re-scoring, pass
the retained `--ovr` explicitly because omitting it replaces it with no override. New rank overrides
are the user's choice, not an LLM shortcut. The existing rank is the four-axis sum unless operator `ovr`
replaces it; do not change that algorithm or distort cheapness/appeal to manufacture urgency.
Regenerate the repo's required views and read back the rating and rationale.
Use one addressable issue row per tracked task; do not hide a batch behind one
aggregate score. A legacy grouped row requires deliberate per-issue intake
reconciliation through existing CLI verbs before it can satisfy that requirement.

The legacy `cx/risk/eff` ranking vocabulary must not coexist with `rated` on a
ledger row. RELEASES owns task ranking; retain separately required PDDA planning
metadata (such as phases or change risk) without treating it as another ranking
system. A legacy-vocabulary refusal calls for the repo's supported conversion,
not raw SQL, guessed field mappings, or silently deleting governance metadata.

## Global installation

Maintain this skill in the XYZ Forge repository's `skills/1-hourly/start-task/` directory.
When installation is requested, symlink app discovery entries to that directory
in the **maintained primary clone**, or use `skills-army-hq` to copy it into the user's
durable Deployed Skills collection and symlink that copy. Never link discovery to a temporary review/task checkout.
Resolve the location on the current machine; do not embed an operator-specific path.

| Consumer | Global skill entry |
|---|---|
| Codex | `~/.codex/skills/start-task`; shared discovery also uses `~/.agents/skills/start-task` |
| Claude Code | `~/.claude/skills/start-task` |
| Agy | `~/.gemini/antigravity/skills/start-task`; also `~/.gemini/antigravity-cli/skills/start-task` when that CLI installation is present |
| ZCode | `~/.zcode/skills/start-task` |

Verify the current app installation supports its path. Preserve any existing
nonmatching directory or symlink; do not force-overwrite it. An already correct
link is a no-op. Read `SKILL.md` through each link and verify its resolved target
and content against the maintained source. Report filesystem deployment separately
from whether a running app has refreshed discovery. Install only when requested;
using start-task for ordinary work does not deploy skills or change app settings.
