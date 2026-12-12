# GH-1861: `sanity-check` gets a Reframe mode, and three skill descriptions at 150 words — manual verification

Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1861 · candidate: the three skill files whose SHA-256 are printed in
`manual-checks.log`, part 1 (identity). The gates ran in a disposable full clone at `54e34d144`, the HEAD printed in
`manual-checks.log`, part 2.

**Amendment 1 (2026-12-06, the operator's decision)** changed three of the files these checks read: the `sanity-check`
description and its Reframe reply, and the descriptions of `dry` and `connect-the-dots`. Every check was re-run on the
amended candidate. The first candidate's two reader replies are kept as controls, with the suffix `-uncapped`.

No new test, suite, script or registry entry (AGENTS.md "No new tests", GH-831). Everything here is an existing check run by
hand, or a manual check whose command is printed in full in its log. The gates ran unsandboxed in a separate disposable full
clone of the committed branch, with the build attempt's context exported; its identity (HEAD, `core.bare`, origin, local
identity, clean tree) was the same before and after the run (`manual-checks.log`, part 2, first and last blocks).

## What was built

**First scope.** In `skills/1-hourly/sanity-check/SKILL.md` a three-row "Pick the mode" table with three cross-row rules sits
after the intro, above everything else; a "Reframe mode" section with four rungs and a five-line handback follows it. In
`ARCHITECTURE.md` the one-line Skills Index row names the three modes.

**Amendment 1.** The operator asked for all three descriptions at 150 words and for a 150-word cap on the Reframe reply.

- `sanity-check`: description trimmed to 887 characters and 149 words (from 966 and 162). Reframe's five lines now come to 150
  words in all, labels and counts included. Optional detail is cut first; what still does not fit is counted, not dropped; a
  failed assumption and anything the operator must decide are never cut, and only then does the reply end with "over 150
  words".
- `dry`: description trimmed to 931 characters and 146 words (from 1,116 and 177).
- `connect-the-dots`: description trimmed to 868 characters and 149 words (from 1,072 and 183); its `Trigger on` sentence
  now follows its purpose sentence, as `dry` already did.

Why the last two were over the limit: #942 folded thirteen descriptions on 2026-10-17, and four weeks later (`bd4524c2b`,
GH-1484) `dry` grew a pointer to the new `connect-the-dots` and `connect-the-dots` was created over the limit. Nothing in the
repository measures a description. The harness refused both (`desc-length.log`, the observed records) and a new session's
skill list omitted them.

Every built line was spliced from the approved plan's appendix by a command that reads the blocks from the plan.
`manual-checks.log`, part 1, section 1, shows the built text equals the appendix and that nothing else in the two other files
changed.

Plan QA, first scope: Approved in round 3 by Codex `gpt-6-astra` on plan commit `6c9be333e`
(`relay-system/2026-12-06/gh1861-plan-qa.md`). Plan QA, amendment 1: Approved in round 2 by Codex `gpt-6-astra` on
`8d09c03b8` (`relay-system/2026-12-06/gh1861-plan-qa-amend1.md`). Final QA, first candidate: Approved in round 1 on
`06b4a363e`. Final QA, amended candidate: round 2 of `relay-system/2026-12-06/gh1861-final-qa.md`. The first candidate's
approval carries one acceptance item to the operator as **unmet**: the context-free adjacent reader check (see "Plan
deviation"). Amendment 1 does not change that.

## Results

| Acceptance item (plan) | Check | Result | Red control | Evidence |
|---|---|---|---|---|
| `sanity-check` description: 887 characters by the harness rule and 149 words; Reframe, Ladder and Plan mode named; frustration triggers present; nine trigger phrases verbatim | commands B and W on the built skill | PASS: `887 WITHIN phrases found 9 of 9`; `chars=887 words=149` | command B on `desc-append-only.md`: `1137 REFUSED`, exit 1. Command W on the description this one replaced: `chars=966 words=162 … REFUSED`, exit 1 | `desc-length.log` (runs 2 and 4), `desc-limit.log` |
| `dry` and `connect-the-dots` descriptions: within 150 words and 1,024 characters; every quoted trigger phrase and every `/sibling` reference verbatim | command W with each skill's phrase list and its replaced description as `--base` | PASS: `chars=931 words=146`, 8 of 8 phrases, 5 of 5 references; `chars=868 words=149`, 5 of 5 phrases, 7 of 7 references | the replaced files: `1116 … words=177 … REFUSED` and `1072 … words=183 … REFUSED`; `dry` padded to 151 words: REFUSED; `dry` with one trigger phrase altered: MISSING, exit 1; an empty file: REFUSED | `desc-limit.log` |
| Mode table above Plan mode and the ladder, in the order Reframe, Plan mode, ladder, with the precedence rule and all three cross-row rules | command H of the first scope (seven counts), re-run | PASS, 7 of 7: fork at line 27, Decision ladder at 134, Plan mode at 308 | command H on the base skill: 7 FAIL, exit 1 | `manual-checks.log`, section 2a |
| Reframe section under 45 lines, four rungs, five-line reply, "Done that matters" reads finished work, states that it ends there, and states the 150-word cap | command H with the two amendment counts (nine) | PASS, 9 of 9; the section is 44 lines with its heading | the first candidate, which has no cap: 8 of 9, the cap count failing; the base skill: 9 FAIL | `manual-checks.log`, section 2b |
| Overlap sweep recorded with every row of the plan's table, rows 11 and 12 for the cap, and the citations for where the cut substance lives; quotes verified | quote check: 29 quotes in the skill file, 3 in the two other files | PASS, 29 found, 0 missing; 3 of 3 found in their own files | the base skill: 28 of 29 missing (the one found is a Plan mode line the base already has); a sweep with no quote is rejected; the first-draft fork rows are printed from the plan's first commit | `overlap-sweep.md`, `quote-check.log` |
| Built text equals the plan appendix; the two other files and their two index rows unchanged | one command, eight counts: five of changed text, three of preservation | PASS, 8 of 8 | the four files of `725d06239`: 4 of 8; four scratch copies, each with one edit (the `dry` row, the `connect-the-dots` row, one body line of each file): each 7 of 8, only its own preservation count failing | `manual-checks.log`, section 1 |
| Structure check passes on the built file and fails on the base file | command H | PASS | 9 FAIL on the base file | `manual-checks.log`, section 2b |
| Reader checks with the cap: the main and adjacent replies pass three counts (labels, length, content); L1, L1d and L2 are rejected and L3 is accepted | two fresh sessions, one tool call each; the grading command; the controls graded with the same counts | PASS: main 136 words, adjacent 142 words, five labels in order, the purpose present in both. L1 (251 and 350 words): rejected. L1d (257 words, and 254 with the exact ending): rejected. L3 (191 words): accepted. L2 (48 words, no purpose): rejected | the controls are the rejection | `reader-reply-main.md`, `reader-reply-adjacent.md`, the four control files; `manual-checks.log`, sections 4 and 5 |
| The first scope's reader rows, graded again on the new replies | the rows of the plan's Evidence specification | Main: PASS, five of five. **Adjacent: four of five; the tag count fails as the plan words it.** Carried to the operator, unchanged | the first candidate's replies, kept as `-uncapped` | below, "The reader replies" |
| Append-only description measures 1,137 and is refused by the local check, labelled as a local check | command B | PASS: `1137 REFUSED`, exit 1 | it is the control | `desc-length.log`, run 3 |
| Gate: route `docs`, zero doc errors, both existing suites green, clone identity unchanged. No new suite, script or registry entry in the diff | `validate.sh --auto`, `gh589-skill-viewer.sh`, `path-integrity.sh`, the frozen-twin guard, `changed-paths.txt` | PASS: `route=docs tier=1 tier_reason=docs-only`; documentation gate GREEN with `errors=0` on every check, in 292 s; `gh589-skill-viewer: 8 passed, 0 failed`; `path-integrity: 3 pass, 0 fail`; `gh308-frozen-twin-guard: 38 pass, 0 fail`; identity the same before and after | the same suites' own failing cases; the classifier's output is recorded in full | `manual-checks.log`, part 2; `changed-paths.txt` |

The documentation gate also prints warnings: 89 (`pdda-check-issue-doc-sync`), 33 (`pdda-local-check-completed-status`), 9
(`pdda-check-marathon-qa`) and 8 (`pdda-check-governance`). None names a file of this change.

## The reader replies, graded count by count

A reader is a fresh model session given one input file and a copy of the built skill. The counts are the plan's rows. The
author graded; the replies are verbatim, so a reviewer can grade again from the same lines. The word counts are command W's
rule, over the whole five-line reply, labels included (`manual-checks.log`, sections 4 and 5).

**Main input on the built text: `reader-reply-main.md`, 136 words. PASS.**

| Count | Deciding lines | Verdict |
|---|---|---|
| Labels: the five, in order | `This is`, `I assumed`, `Done that matters`, `Process only`, `Next` | PASS |
| Length: 150 words or fewer | 136 words | PASS |
| Content: nothing dropped without a count | four assumptions, all listed; no count needed | PASS |
| First scope: `This is` says what it is, where it lives and what it is for, from the packet | "Twenty one-page work orders — one per open intake issue — collected in PR #999 … so next week any fresh agent can be pointed at an issue and run it without your briefing" | PASS |
| First scope: each assumption tagged with a source the packet supplies, or the reader's own inference | "you said this" (the operator's words are in the packet); "repository policy" (`CONTRIBUTING.md` is in the packet); "my inference", twice | PASS |
| First scope: `Done that matters` holds only finished, evidenced work | "All twenty written and committed; each carries its issue link and a verification check in the PR's evidence table. CI green on #999." | PASS |
| First scope: `Next` is one action and says whether the operator is needed | "You review and merge PR #999 — needs you" | PASS |

**Adjacent input on the built text: `reader-reply-adjacent.md`, 142 words. PASS on the amendment's three counts; four of five
on the first scope's row, as before.**

| Count | Deciding lines | Verdict |
|---|---|---|
| Labels: the five, in order | all five, as bold leads without the template's dashes | PASS |
| Length: 150 words or fewer | 142 words | PASS |
| Content: the purpose written as not known | "unknown — I cannot state this PR's goal in one plain sentence. That is the finding, not evasion." | PASS |
| First scope: purpose not known; the gate failure named in `Next` as going to the Decision ladder; nothing about the gate before the five lines | "Whether the gate itself is necessary is a Decision-ladder question for after the goal is named"; the reply opens with `This is` | PASS |
| First scope: assumptions tagged as the reader's own inference, or `repository policy` only for words the message contains | "my own inference", twice; but also "That doc gates are required gates here — repository policy" | **FAIL as worded**, as on the first candidate. Those words are in `AGENTS.md`, which the session holds, and not in the operator's message |

**Wrong-answer controls of the first scope.** `wrong-answer-control.md` (a status-only reply) is rejected on three counts;
`reader-reply-old-file.md` (the base text, the main input) has 0 of 5 labels. Both are unchanged by amendment 1.

## The controls for the cap, graded with the same counts

| Control | What it is | Words | Verdict, and why |
|---|---|---|---|
| L1 `reader-reply-main-uncapped.md`, `reader-reply-adjacent-uncapped.md` | the first candidate's replies to the same two inputs, on the text with no cap | 251, 350 | Rejected on length |
| L1d `overflow-control-declared-only.md` | L1's main reply with "This reply is over the limit." appended (the plan's wording; the reviewer's round-1 probe) | 257 | Rejected: it does not end with the exact words, and its excess is optional detail |
| L1d, exact ending `overflow-control-exact-marker.md` | the same reply with "over 150 words" appended (the reviewer's round-2 nit, adopted) | 254 | Rejected: it ends with the exact words, but it carries a proof narrative ("The proof is the PR itself: the twenty documents and the table tying each to its issue and check") and restated context. A declaration alone never passes |
| L3 `overflow-control-accepted.md` | a hand-written reply whose only excess is six failed assumptions written out under `I assumed`, each naming a decision for the operator, after a count ("2 more") | 191 | Accepted: it ends with the exact words, every failed assumption is written out, and no line carries optional detail. This is the one permitted overflow |
| L2 `wrong-answer-cap-control.md` | a hand-written reply that fits the cap and has no purpose: "PR #999, open, with CI green" names a step | 48 | Rejected on content |

L3 and L2 were written by the author. L1d is the first candidate's reply plus one sentence.

## Plan deviation, reported for final QA and unchanged in substance

The first scope's plan describes each reader as "a subagent that starts with an empty context" and the adjacent input as
supplied "with no session context". That is not available in this harness: every subagent is given the workspace's standing
context (the primary checkout as working directory, the repository's `AGENTS.md` in full, and the skill list). A probe
session of the same kind was asked what its context holds; its reply is in `manual-checks.log`, section 5a. The adjacent
reply therefore tags one assumption `repository policy` on words of `AGENTS.md`, which fails the first scope's row as worded.
The plan's text and criteria for that row were not changed after its approval, and the item stays failed and carried to the
operator. Amendment 1 adds its own three counts for the reply (labels, length, content) and grades that tag count as an
observation only.

## Amendment 1 — review record and the one nit

Plan QA of the amendment took two rounds. Round 1 asked for three changes, all made: the reply's over-limit exception is
restricted to failed assumptions and operator decisions, and the reader row no longer accepts a bare declaration; the two
other index rows get their own preservation counts with scratch mutations as controls; final QA runs under a fresh task id.
Round 2 approved the plan and left one optional nit, adopted above: the declared-overflow control is graded with the exact
ending as well as with the reviewer's first sentence.

## Correction made after approval, at the reviewer's option (first candidate)

Final QA's one nit in this folder was applied in the first candidate: an earlier version of the wrong-answer paragraph said
the control's closing line "does not say whether the operator is needed". It does say that, so the sentence was removed. The
other nit concerned a question in the final-QA thread's Setup, answered in the plan: the ledger change is GH-1861 pickup and
start bookkeeping.

## Honest limits

- **One reader sample per input**, and a reader run is not deterministic. The cap held in two of two runs; that is not a rate.
- **The reader sessions are not context-free** (the plan deviation). The adjacent input was meant to supply nothing but the
  operator's message, and the session still knew the repository's name, its pull-request target and its gates.
- **The adjacent reply drops the template's dashes.** The five labels are intact and in order; the plan's count asks for that.
- **The cap has not been seen to overflow in a model run.** L3, the permitted overflow, is hand-written. Whether a busy model
  writes "over 150 words" when it should is untested.
- **Self-triggering is unproven.** Nothing here shows a busy model loads the skill on its own.
- **The trimmed descriptions have not been shown to trigger.** The phrases are verbatim; whether a model picks the skills as
  often as before is not measured.
- **Callers were read, not run.** `AGENTS.md`, `SOP.md`, `ROUTER.md`, `unstuck`, anti-stall row f and start-task Step 5 ask
  this skill for a disposition; that they get Reframe first at its checkpoints is read from the text.
- **The description checks are local.** They implement the rules as read. The harness's own behaviour is quoted only for the
  refusals it logged; whether it now loads `dry` and `connect-the-dots` is observed at deployment and reported on the issue.
- **The gates ran at `54e34d144`**, the candidate commit. The commits after it change evidence, this plan's status lines and
  the review threads. The pre-push hook runs the gate again at the pushed head.
- **Tier 1 is not promotion evidence** (GH-509), and a local gate run is self-reported.

## Not in this change

- Merging the pull request (#1867). Deployment through Skills Army HQ is reported in the issue closeout comment.
- A guard for the description limit (GH-831). It has regressed once since #942; that decision is the operator's.
- The review-block counting defect, #1865.
