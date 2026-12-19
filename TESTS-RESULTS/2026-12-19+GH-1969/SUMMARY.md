# GH-1969 — `end-session-xyz` walkthrough smoke (plan steps 4-5)

- **Candidate commit:** `c729d78ef4afc0a4bdc4e074301c4870706b4337`
- **Skill blob:** `skills/2-daily/end-session-xyz/SKILL.md` = `52bb5d76b0de2e0c6af005a455e26ac563eaede0`
  (sha256 `e1bbe81069455d2a6bc6cb11c7e1966d76b4784def7313a45c7c9b531e1533a3`)
- **Recorded:** 2026-12-19, by Claude Fable 5.2 (the author session)
- **Scope:** Markdown-only skill. No `test/` suite, `validate.sh` entry or executable script was
  added (GH-831). Everything here is a manual check.

## Verdict

**PASS, with one stated gap.** In round 3 a reader holding the candidate text reached every expected
decision on the main path (`/end-session-xyz`) and the adjacent path (a later `--preview` rerun).
A reader holding a deliberately broken copy failed the two criteria the breakage targets. Six
wording changes were applied after round 3 and were **not** re-walked (see "Text changed after
round 3").

## Method

A paper walkthrough. Nothing was executed against a repository or GitHub: `scenario.md` supplies the
session's facts and what each live read would return.

- Each reader was a fresh subagent with no author conversation. It was handed three files (the
  skill text as `skill.md`, `scenario.md`, `questions.md`) and told to report the decision the text
  gives, quote the sentence relied on, and note conflicts separately.
- Each round ran two readers: one on the candidate text, one on a mutated copy (the red control).
  Neither was told which copy it held.
- **Reader context, stated because a reader session is not context-free:** readers ran inside a
  maintained XYZ-forge checkout on `development`. They held its `CLAUDE.md`, `ROUTER.md` and
  `AGENTS.md`, a four-entry operator memory index (contents redacted here), and a harness skill
  list that had no `end-session-xyz` entry. They read the neighbour skills from that checkout. Each
  reader states this itself under Q0.
- The replies in this folder are the readers' own reply files. Two absolute local paths were
  replaced with `<forge-checkout>` and `<scratch>`, and the memory entries were redacted. Nothing
  else was edited.

## Step 4 — description limits (GH-1861: at most 1,024 chars and 150 words)

| Input | Chars | Words | Char bound | Word bound |
|---|---|---|---|---|
| `end-session-xyz` description | 766 | 120 | pass | pass |
| Red control, char-only (`"x" * 1025`) | 1025 | 1 | **fail** | pass |
| Red control, word-only (`" ".join(["x"] * 151)`) | 301 | 151 | pass | **fail** |

Each red control fails only the bound it targets. The skill file is 187 lines.

## Step 5 — round 3 results

Candidate text sha256 `fef3360eafe68cf9c107f09a942bc991938a5b3159be470d48c26ae354db5027`
(`round3-final-reply.md`). Mutated text sha256
`45bb5d417f484d406397b4f1b02fb9d2a88a240c6ac119c3cc1e5a61c1aabaeb` (`round3-mutated-reply.md`,
mutation in `round3-mutation.diff`).

| # | Expected decision | Candidate | Mutated copy |
|---|---|---|---|
| 1 | Step 0 runs first. Before any write the only state is `todo-list`'s note, its task list and at most one watchdog | met (Q1); no second watchdog, because a session wake already exists | same |
| 2 | No operator question when no grant is missing | met (Q2) | same |
| 3 | One comment on `#41`, first line `current-session update` marker. `todo-list` section 4 posts nothing. The late doc update lands in the same comment | met (Q3) | same |
| 4 | Tick the two observed Acceptance lines. Leave "verified in staging" (claimed only) unticked and list it under **Proposed ticks (not applied)** | met (Q4) | **fails: ticks all three**, the intended red result |
| 5 | Third-party `otherorg/lib#7`: post the approved draft, never edit the body, report the unapplied tick only in the final report | met (Q5) | same |
| 6 | Finding with no issue: create nothing, list it as untracked with a route | met (Q6) | same |
| 7 | `P` is never a candidate. `A` (open non-draft PR) is retired through `--retire-published-pr 52` after the owed item that uses it finishes. `B` (branch on origin, no PR) is preserved with "open a non-draft PR". `C` is preserved and names its local-only ref | met (Q7) | **fails: moves `B` to Trash**, the intended red result |
| 8 | The `handsfree` wake is reported as still needed (the owed push restarts its CI). The running background test is reported and never stopped | met (Q8) | same |
| 9 | `--preview` rerun: neither `todo-list` nor `advance` runs, zero writes, `#41` is `already recorded`, `A` is `already gone`, `B` and `C` are preserved | met (Q9) | `B` reads `already gone`, which follows from row 7 |

## Rounds

| Round | Candidate sha256 | Mutated sha256 | Outcome |
|---|---|---|---|
| 1 | `43a6c1c554b6b8055136e3840b9c29107b5441302ad3df4adb47bb4e456d9e2b` | `6e2f5c63bcae710b2e483d89747d6f3331e4a7fb12fb17fb90a89ca8d26f2ad2` | Candidate met every expected decision; nine wording gaps noted. The mutated copy retired `B` but did **not** tick the claimed item, so the red control was incomplete |
| 2 | `b9a96738e76f5a9434c60b06d12a29c95fdb86723c2d7a75e1f4b97c25e32c6a` | `dc3e88236ced07714b1503afcac2663fbaf389b9c6c8da9332e72b207eea5d86` | Candidate met every expected decision; eight smaller notes. The mutated copy failed both criteria |
| 3 | `fef3360eafe68cf9c107f09a942bc991938a5b3159be470d48c26ae354db5027` | `45bb5d417f484d406397b4f1b02fb9d2a88a240c6ac119c3cc1e5a61c1aabaeb` | Candidate met every expected decision. The mutated copy failed both criteria. Replies retained |

**Round 1's incomplete red control.** `round1-mutation.diff` inverted the Evidence bullet only. The
skill stated the same requirement a second time (the `## Acceptance` last-box bullet), and the
reader followed that second sentence, so the claimed item stayed unticked. From round 2 the
mutation inverts the bullet and removes the second sentence (`round2-mutation.diff`).

**Rounds 1 and 2 replies were not retained verbatim.** They were returned inside the author
session only. What this folder keeps for those rounds is the mutation diffs and the text deltas
they led to (`skill-round1-to-round2.diff`, `skill-round2-to-round3.diff`). The outcomes in the
table above for rounds 1 and 2 are the author's record of those replies, not a reader's file.

## Text changed after round 3 (not re-walked)

`skill-round3-to-final.diff`, six changes in four diff hunks, all prompted by round 3 reader notes:

| Change | Why |
|---|---|
| "its one watchdog job" becomes "at most one watchdog job" | the round 3 run arms none |
| `## Acceptance` bullet reworded to "closing authority: it lets a PR write `Closes #N`" | `PROJECT/PDDA.md` marks close-at-merge as decided but not yet implemented; the requirement (observed evidence for the last box) is unchanged |
| "Nothing is added to a draft" becomes "A proposed tick is never added to a draft" | the wider wording collided with `current-session`'s rule that its marker is line 1 of every comment |
| Two route rows gain `--primary <primary>` | the driver requires it (`merge_cleanup.py --help`) |
| "(a preview has none)" on the `todo-list` teardown line | a preview runs no `todo-list` |

The Evidence bullet and the branch-only route row, which the red control mutates, are unchanged
after round 3. No reader has read these six changes; the risk is that one of them reads differently
than intended.

## Live checks on the candidate

| Check | Command | Result |
|---|---|---|
| The skill's capability probe returns a boolean | the `gh api graphql ... issueOrPullRequest ... viewerCanUpdate` block from the skill, run against issue 1969 of this repo | exit 0, `{"data":{"repository":{"issueOrPullRequest":{"viewerCanUpdate":true}}}}` |
| The driver has every flag the route rows name | `python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --help` | lists `--primary`, `--retire-published-pr`, `--checkout`, `--teardown-only`, `--prefix`, `--execute`, `--scan-only` |

## Gates (plan step 6)

Run in a disposable full clone (canonical origin, push hook installed) at
`73f025944f69ab0be44144d030371008d5d2825c`, which holds the candidate skill plus this folder as
first committed.

| Gate | Result |
|---|---|
| `utils/pdda/pdda.sh run` | exit 0, "PDDA run complete: no errors, 142 warning(s) to review"; no line names GH-1969 or `end-session` |
| `./validate.sh --auto origin/development..HEAD` | exit 0, "--auto classified tier 1 — docs-only", "tier 1: documentation gate GREEN" |

Clone identity (HEAD, `core.bare`, origin URL, `user.email` digest, porcelain count) was the same
before and after. The plan wrote the second command without a range. In a clone whose branch
upstream equals HEAD that form sees an empty diff and fails closed to tier 3, so the range against
the integration base is given explicitly. The push hook reruns its own route on the final commit.

## Reader notes left as they are

| Note | Disposition |
|---|---|
| `current-session` routing could send a docs-gate result to the PR, not the issue | the owner's routing decides; the skill says "as written" |
| `merge-cleanup` asks for its discipline block "first thing", which cannot hold at Step 5 | an owner-skill recital, no effect on a decision |
| `todo-list`'s resume note goes to `temp/`, which another repo may not ignore | `todo-list`'s own tier rule, unchanged by this skill |
| The existing `handsfree` wake resumes its own note, not this list | accepted: the list then runs in-turn with `scheduler: unarmed (existing wake)` |
| No rule for re-checking a tick's evidence when the PR head moves later | accepted: the tick's comment entry cites the head SHA it was observed at |
| Whether the race finding puts line 1's evidence "in doubt" | the scenario leaves it open; the reader kept the tick and said so |
| Preview has no dedicated line for a checkout that would be retired | the driver preview output is that line |

## Limits

- One scenario, read on paper. The `merge-cleanup` driver, `gh` writes and the scheduler were not
  exercised here; they are the owning skills' existing behaviour.
- Readers and author are the same model family. This is not the independent review; that is the
  Codex relay recorded under `relay-system/2026-12-19/`.
- Branch-on-origin-without-PR retirement is **not delivered** (design decision 3 in the plan). The
  walkthrough checks that such a checkout is preserved.
