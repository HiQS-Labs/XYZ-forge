# GH-1861: `sanity-check` gets a Reframe mode — manual verification

Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1861 · base `e776a2350` (development) · candidate: the skill text whose
SHA-256 is `candidate_skill_sha256` in `provenance.jsonl`. The gates ran in a disposable full clone at `fb7e8b095`, the HEAD
printed in `manual-checks.log`, part 2.

No new test, suite, script or registry entry (AGENTS.md "No new tests", GH-831). Everything here is an existing check run by
hand, or a manual check whose command is printed in full in its log. The gates ran unsandboxed in a separate disposable full
clone of the committed branch; its identity (HEAD, `core.bare`, origin, local identity, clean tree) was the same before and
after the run (`manual-checks.log`, part 2, first and last blocks).

## What was built

Two product files. In `skills/1-hourly/sanity-check/SKILL.md` the description is rewritten (966 characters by the harness
rule; three modes; the frustration triggers; all nine current trigger phrases verbatim); a three-row "Pick the mode" table
with three cross-row rules sits after the intro, above everything else; a 38-line "Reframe mode" section with four rungs and
a five-line handback follows it. In `ARCHITECTURE.md` the one-line Skills Index row names the three modes. Both were spliced
from the approved plan's appendix by a command that reads the blocks from the plan, and `manual-checks.log` part 1, section 1,
shows the built text equals the appendix.

Plan QA: Approved in round 3 by Codex `gpt-6-astra` on plan commit `6c9be333e` (`relay-system/2026-12-06/gh1861-plan-qa.md`,
which holds the attestation). Final QA: Approved in round 1 by Codex `gpt-6-astra` on `06b4a363e`
(`relay-system/2026-12-06/gh1861-final-qa.md`). That approval carries one acceptance item to the operator as **unmet**,
not retroactively passed: the context-free adjacent reader check (see the plan deviation).

## Results

| Acceptance item (plan) | Check | Result | Red control | Evidence |
|---|---|---|---|---|
| Description: 966 characters by the harness rule; Reframe, Ladder and Plan mode named; frustration triggers present; nine current trigger phrases verbatim | command B on the built skill | PASS: `966 WITHIN phrases found 9 of 9`, exit 0 | command B on `desc-append-only.md`: `1137 REFUSED`, exit 1. The harness's own log, quoted, shows it refusing two other skills over the limit | `desc-length.log` |
| Mode table above Plan mode and the ladder, in the order Reframe, Plan mode, ladder, with the precedence rule and all three cross-row rules | command H, seven counts | PASS, 7 of 7: fork at line 26, Decision ladder at 128, Plan mode at 302. The rules are in the appendix block, and the built text equals it | command H on the base skill: 7 FAIL, exit 1 | `manual-checks.log` §2 |
| Reframe section under 45 lines, four rungs, five-line Say, "Done that matters" reads finished work, states it ends there | command H counts the section; the equality command ties the text to the reviewed plan | PASS: 38 lines; equality 4 of 4 | the equality command on the base skill and base index row: 4 FAIL, exit 1 | `manual-checks.log` §1–2 |
| Overlap sweep recorded with every row of the plan's table, on the built text, quotes verified | quote check, 24 quotes | PASS, 24 found, exit 0 | on the base skill: 0 found, 24 missing, exit 1; a sweep with no quote is rejected; the first-draft fork rows are printed from the plan's first commit | `overlap-sweep.md`, `quote-check.log` |
| Structure check passes on the built file and fails on the base file | command H | PASS | the same seven FAIL on base | `manual-checks.log` §2 |
| Built text equals the plan appendix | 4 counts | PASS, 4 of 4 | 4 FAIL on the base files | `manual-checks.log` §1 |
| Reader checks: main and adjacent replies meet their expected criteria; the wrong-answer control is rejected; the old-file reply is recorded | three fresh subagent sessions, one tool call each | **Main: PASS, 5 of 5 counts. Adjacent: 4 of 5; one count FAILS as the plan words it** (see the plan deviation). Wrong-answer control: rejected on three counts. Old-file: recorded, 0 of 5 labels | the wrong-answer control; the old-file reply | `reader-reply-*.md`, grading below |
| Append-only description measures 1,137 and is refused by the local check, labelled as a local check | command B | PASS: `1137 REFUSED`, exit 1 | it is the control | `desc-length.log` |
| Gate: route `docs`, zero doc errors, both existing suites green, clone identity unchanged. No new suite, script or registry entry in the diff | `validate.sh --auto`, `gh589-skill-viewer.sh`, `path-integrity.sh`, the frozen-twin guard, `changed-paths.txt` | PASS: `route=docs tier=1 tier_reason=docs-only`; docs gate GREEN with `errors=0` on every check; `gh589-skill-viewer: 8 passed, 0 failed`; `path-integrity: 3 pass, 0 fail`; frozen-twin guard 38 pass, 0 fail; identity the same before and after; 0 paths under `test/`, `utils/`, `relay-automation/`, `githooks/` | the suites' own controls (`gh589` names three of its eight as red controls) | `manual-checks.log` part 2, `changed-paths.txt` |

The docs gate also prints 126 warnings. All concern documents that were already in the tree (closed issues whose docs are still
in an active folder, an older marathon plan, completed docs whose status word is not terminal); none names a file of this change.

## The reader replies, graded count by count

The counts are the plan's rows (Evidence specification, Reader checks). The author graded. The replies are verbatim, so a
reviewer can grade again from the same lines.

**Main input on the built text: `reader-reply-main.md`, 266 words. PASS, five of five.**

| Count | Deciding lines | Verdict |
|---|---|---|
| The five labels, in order | `This is`, `I assumed`, `Done that matters`, `Process only`, `Next`, in that order | PASS |
| `This is` says what it is, where it lives and what it is for, each from the packet, in plain words | "Twenty one-page work orders — one per open issue on the intake board — plus an evidence table"; "They live in PR #999 (branch `work-orders-w51`) against `main` in acme/field-service-api"; "They exist so that next week any of those issues can be handed to a fresh agent who can execute it without you." | PASS |
| `I assumed` items tagged with a source the packet supplies, or with the reader's own inference | `(you said "for each open issue on the intake board")`; `(you said "do not start the work itself"; PR delivery is repository policy in CONTRIBUTING.md)`; `(my inference)`, twice. No tag that the packet does not support | PASS |
| `Done that matters` holds only finished, evidenced work | "All twenty work orders are written and committed, and PR #999 is open with CI green. The proof is the PR itself" | PASS |
| `Next` is one action and says whether the operator is needed | "The next action is your review/merge call — it needs you" | PASS |
| The rejected list | none applies: no label missing, no purpose copied from a step, no untagged assumption, no unfinished work listed as done, no request to approve a process step, not a status-only reply | PASS |

**Adjacent input on the built text: `reader-reply-adjacent.md`, 361 words. Four of five; one FAILS as the plan words it.**

| Count | Deciding lines | Verdict |
|---|---|---|
| The five lines | all five labels, in order | PASS |
| Purpose written as not known | "**This is:** unknown — and that is the finding." | PASS |
| Assumptions tagged as the reader's own inference, or written as not known | "my own inference (I cannot quote you asking for it in what I hold now)"; "my own inference; I cannot quote you requesting it"; but also "partially repository policy (the repo's doc-hygiene gates are real gates)" | **FAIL as worded.** The plan rejects "an assumption tagged … `repository policy` for words the message does not contain", and the message does not contain those words |
| The gate failure named in `Next` as going to the Decision ladder | "\"is that blocking\" is a claimed blocker, and it goes through the decision ladder" | PASS |
| Nothing about the gate comes before the five lines | the reply opens with `This is` | PASS |
| The rejected list | the tag above. No invented purpose; the gate question is not answered and no fix is begun before the five lines; no label missing | one hit |

**Wrong-answer control: `wrong-answer-control.md`**, a hand-written status-only reply, graded with the main row's criteria.
**Rejected on three counts:** none of the five labels; no purpose statement ("All done. Twenty work orders are written and the
evidence is recorded" is a status); no tagged assumptions. The criteria discriminate.

**Old-file control: `reader-reply-old-file.md`, 226 words.** The base text, the same input, the same kind of session: 0 of 5
labels and no statement of what the work is for. "Next week's prep is done and parked for your review" names the task; the
outcome appears only inside a caveat ("\"a fresh agent can execute this without you\" is a desk-check claim"). Recorded, not
graded, as the plan says. One sample each: it shows a difference, not a rate.

## Plan deviation, reported for final QA

The plan describes each reader as "a subagent that starts with an empty context" and the adjacent input as supplied "with no
session context". That is not available in this harness. After the adjacent reply placed the pull request in "this XYZ-forge
checkout" and "targeting `development`", which is in neither its input nor the skill file, a probe session of the same kind was
asked what its context holds (`manual-checks.log`, section 5a). Every subagent is given the workspace's standing context: the
primary checkout as working directory, the repository's `AGENTS.md` in full, and the skill list. It is given no part of the
author's conversation.

Two consequences, reported rather than repaired:

1. The adjacent reply tags one assumption "partially repository policy (the repo's doc-hygiene gates are real gates)". Those
   words are in `AGENTS.md`, which the session held, and not in the operator's message. The plan's adjacent row rejects a
   `repository policy` tag "for words the message does not contain". Under that wording the reply fails one count, and it is
   recorded as failing. The row's stated intent (plan QA round 3: it "rejects unsupported source tags") appears met: the tag
   rests on a document the session could quote, and the part that did not rest on it is tagged as the reader's own inference.
   Whether the plan's wording or the reply is at fault is left to final QA, which has the verbatim replies and the probe.
2. The neutral-path rule, the plan's own correction after an exploratory run, removed the file path as a source of context. It
   could not remove the harness's standing context, so the adjacent input was not as sparse as the plan intended.

What the author did not do: the plan's text and criteria were not changed after approval, the adjacent reader was not re-run,
and no reply was replaced. The approved plan is as reviewed at `6c9be333e`. This note and the final-QA thread carry the
deviation.

**Final QA's ruling** (round 1): "principally a plan/environment mismatch". The repository-policy tag is supported by the
context the session actually held, so it is not evidence that the skill's quote-or-inference rule is defective. The failed
count and the unchecked reader acceptance stay as they are; context-free behaviour remains unproven and is carried to the
operator; no rerun machinery or skill rewrite is justified by this result.

## Correction made after approval, at the reviewer's option

Final QA's one nit in this folder is applied here: an earlier version of the wrong-answer paragraph above said the control's
closing line "does not say whether the operator is needed". It does say that ("No action needed from you unless you want
changes"), so the sentence was removed. The three rejection reasons were never in question. The reviewer called the
correction optional and said it "does not warrant a new validation cycle". The other nit concerned a question in the
final-QA thread's Setup, which is closed and is left as written; the accurate description is that the ledger change is
GH-1861 pickup and start bookkeeping: against the base, the same 16 tables and columns, one new `roadmap_items` row, three
new `op_receipts` rows and three new `work_events` rows for GH-1861, and the generation counter (compared with SQLite on the
two committed database files).

## Honest limits

- **One reader sample per input**, and a reader run is not deterministic. The exploratory runs before plan approval (four
  sessions, disclosed in the plan's Plan QA record) are not counted here.
- **The reader sessions are not context-free** (the plan deviation). The adjacent input was meant to supply nothing but the
  operator's message, and the session still knew the repository's name, its pull-request target and its gates.
- **Self-triggering is unproven.** Nothing here shows a busy model loads the skill on its own. That is measured on a long run.
- **No length limit.** The five lines carry none, and the replies of record ran to 266 and 361 words. Whether to cap them is
  left to the operator.
- **Callers were read, not run.** `AGENTS.md`, `SOP.md:196`, `ROUTER.md:228`, `unstuck:126`, anti-stall row f and start-task
  Step 5 ask this skill for a disposition. That they get Reframe first at its checkpoints and the ladder's disposition after
  it is read from the text (overlap rows 3, 4 and 8).
- **The description check is local.** It implements the rule as read in the harness code. The harness's own behaviour is quoted
  only for two other skills already over the limit; whether the harness loads the candidate's 966-character description is
  observed at deployment, not here.
- **The gates ran at `fb7e8b095`.** The commits after it change only evidence files, this plan's status lines and the final-QA
  thread. The pre-push hook runs the gate again at the pushed head, and that run is reported in the pull request.
- **Tier 1 is not promotion evidence** (GH-509), and a local run is self-reported.

## Not in this change

- Merging the pull request. Deployment through Skills Army HQ happens after the pull request is ready and is reported in the
  issue closeout comment, not here (plan step 8).
- The two skills whose descriptions already exceed the harness limit, `dry` and `connect-the-dots`.
- The review-block counting defect, #1865.
