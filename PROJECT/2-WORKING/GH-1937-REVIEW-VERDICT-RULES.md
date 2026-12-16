---
title: Review skills get a verdict rule and four surface clauses
status: Plan written; awaiting Codex plan QA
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
| Recon and plan written at base `a57b46b8f`. | Codex plan QA, then implement the five edits. |

## Observed problem

`review-pr-xyz` reviewed a stacked PR in a private WordPress plugin and returned `Approved`. Its own
**Unknowns** section listed the signed-in admin save path as never run. A later human review raised
host-theme CSS that could collapse the new iframe preview, and documentation that still referred to
a removed export button. The plugin repository is private, so this public record omits client names.

## Recon (base `a57b46b8f8413f7324b685c0a2707c74c5139e14`)

| Seam | Today | Gap |
|---|---|---|
| `skills/2-daily/review-code-xyz/SKILL.md:406` | Lists `Approved`, `Changes Requested`, `Comment` | No condition for any of them |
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

1. `review-code-xyz`, Phase 4 §2, after the Surface Checks bullets:

   > **Verdict rule.** Apply the first that matches, and settle any Unknown that source, docs or a
   > read-only request can answer before listing it:
   > - Any open `[Blocker]` → `Changes Requested`.
   > - No blocker, but an Unknown whose failure would break the core claim, lose data or break a live
   >   user path → `Comment`. Lead with "No blockers found; merge gated on:" and the exact check for each.
   > - Otherwise → `Approved`. Other Unknowns stay listed and do not gate.

2. `review-code-xyz`, Phase 2 §2 item 1, one added bullet:

   > **Harness fidelity:** when the diff runs inside a host it does not control (CMS plugin or theme,
   > iframe, browser extension) or ships untranspiled browser syntax, name what your harness left out:
   > host CSS and scripts, response headers, submit hooks, the oldest supported browser. Read the host's
   > source where available and test one hostile condition (e.g. `html, body { height: 100% }`). Check new
   > syntax against the stated support floor: breaking it is a `[Blocker]`; with no stated floor, name the
   > versions lost as a `[Should]`. A host condition you could not reproduce is an Unknown.

3. `review-code-xyz`, Phase 1, Step N+1 "Rollout Coexistence & Rollback", appended:

   > When the diff removes or renames a user-facing control, command, flag or endpoint, search the README
   > and runbooks for procedures that use it: a backup, rollback or recovery step left without a working
   > replacement is a `[Blocker]`; other stale instructions are a `[Should]`.

4. `review-pr-xyz`, Phase 0, replacing the first scope invariant:

   > - The PR should target the repo's integration branch (`development` where the repo uses one). A PR
   >   that bypasses it for `main` and is not a promotion is a `[Blocker]`.
   > - If the base is another open PR's head (`gh pr list --head <baseRefName> --state open`), list each
   >   lower PR with its head SHA and whether a review covers that SHA, and scope the verdict line to
   >   match: "this layer only; #A and #B unreviewed". Do not review the lower PRs unless asked.

5. `review-code-xyz`, Lane A table cell, appended:

   > For a changed CSS selector, global hook or filter, the callers are everything it matches, including
   > existing records that never opted in; compare one of those before and after (`[Should]` if it changes
   > unannounced).

Also correct the report template's example anchor at `:432` from `:199` to `:200`, the line that holds
the rule it cites.

## Acceptance and verification

| Check | What it proves | Red control |
|---|---|---|
| Replay the original PR at its original head `53b7ec1`, by a fresh agent that sees neither the first review nor the human one | The candidate text changes the outcome on the real case | The posted review at the same head, under the old text, said `Approved` |
| Control replay on an ordinary PR with no consequential Unknown | The rule does not turn every review into `Comment` | Same rule, opposite expected result |
| `test/gh778-review-code-skill.sh` in a disposable full clone | Pinned strings and anchors survive | Existing suite, unchanged |
| `utils/pdda/pdda.sh run` | Doc contract holds | Existing gate |

The expected replay verdict is `Comment`. Record whatever it returns. `Changes Requested` also meets
the issue's acceptance but must be reported as a difference from the expectation; `Approved` fails the
change. The two replays are single runs of a live model: evidence about these cases, not a rate.
Neither replay posts to GitHub.

## Steps

1. Codex plan QA → expect Approved before any skill edit.
2. Admit the row, book the attempt, apply the edits → expect two skill files changed.
3. Run the suite, both replays and the doc gate → expect the table above; receipts under `TESTS-RESULTS/2026-12-16+GH-1937/`.
4. Codex final QA → expect Approved on the exact revision.
5. Qualify and push from a disposable full clone, open the PR to `development` → expect base, head and scope verified.

## Rating

`rated 70/65/50/92`, 2026-12-16. Severity 65: a wrong approval can pass a live-site defect, with no
observed data loss. Priority 70: the skill is shared across repos and the operator asked for it now.
Appeal 50: neutral. Effort 92: text in two files. Recurrence, 2026-12-03 to 12-16 against 11-19 to
12-02: #1787, #1788, #1874 and #1924 are review-skill gaps in the recent window; this exact class has one
observed incident. Earlier-window coverage is partial, so the trend is unknown.

## Lessons Learned

Pending the replay result.
