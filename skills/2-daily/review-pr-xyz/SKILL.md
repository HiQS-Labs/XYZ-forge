---
name: review-pr-xyz
description: >-
  Ground-truth GitHub pull request review that first confirms the PR's claims and the request
  behind it are valid (the bug is real, the issue asks for this, it has not already landed), then
  maps blast radius with /recon and tests every fix and feature with /debug-mantra. Supports
  --super for staged 4-family review and SHA-Bound Slow Path Receipts. Report-only: posts graded
  findings to the PR and renders them on-screen; never pushes, approves, merges, or removes holds.
  Trigger on /review-pr-xyz <PR#>, "review PR #N", or "review this pull request". Local diff or
  branch? Use review-code-xyz. Flat multi-model panel? Use review-xyz.
metadata:
  argument-hint: "<PR# or PR URL> [--deep | --super] [--no-docker]"
---

# /review-pr-xyz — Claim-Validated Ground-Truth PR Review

A pull request is a bundle of claims: *this bug exists*, *this change fixes it*, *the linked issue
asks for this*, *tests pass*, *no behavior change outside X*. A review that only reads the diff
checks whether the code matches the description and never asks whether the description is true.
A PR can implement its description perfectly and still be wrong to merge.

`/review-pr-xyz` checks the claims first, then reviews the code against what is actually true. It
reuses the ladder of [`review-code-xyz`](../review-code-xyz/SKILL.md) (Phase 1 recon lanes, Phase 2
ground-truth testing, Phase 4 grading and delivery) by reference. Those definitions live there
once and are not copied here.

**Which review skill:** a GitHub PR → this skill. A local diff or branch →
[`review-code-xyz`](../review-code-xyz/SKILL.md) (which also fixes reversible issues). A PR that has
already merged, or a merged batch → [`review-merged-xyz`](../review-merged-xyz/SKILL.md). A multi-model
reviewer panel → [`review-xyz`](../review-xyz/SKILL.md).

---

## Recite this — verbatim, as the first thing in your first response

> **Review-PR Discipline:**
> 1. **Ingest the PR (Phase 0).** Metadata, head SHA, diff, linked issues, CI, and a disposable full clone at the PR head.
> 2. **Validate the claims before the code (Phase 1).** List every claim the PR and its linked issue make; verify each against live ground truth — reproduce the bug on the base, read the issue, check it has not already landed. An invalid core claim ends the review early.
> 3. **Map the blast radius (Phase 2 /recon).** Run the review-code-xyz recon lanes, including Step N+1 and the DRY audit.
> 4. **Test fixes and features (Phase 3 /debug-mantra).** Run review-code-xyz's Phase 2 ground-truth tests in the disposable clone: mutate to red, negative controls, measured outputs.
> 5. **Report, never fix (Phase 4).** Grade findings with `file:line` citations, post to the PR with `--body-file`, verify the comment URL, and render the same report on-screen. Never push, approve, or merge.
>
> **Overall Goal:** A verdict on whether the PR should merge, grounded in verified claims and runnable proof, delivered without touching the author's branch.

Then begin work. Subordinate skills ([`/recon`](../../1-hourly/recon/SKILL.md),
[`/debug-mantra`](../../1-hourly/debug-mantra/SKILL.md)) are loaded for their mechanics without
their own recitals.

---

## The Ladder

```text
Phase 0: PR Intake & Isolation        ──► gh metadata, head SHA, diff, linked issues, CI; disposable full clone
                 │
                 ▼
Phase 1: Claim Validation             ──► every claim → Valid / Invalid / Unverifiable, with evidence
                 │                        invalid core claim → skip to Phase 4 (Changes Requested)
                 ▼
Phase 2: Blast Radius (/recon)        ──► review-code-xyz Phase 1: Lanes A–E + Step N+1
                 │
                 ▼
Phase 3: Ground Truth (/debug-mantra) ──► review-code-xyz Phase 2: repro → trace → mutate-to-red; features → negative controls
                 │
                 ▼
Phase 4: Graded Report (report-only)  ──► review-code-xyz Phase 4 schema + a Claim Validation section; post + render
```

---

## Phase 0: PR Intake & Isolation

```bash
# Metadata, including the exact head SHA the review is about
gh pr view <PR#> --json number,title,body,baseRefName,headRefName,headRefOid,author,state,isDraft,url

# The diff and its size
gh pr diff <PR#>
gh pr view <PR#> --json additions,deletions,changedFiles

# Linked issues: closing keywords in the body plus GH-<n> mentions in title, body and commits
gh pr view <PR#> --json closingIssuesReferences,commits

# Hosted CI state
gh pr checks <PR#>
```

**Isolation (required before running anything):** clone the repository fresh into a throwaway
directory under `$TMPDIR` and check out the PR head there (`gh pr checkout <PR#>` inside that
clone). Every reproduction, mutation and test run in Phases 1–3 happens in that clone. Never run
them in the operator's primary clone or a linked worktree (GH-564 rail), and never push from it. The
[Container Safety Rail](../review-code-xyz/SKILL.md#container-safety-rail) applies before any `docker`
command, including Phase 1 reproductions; `--no-docker` is honored first and travels with the review: into
the `review-code-xyz` engine stages and every seat packet. A `merge-cleanup` Slow Path caller that was
given it includes it in its delegation to this skill (that recipe's step 2). `merge_cleanup.py` has no
such flag; never add it to the driver command.

**Scope invariants:**
- The PR should target the repo's stated integration branch (`development` where the repo uses one). A
  PR to `main` that bypasses that branch and is not a promotion is a `[Blocker]`.
- If the base is another open PR's head (same repository and branch), follow each lower PR's base down
  to the integration branch, stopping at the first link you cannot resolve and calling the rest
  unknown. List each with its current head SHA and whether a review covers that SHA, and scope the
  verdict line to match, e.g. "this layer only; #A covered at `<sha>`, #B unreviewed". Do not review
  the lower PRs unless asked.
- Record `headRefOid`. If the head moves during the review, say so in the report and review the
  SHA you actually tested.
- A draft PR is reviewed the same way; say "draft" in the verdict line.

---

## Phase 1: Claim Validation

Extract every claim from the PR title, body, commit messages and each linked issue, then verify
each one against ground truth, not against the diff. Start from the claim the PR's value rests on
(the **core claim**).

| Claim type | Example | How to verify |
|---|---|---|
| **Defect claim** | "X crashes when Y" | Reproduce it on the **base** branch in the disposable clone ([`/debug-mantra`](../../1-hourly/debug-mantra/SKILL.md) Mantra 1). Not reproducible on base → the fix has nothing to fix. |
| **Request claim** | "Implements #123" | Read the issue itself: does it ask for this, at this scope? Check the issue's state and any later comments that changed the ask. A PR solving a different problem than its issue is Invalid. |
| **Novelty claim** | (implicit in every PR) | Check the change has not already landed: `git log origin/<base> --oneline -S '<key symbol>'`, related merged PRs (`gh pr list --state merged --search '<terms>'`), and the repo's roadmap or ledger. Already landed → duplicate. |
| **Evidence claim** | "Tests pass", "verified locally", "CI green", "QA approved", "smoke passed", "red on base" | Re-run the named suite in the clone, or read the actual check run (`gh pr checks`). A claimed run you cannot reproduce or find is Unverifiable, not Valid. For a run the PR cites by receipt, also check that the receipt supports its claim (below). |
| **Scope claim** | "Docs only", "no behavior change", "refactor" | Check the diff: does it touch runtime code, defaults, schemas, flags or error codes? Any behavior change under a no-behavior-change claim is a `[Blocker]`. |
| **Omission** (implicit in every PR) | A control, handler or behavior silently gone | Compare base and head ([review-code-xyz Step N+1](../review-code-xyz/SKILL.md#step-n1-downstream-verification)) against the PR body and linked request; name the lost entry path. An undocumented removal or reachability drop that contradicts a parity or no-behavior-change claim is a `[Blocker]`. |
| **Root-cause claim** | "The cause was Z" | Trace it ([`/debug-mantra`](../../1-hourly/debug-mantra/SKILL.md) Mantra 2). A fix at the crash site while the bad state comes from upstream is the Symptom-Fix Trap. |
| **Test-invariance / historical-invariant claim** | (implicit whenever existing tests are modified, weakened, or deleted) | Inspect every modified, weakened, or deleted test assertion in the PR diff: verify it does not silently invert a documented historical invariant without explicit issue/requirement authorization. Unjustified test inversion is Invalid and a `[Blocker]`. |
| **Fix-delta / remediation claim** | "Addressed finding X", "0 net-new tests", "0 net-new test functions" | Check whether the remediation diff introduced new behaviors beyond the original defect and whether a "0 net-new tests" claim hides assertions folded into unrelated tests; verify policy-appropriate named-test coverage and mutation-to-red in Phase 3 via [review-code-xyz Phase 2 §4](../review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage). |

Give every claim one verdict:
- **Valid**: verified firsthand, evidence cited (command + result, or `file:line`).
- **Invalid**: contradicted by evidence. Cite the evidence. `Invalid — stale` when the evidence was real
  but does not cover the claim's target revision.
- **Unverifiable**: cannot be checked here (needs credentials, hardware, production data). It goes
  under **Unknowns** in the report and is never treated as Valid.

**Does a cited receipt support its claim?** A receipt is an attestation block, a `provenance.jsonl`
line, a gate receipt or a recorded smoke. For each run the PR, its body or its plan cites, give the
claim one verdict after all three checks.

First, pin the claim's **target revision** (`<target-sha>`): for a claim about the PR head, use
`headRefOid` (Phase 0), not a movable `HEAD`; for a red-on-base claim (Defect row), use the PR's
intended base revision (the pinned SHA of `origin/<base>` at review time, or `<merge>^1` when
auditing a merged PR). A Valid red-on-base receipt establishes only that the failure reproduced on
base; it never establishes a pass on `headRefOid`. A historical claim ("Final QA approved at
`<sha>`") names its own revision and can be Valid on its own. When the PR relies on that receipt
for the head, score head coverage as a second claim against `headRefOid`.

1. *Ancestor.* `git merge-base --is-ancestor <receipt-sha> <target-sha>` exits 0. A missing SHA,
   an unknown object or a non-ancestor → **Unverifiable**, with that reason. Name a missing field
   as a Suggested Fix for the author.
2. *Freshness.* Compare the whole tree between `<receipt-sha>` and `<target-sha>`, excluding only
   `relay-system/` and (when the receipt is a relay attestation outside `relay-system/`) the relay
   file itself plus any `ESCALATION.md` or `PHASE-INTERRUPTED.md` beside it
   (`utils/py/relay_attest.py:514–522`):
   `git diff --quiet <receipt-sha> <target-sha> -- . ':(top,exclude)relay-system'`.
   Exit 0 → fresh. Exit 1 → list and read the changed paths (whether from PR commits or merged in
   from the base branch). Any change to an input the receipt read (code, tests, dependencies, the
   plan for a Plan-QA receipt, `PROJECT/PDDA.md` for a docs gate, the ledger for a releases check)
   → **`Invalid — stale`**, citing the decisive path(s). If the receipt's input scope cannot be
   determined → **Unverifiable**. A change stays fresh only if you establish that every changed
   path is outside the receipt's inputs (a record added later, a status table, a regenerated view,
   or a base-merge change proven outside the receipt's scope); name each additional excluded path
   or group with its reason. Any other git exit → **Unverifiable**, with the error. Freshness is
   necessary, not sufficient: it says nothing about flags, untracked inputs, the working tree,
   dependencies or the environment.
3. *Provenance.* Read the receipt's own fields, not its label. A usable receipt names the revision
   it ran at, its stage and scope, who ran it in which role, and the result. Where the claim depends
   on them, it also carries the command, the execution mode and the skip flags, or links evidence
   for those facts. Spellings differ (`reviewed-head`, `reviewed_head`, `candidate_sha`); map them
   by meaning.

Then the verdict. **Valid**: fresh against `<target-sha>`, and the receipt shows what the label
says. **`Invalid — stale`**: fresh failed on an input; the run was real and does not describe
`<target-sha>`. **Invalid**: the receipt or its linked evidence contradicts the label (a Plan-QA
receipt cited as Final QA; a "driven Producer" label on a turn the evidence shows was manual).
**Unverifiable**: the receipt is silent or incomplete on something the claim needs (an actor is
named without an execution mode). Report only what the sources establish. An attestation block's
`gate-run:` line records what the Reviewer declared; its `driver-gate:` line records a gate the
driver ran. Read both before saying whether a gate ran. A receipt that names a narrower scope
(`route=docs`) is judged against the coverage that route defines in `utils/ci-route.sh`.

**Early exit:** if the core claim is Invalid (the bug does not reproduce on the base, the issue asks
for something else, or the change already landed), skip Phases 2–3. Go straight to Phase 4 with
verdict `Changes Requested`, the claim evidence as `[Blocker]` findings, and a one-line note that
the code was not reviewed in depth because the premise failed. An invalid secondary claim (for
example an overstated "tests pass") does not end the review; it becomes a finding.

A stale receipt does not trigger the early exit: a stale supporting claim leaves the core premise
to be judged on its own. Continue Phases 2–3 and repeat what can be repeated. A stale Final-QA or
qualifying-gate receipt that the PR relies on for the target revision is a `[Blocker]` until
repeated or replaced.

---

## Phase 2: Blast Radius ([`/recon`](../../1-hourly/recon/SKILL.md))

Run [`review-code-xyz`](../review-code-xyz/SKILL.md) **Phase 1 — Seam & Blast Radius Recon** across
the PR's touched symbols: Lanes A–E (callers, state and data flow, contracts, failure and tests,
centralized helpers and DRY) and the Step N+1 downstream checks. Its evidence standard applies:
every caller, consumer and callee cited exists at `file:line`; anything unread goes under
**Unknowns**.

Use the Phase 1 results to focus this: a validated defect claim tells you which fail path the
recon must cover; a scope claim tells you which contracts must be unchanged.

---

## Phase 3: Ground Truth ([`/debug-mantra`](../../1-hourly/debug-mantra/SKILL.md))

Run [`review-code-xyz`](../review-code-xyz/SKILL.md) **Phase 2 — Meticulous Ground-Truth Testing**
in the disposable clone:
- **Fixes:** the repro from Phase 1 now passes at the PR head; the regression check fails when the
  fix is mutated (*a check that cannot fail is not a check*); the fix sits where the invariant
  breaks, not where it was noticed.
- **Features:** run the entry points directly; falsify the acceptance criteria (*an empty input
  passes every check*); negative controls, idempotency, and the checks the report's Surface Checks
  Triggered section records.

Mutations are experiments: make them in the disposable clone, record the result, discard them.
None of them is committed or pushed.

For state-mutating asynchronous callbacks, apply review-code-xyz Phase 2's
[callback lifetime probe](../review-code-xyz/SKILL.md#3-asynchronous-callbacks-that-mutate-state).
Carry its actual-versus-modeled execution scope into **Surface Checks Triggered** and **Unknowns**;
do not promote a handler-level reproduction into a browser-reachability claim for the reviewed head.

For fix deltas and re-reviews, apply review-code-xyz Phase 2's
[new-behavior coverage check](../review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage):
ask **"What new behavior did this fix introduce, and which named test covers it?"**, run the
policy-aware mutation-to-red check per new behavior in the disposable clone, flag folded coverage
and any `"0 net-new tests"` outcome where no test named for that behavior turns red under
mutation wherever the target repo's test policy permits or requires named tests (respecting
no-new-tests repos such as GH-831), and report results under **Surface Checks
Triggered** and **Unknowns**.

---

## Phase 4: Graded Report (report-only)

Grade with the [`review-code-xyz`](../review-code-xyz/SKILL.md) **Phase 4** categories (`[Blocker]`,
`[Should]`, `[Nit]`, `[Pass]`) and report schema, with two changes:

1. Add a **Claim Validation** section directly under the summary table:

   ```markdown
   ### 🧾 Claim Validation
   | Claim | Source | Verdict | Evidence |
   |:---|:---|:---:|:---|
   | "X crashes when Y" (core) | PR body | Valid | Reproduced on base `abc1234`: exit 1, `KeyError: 'y'` |
   | Implements #123 | PR body | Valid | #123 asks for exactly this scope |
   | "Tests pass" | PR body | Unverifiable | Suite needs a staging token; not re-run |
   | "Final QA covers the reviewed head" | PR body | Invalid — stale | Receipt `6d507781` (`reviewed-head`, `relay-system/2026-11-23/gh1587-final-qa-v2.md:162–169`); `utils/py/marathon_drive.py` changed between `6d507781` and head `9b7a90b5` |
   ```

2. Replace "Reversible Adaptations Executed" with **Suggested Fixes**: concrete, `file:line`-anchored
   changes for the author. Nothing is applied.

Header line: `**Review Mode:** Claim-Validated Ground Truth (/recon + /debug-mantra), report-only`
and `**Head reviewed:** <headRefOid>`.

**Delivery** follows [`review-code-xyz`](../review-code-xyz/SKILL.md) Phase 4 "Verdict Delivery",
posting to this PR: write the report to `temp/review-<PR#>-<YYYYMMDD-HHMM>.md` (kept out of git),
post with `gh pr comment <PR#> --body-file <file>` without asking (a comment is reversible and
pre-authorized), capture and verify the comment URL, then render the same report on-screen followed
by `Posted: <url>`. A failed post prints the report, the exact `gh` error, and `NOT POSTED: <reason>`.

---

## Super Mode: Staged PR Review and Slow Path Receipt

Invoked explicitly with `/review-pr-xyz <PR#> --super` (or delegated by
[`merge-cleanup` Slow Path AI recipe mode](../merge-cleanup/SKILL.md#slow-path-ai-recipe-mode--caller-owned-pre-landing-review--receipt-handoff)),
this mode layers PR-specific baseline/eligibility governance and SHA-bound receipt generation onto the
single canonical staged engine in
[`review-code-xyz` Super Mode](../review-code-xyz/SKILL.md#super-mode-staged-4-family-review). Stage
1–3 mechanics, 4-family independence, Model A (Focused) vs Model B (Blind), hard evidence citations,
Phase 2 §4 fix-delta coverage, panel escalation tripwires, and the
[§5 default-on DB probes and degrade rules](../review-code-xyz/SKILL.md#5-default-on-local-db-probes-stage-1-and-stage-3)
are defined there once and not copied here.

### 1. Strict Report-Only Override & Execution Order

- **Report-only always:** Even in `--super`, `review-pr-xyz` **never** edits, commits to, pushes to,
  rebases, or force-pushes the PR branch; **never** approves, requests changes via `gh pr review`, or
  merges the PR; and **never** removes `hold: slow-path` (or any other hold label). When Stage 1 or
  Stage 2 raises blocking findings, delegate remediation to the PR author and re-run Stage 3 scoped
  delta verification only after the author pushes a new head.
- **Claims first:** Always execute **Phase 0** (PR intake & disposable full-clone isolation) and
  **Phase 1** (Claim Validation) before running `--super` stages. An invalid core claim still exits
  early to Phase 4 (`Changes Requested`).

### 2. PR Baseline, Target-Repo Policy & Eligibility Gate (Fail Closed)

Check whether the target repository declares a Slow Path policy (`SOP.md` or equivalent governance
doc, plus any referenced model-pin table such as `docs/qa/slow-path-panel-models.md`):

- **Policy-backed or held PR (`hold: slow-path`, Slow Path markers, or Slow Path receipt requested):**
  1. **Missing policy fails closed:** If the PR carries `hold: slow-path` (or the caller requests Slow
     Path eligibility/receipt handoff) and the target repository declares **no** Slow Path policy,
     **stop immediately**: do not invent a policy, do not emit a `SHA-Bound Slow Path Receipt`, leave
     `hold: slow-path` intact, and escalate to a human.
  2. **Repo policy is sole authority:** Follow the target repo's policy for eligibility, Human-Mandatory
     Floor rules, pilot routing split (e.g., `PR# % 3 == 0`), pinned model families, required CI jobs,
     lint delta rules, and receipt fields.
  3. **Baseline checks at exact live head SHA `H`:** Confirm Slow Path title/hold markers (e.g.,
     `Critical:` + `hold: slow-path`), verify required CI and full-isolation checks report
     `conclusion: success` (never `skipped`) on exact live head `H`, and run the repo's formal-review
     merge-base lint delta check (e.g., Ruff `F`-rule delta against
     `git merge-base origin/<integration> "$HEAD_REF"`, using `--stdin-filename` and failing closed on
     tool exit `>= 2` or invalid JSON).
  4. **Independent eligibility re-derivation (round UP to Human-Mandatory Floor on any ambiguity):**
     - **Human-Mandatory Floor** (e.g., high/missing/provisional risk, destructive migrations, Safe
       Mode or production mutations, L0/L1 ownership surfaces, governance/CI/audit-gate files,
       standing human `CHANGES_REQUESTED`, or explicit human hold): AI panel may run as prep **only**
       if explicitly requested; leave `hold: slow-path` intact and route to required non-author human
       approval(s).
     - **Human Baseline / Control route** (e.g., `PR# % 3 != 0` under a 1/3 pilot): leave
       `hold: slow-path` intact and route to human review. Staged AI runs only as prep if requested,
       or under an operator-authorized eligible non-author procedural override per repo policy (never
       self-override, never on the Human-Mandatory Floor, never over `CHANGES_REQUESTED`, never
       waiving required CI or the Fast Path floor), which posts a SHA-bound receipt only as
       [§4](#4-sha-bound-slow-path-receipt--freshness-invariant) allows (none while a gating `Unknown`
       is unresolved) and hands off to a human for landing.
     - **Eligible AI Panel route** (e.g., `PR# % 3 == 0` outside the Human-Mandatory Floor): run
       canonical [`review-code-xyz` Super Mode](../review-code-xyz/SKILL.md#super-mode-staged-4-family-review)
       Stages 1–2 (and Stage 3 delta verification after author remediation if needed) in the
       disposable clone.
- **Standalone `--super` on an ordinary PR (no Slow Path policy AND no `hold: slow-path` / Slow Path
  receipt request):** Run Phase 0–1 Claim Validation + canonical
  [`review-code-xyz` Super Mode](../review-code-xyz/SKILL.md#super-mode-staged-4-family-review)
  Stages 1–2 report-only using 4 distinct families resolved from `~/.xyz/device_config.json`, emit the
  Phase 4 report with 4-Family Seat Attribution, state explicitly that no Slow Path policy or receipt
  routing applies, and make zero PR/label/branch mutations.
- **Author-independence check (before any human routing):** Before you name or count a human for a
  non-author approval, a Human Baseline / Control review, or a blind human calibration control,
  confirm the reviewer is not the PR's author. Compare the reviewer's GitHub login against the PR
  `author.login` and against the GitHub-linked commit authors
  (`gh pr view <PR#> --json author,commits`). A match, or a login you cannot resolve, makes that
  review a **self-review**. A self-review never satisfies a non-author or blind-control
  requirement. The report labels it as one and routes to an independent human instead (GH-1953,
  from calibration GH-1952).

### 3. PR Escalation Tripwires (Immediate Stop → Human)

Inherit all escalation tripwires from
[`review-code-xyz` Super Mode](../review-code-xyz/SKILL.md#super-mode-staged-4-family-review) plus:
- Required CI or formal-review lint delta check errors or reports `skipped`;
- Standing human `CHANGES_REQUESTED`;
- Held Slow Path PR in a repository with no declared Slow Path policy;
- Any reviewer reclassifies the PR onto the Human-Mandatory Floor.

When any tripwire fires: stop AI review immediately, keep `hold: slow-path` active, emit no receipt,
and escalate to a human.

### 4. SHA-Bound Slow Path Receipt & Freshness Invariant

When a repository Slow Path policy applies and the staged review completes cleanly at exact live head
SHA `H`:

- **Receipt gate:** never post a `SHA-Bound Slow Path Receipt`, on any route, while a gating `Unknown`
  (including an unverified DB or live check) is unresolved. It is resolved when the named check has run
  and passed on the receipt head, with its evidence in the report. Human approval keeps its routing and
  override role (§2) but is not evidence that the check ran. Marker line, `Head SHA:` line and route
  rules are unchanged.

- **Post one standardized receipt comment** at exact live head SHA `H`:
  - First line: exact text `SHA-Bound Slow Path Receipt` (an optional Markdown heading such as
    `## SHA-Bound Slow Path Receipt` is valid; **no trailing text**).
  - Exactly one line: `Head SHA: <H>` carrying the full 40-hex SHA.
  - These two lines satisfy `merge-cleanup/scripts/merge_cleanup.py`'s deterministic receipt parser.
  - Also include verifiable links/fields: head SHA `H`, route, required CI run link with
    `conclusion: success`, lint delta command/version/paths/result, participating 4-family model
    attributions proving independence, and links to Stage 1 / Stage 2 Model A & B / Stage 3 evidence
    (or human approval / valid non-author override fields per repo policy).
- **Freshness invariant:** Any new commit pushed after a receipt immediately invalidates it
  (`H2 != H`). A stale receipt cannot authorize landing; renewed verification and a fresh receipt
  covering `H2` are required.
- **Landing handoff:** Leave `hold: slow-path` on the PR and hand off to
  [`merge-cleanup` Slow Path AI recipe mode](../merge-cleanup/SKILL.md#slow-path-ai-recipe-mode--caller-owned-pre-landing-review--receipt-handoff)
  for the read-only readiness check and driver-enforced landing
  (`--prs N@H --slow-path-receipt N@H --closes <confirmed-set|none> --execute`).

---

## Operating Rules & Safety Rails

1. **Lead with the verdict.** First sentence: verdict, blocker count, and whether the core claim held.
2. **Claims before code.** Never start Phase 2 until every claim has a verdict.
3. **Report-only.** Never commit to, push to, force-push, rebase or edit the PR branch. Never
   `gh pr review --approve` or `--request-changes`, never `gh pr merge`, never remove
   `hold: slow-path` or other hold labels, never close the PR or its issues. The only writes are the
   review comment (and, when a repo Slow Path policy applies under `--super`, the `SHA-Bound Slow
   Path Receipt` comment).
4. **Disposable clone for everything that runs.** Reproductions, mutations and suites run in a
   throwaway full clone; the operator's clones are read-only to this skill (GH-564, GH-527 rails). A
   disposable probe container is local throwaway execution like the disposable clone; it adds no PR,
   branch or label write authority.
5. **Verified beats plausible.** "LGTM" without runnable evidence is not a verdict. An unverified
   claim is an Unknown.
6. **Respect repo test policy.** In a repo that forbids new tests (XYZ-forge: `AGENTS.md` *No new
   tests*, GH-831), ask for an existing suite or a recorded manual check rather than a new test
   file, and treat a new test file in the diff as a `[Should]`.
7. **The verdict ships twice.** Posted to the PR and rendered on-screen, from the same file.
