---
title: Review skills get a verdict rule and four surface clauses
status: Implemented and verified; final QA next
created: 2026-12-16
updated: 2026-12-16
owner: noelsaw1 (via /start-task)
gh_issue: 1937
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1937
doc_type: bugfix
branch: feat/XYZ-forge-gh1937-review-verdict-rules-2026-12-16
goal: A review that leaves a consequential check unrun cannot report Approved, and four missed surfaces are covered by clauses on existing rules.
non_goals:
  - New phases, a fourth verdict, browser matrices, CMS checklists, packaging or version checks
  - Automatic review of every PR in a stack
  - New tests, suites, gates or scripts (GH-831)
  - Merging the PR or deploying the skills to app directories
---

# GH-1937 — review verdict rules

## Status

| What was just completed | What's next |
|---|---|
| Codex plan QA Approved (fourth, restricted review); the five edits are applied; the replays returned old `Approved`, new `Comment` (twice), control `Approved`. | Final Codex QA, then the gate and PR. |

## Observed problem

`review-pr-xyz` reviewed a stacked PR in a private WordPress plugin and returned `Approved`. Its own
**Unknowns** section listed the signed-in admin save path as never run. A later human review raised
host-theme CSS that could collapse the new iframe preview, and documentation that still referred to
a removed export button. The plugin repository is private, so this public record omits client names.

## Recon (base `a57b46b8f8413f7324b685c0a2707c74c5139e14`)

| Seam | Today | Gap |
|---|---|---|
| `skills/2-daily/review-code-xyz/SKILL.md:406` | Lists `Approved`, `Changes Requested`, `Comment` | No complete selection rule (blockers at `:383-389` and early exit are covered) |
| same file `:341` | Rejects "Approved" over unverified acceptance tests | Sits in Phase 3; `review-pr-xyz` imports Phases 1, 2 and 4 only |
| same file `:206-208` | Run the feature's entry points directly | Says nothing about what the reviewer's harness leaves out |
| same file `:151` | Rollback check on formats, statuses, external contracts | Silent on removing a control a runbook depends on |
| same file `:118` | Lane A traces callers of modified functions | Selectors and global hooks reach records without a caller |
| `skills/2-daily/review-pr-xyz/SKILL.md:93` | PRs target `development`, not `main` | Wrong in repos without that branch; silent on stacked scope |

Consumers: `review-merged-xyz` reuses Phases 1, 2 and 4 but replaces the verdict with GO / NO-GO
(`:241`), so the verdict rule does not reach it. `relay`, `new-relay.sh`, `merge-cleanup` and
`start-task` link only to Phase 2 §4, whose heading and anchor stay unchanged.
`test/gh778-review-code-skill.sh` pins GH-1587 strings, all preserved.

Prior art: nothing already fixes this. #1816 (project recipes) is a separate ask. #1587, #1874 and
#1924 set the pattern used here: one canonical clause in `review-code-xyz`, inherited by reference.

Triangulate: reversible change, known instruction seam, so recon-lite plus one falsifier. The
load-bearing belief is "the missing verdict condition let the Unknown through". The replay below can
disprove it. Smallest mechanism: five clauses. Nothing else is needed.

## Preflight bet

- **Outcome:** the verdict line tells the reader when a consequential check is still owed.
- **Smallest bet:** five text edits in two files. `Comment` already exists and takes the gated case.
- **Rejected:** importing Phase 3 into `review-pr-xyz` (it edits the tree); a new
  `Conditionally Approved` verdict (duplicates `Comment`); requiring signed-in staging runs
  (many reviews cannot do them).
- **Failure mode:** too many reviews become `Comment` and the word loses meaning. The control replay
  checks this, and the gate is limited to named consequences.
- **Reversibility: Easy.** Revert one commit; no stored state.

## Exact edits

1. `review-code-xyz`, Phase 4 §2. Add an **Unknowns** line to the end of the report template
   (`**Unknowns:** <check not run, why, and whether it gates the merge>`), and after the Surface Checks
   bullets:

   > **Verdict rule** (local and PR reviews; `review-merged-xyz` keeps its GO / NO-GO). Settle any Unknown
   > that source, docs or a read-only request can answer, then apply the first match:
   > - Any open `[Blocker]` → `Changes Requested`.
   > - Required acceptance evidence is missing, or an Unknown (including an Unverifiable claim) would, if
   >   it failed, break the core claim, lose data or break a live user path → `Comment`. Right after
   >   the usual opening sentence, write "Merge gated on:" and the exact check for each.
   > - Otherwise → `Approved`. Other Unknowns stay listed and do not gate.

2. `review-code-xyz`, Phase 2 introduction, above §1, so it covers fixes and features:

   > **Harness fidelity (fixes and features).** When the changed path runs inside a host the diff does not
   > control (CMS plugin or theme, iframe, browser extension) or ships untranspiled browser syntax, name
   > the relevant conditions your harness left out, such as host CSS and scripts, response headers, submit
   > hooks or the oldest supported browser. Read the host's source where available and test one hostile
   > condition (e.g. `html, body { height: 100% }`). Breaking a stated browser support floor is a
   > `[Blocker]`; with no stated floor, name the versions known to be lost as a `[Should]`. Anything you
   > could not check is an Unknown, not a `[Pass]`.

3. `review-code-xyz`, Phase 1, Step N+1 "Rollout Coexistence & Rollback", appended to the same line:

   > When the diff removes or renames a user-facing control, command, flag or endpoint, search the README
   > and runbooks for procedures that use it: a backup, rollback or recovery step left without a working
   > replacement is a `[Blocker]`; other stale instructions are a `[Should]`.

4. `review-pr-xyz`, Phase 0, replacing the first scope invariant:

   > - The PR should target the repo's stated integration branch (`development` where the repo uses one). A
   >   PR to `main` that bypasses that branch and is not a promotion is a `[Blocker]`.
   > - If the base is another open PR's head (same repository and branch), follow each lower PR's base down
   >   to the integration branch, stopping at the first link you cannot resolve and calling the rest
   >   unknown. List each with its current head SHA and whether a review covers that SHA, and scope the
   >   verdict line to match, e.g. "this layer only; #A covered at `<sha>`, #B unreviewed". Do not review
   >   the lower PRs unless asked.

5. `review-code-xyz`, Lane A table cell, appended:

   > For a changed CSS selector, global hook or filter, the callers are everything it matches, including
   > existing records that never opted in; compare one of those before and after (`[Should]` if it changes
   > unannounced).

Also correct the report template's stale example anchor (`:432`, citing `:199`) to the final line of the
rule it names, recomputed after the edits.

## Acceptance and verification

Three fresh sessions with the same model and settings. Each gets a **frozen packet** that replaces live
GitHub intake: PR metadata, body, diff, linked issue and check state, plus a clone holding only the named
base and head. A and B get byte-identical packets. Evidence that cannot be reconstructed as of the first
review is marked so in the packet. The prompt forbids GitHub access, names the skill paths to load, and
overrides delivery: write the report to a file and post nothing.

| Run | Skill text | Target (full SHAs) | Expected |
|---|---|---|---|
| A (red) | base `a57b46b8f` | original PR, base `0a693301b1e391ef5e1dd625e1062e7c7c703fe8`, head `53b7ec1697257b89e22308db423057fa666f58ec` | Observational: whatever the old text gives |
| B | candidate | identical to A | Not `Approved`; `Comment` expected |
| C (control) | candidate | #1862, a three-line CI fix, presented as open: base `e776a235047cf3d5e0a0ac920e60fce6afbae363`, head `bdeade0948f624175ff335c3737fbb31fd824e62` | `Approved` |

C must actually return `Approved`. If it finds a real blocker or a consequential Unknown, it is
inconclusive and that acceptance item stays open; one other small PR may be tried, and both are recorded.

`provenance.jsonl` records for each run: model and settings, packet SHA-256, full base and head, the skill
paths loaded and their SHA-256 as computed inside the session, the report SHA-256, a pointer to the private
report, and the verdict line. The host compares the digests with the named revision and confirms the
planned clauses are present; a mismatch voids the run.

A `Changes Requested` in run B meets the issue's acceptance but says nothing about the Unknown branch. So
the rules also get a **controlled comparison**: apply old and new text by hand to fixed inputs, and
check that deleting the new clause removes the decision. (1) No blocker plus an unrun central save path → `Comment`; the old text names no outcome.
(2) No blocker plus an unrelated Unknown → `Approved`, Unknown listed. (3) Invalid core claim → early
`Changes Requested`. (4) Local review missing required acceptance evidence → `Comment`. (5) Confirmed break of a stated browser
floor → `[Blocker]`. (6) Removed command that was the only recovery step → `[Blocker]`; the same with a
working replacement → no recovery blocker. (7) Stack whose lower layer is covered at its current SHA →
named as covered. (8) Stack with an unresolvable link → remaining ancestry unknown, verdict limited to
the top layer. (9) Iframe bug fix reviewed on a bare page without the host stylesheet → the host condition
is checked or listed as an Unknown; a backend-only fix → the check does not fire. (10) Broadened selector
matching a record that never opted in → before/after check on that record; a selector change matching no
such record → no finding about one.

Also run `test/gh778-review-code-skill.sh` in a disposable full clone (pinned strings survive; it cannot
detect these edits, so it is regression cover only) and `utils/pdda/pdda.sh run`.

Full reports on the private PR stay in private handoff state. `TESTS-RESULTS/2026-12-16+GH-1937/` gets
sanitized receipts with digests. These are single live-model runs: evidence about these cases, not a rate.

## Steps

1. Codex plan QA → expect Approved before any skill edit.
2. Admit the row, book the attempt, apply the edits → expect two skill files changed.
3. Run the suite, the three sessions, the controlled comparison and the doc gate → expect the table above; receipts under `TESTS-RESULTS/2026-12-16+GH-1937/`.
4. Codex final QA → expect Approved on the exact revision.
5. Qualify and push from a disposable full clone, open the PR to `development` → expect base, head and scope verified.

## Rating

`rated 70/65/50/92`, 2026-12-16. Severity 65: a wrong approval can pass a live-site defect, with no
observed data loss. Priority 70: the skill is shared across repos and the operator asked for it now.
Appeal 50: neutral. Effort 92: text in two files. Recurrence, 2026-12-03 to 12-16 against 11-19 to
12-02: #1787, #1788, #1874 and #1924 are review-skill gaps in the recent window; this exact class has one
observed incident. Earlier-window coverage is partial, so the trend is unknown.

## Lessons Learned

No `LESSONS-LEARNED.md` entry (`NO_ENTRY`): the support is one or two runs per case, which the writer rules class as
confounded. Evidence is in `TESTS-RESULTS/2026-12-16+GH-1937/verification.md`.
