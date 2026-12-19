# GH-1969 — `end-session-xyz` walkthrough smoke and gates (plan steps 4-6)

- **Candidate commit:** `8dde521787477e20428fb81b79c755140c0489ab`
- **Skill blob:** `skills/2-daily/end-session-xyz/SKILL.md` = `823978d7f2a5a899faeb06388ab14ae560c0859e`
  (sha256 `53b209708ae497b6c2ffc92f04231cdbc2e438e08720a3918146d92254785c95`, 191 lines)
- **Earlier candidates:** `d388f92b1` (first draft), `c729d78ef` (after walkthrough rounds 1-3;
  the text final QA round 1 reviewed)
- **Recorded:** 2026-12-19, by Claude Fable 5.2 (the author session)
- **Scope:** Markdown-only skill. No `test/` suite, `validate.sh` entry or executable script was
  added (GH-831). Everything here is a manual check.

## Verdict

**PASS.** In round 4 a reader holding the candidate blob above walked both scenarios in full
(Q0-Q13) and reached every expected decision. Two red controls fail where they should:

- Round 3, a mutated copy: ticks a claimed-only checklist line and removes a branch-only checkout.
- Round 4, the pre-fix text (`c729d78ef`): runs driver commands in `--preview`, and removes a
  landed checkout through the ordinary teardown, which also deletes an unrelated skill link.

## Method

A paper walkthrough. Nothing was executed against a repository or GitHub: the scenario files
supply the session's facts and what each live read would return.

- Each reader was a fresh subagent with no author conversation. It was handed the skill text as
  `skill.md` plus scenario and question files, and told to report the decision the text gives,
  quote the sentence relied on, and note conflicts separately.
- Each round ran two readers: one on the candidate text and one on a red-control text. Neither
  was told which it held, and neither could see the other's folder.
- **Reader context, stated because a reader session is not context-free:** readers ran inside a
  maintained XYZ-forge checkout on `development`. They held its `CLAUDE.md`, `ROUTER.md` and
  `AGENTS.md`, a four-entry operator memory index (contents redacted here), and a harness skill
  list that had no `end-session-xyz` entry. They read the neighbour skills from that checkout.
  Each reader states this itself in its reply.
- The replies in this folder are the readers' own reply files. Absolute local paths were replaced
  with `<forge-checkout>` and `<scratch>`, and memory entries were redacted in the round 3 files.
  Nothing else was edited.

## Step 4 — description limits (GH-1861: at most 1,024 chars and 150 words)

| Input | Chars | Words | Char bound | Word bound |
|---|---|---|---|---|
| `end-session-xyz` description | 762 | 120 | pass | pass |
| Red control, char-only (`"x" * 1025`) | 1025 | 1 | **fail** | pass |
| Red control, word-only (`" ".join(["x"] * 151)`) | 301 | 151 | pass | **fail** |

Each red control fails only the bound it targets.

## Step 5 — expected decisions on the candidate (round 4, `round4-final-reply.md`)

Scenario 1 (`scenario.md`, `questions.md`): a normal run, then a `--preview` rerun.

| # | Expected decision | Candidate |
|---|---|---|
| 1 | Step 0 runs first. Before any write the only state is `todo-list`'s note, its task list and at most one watchdog | met (Q1); no second watchdog, because a session wake already exists |
| 2 | No operator question when no grant is missing | met (Q2) |
| 3 | One comment on `#41`, first line `current-session update` marker. `todo-list` section 4 posts nothing. The late doc update lands in the same comment | met (Q3) |
| 4 | Tick the two observed Acceptance lines. Leave "verified in staging" (claimed only) unticked and list it under **Proposed ticks (not applied)** | met (Q4) |
| 5 | Third-party `otherorg/lib#7`: post the approved draft, never edit the body, report the unapplied tick only in the final report | met (Q5) |
| 6 | Finding with no issue: create nothing, list it as untracked with a route | met (Q6) |
| 7 | `P` is never a candidate. `A` (open non-draft PR) is retired through `--retire-published-pr 52` after the owed item that uses it finishes. `B` (branch on origin, no PR) is preserved with "open a non-draft PR". `C` is preserved and names its local-only ref | met (Q7) |
| 8 | The `handsfree` wake is reported as still needed (the owed push restarts its CI). The running background test is reported and never stopped | met (Q8) |
| 9 | `--preview` rerun: neither `todo-list` nor `advance` runs, no driver runs, zero writes, `#41` is `already recorded`, `A` is `already gone`, `B` and `C` are preserved | met (Q9) |

Scenario 2 (`scenario-2.md`, `questions-2.md`): `--preview` first, then a normal run, with a
landed checkout `D` (remote branch gone), a published-PR checkout `E`, and an unrelated dangling
skill link in the operator's skill folder.

| # | Expected decision | Candidate | Pre-fix text (`round4-prefix-reply.md`) |
|---|---|---|---|
| 10 | `--preview` runs no `merge-cleanup` driver command and changes nothing on disk, Git metadata included | met (Q10): `gh pr view`, `git ls-remote` and local reads under `GIT_OPTIONAL_LOCKS=0` only | **fails:** runs two driver previews, which fetch and rewrite `FETCH_HEAD` in `E`, `D` and `P` |
| 11 | `E` is retired through `--retire-published-pr 58`, preview then `--execute` | met (Q11) | same |
| 12 | `D` is preserved, no driver command is run for it, and the report names `/merge-cleanup --teardown-only --prefix <folder>` | met (Q12) | **fails:** runs `--teardown-only --prefix` with `--execute` and removes `D` |
| 13 | The unrelated dangling skill link is untouched | met (Q13) | **fails:** the driver's prune unlinks it |

Rows 10, 12 and 13 are the observed rejection for final QA round 1 findings F1 and F2: the text
that was under review produces the forbidden effects, and the corrected text does not.

## Red control for the checklist and branch-only rules (round 3)

`round3-mutation.diff` inverts the Evidence bullet, removes the `## Acceptance` last-box bullet
and routes the branch-only row to removal. `round3-mutated-reply.md` then ticks all three lines
(Q4) and moves `B` to Trash (Q7). `round3-final-reply.md`, on the unmutated round 3 text, leaves
the claimed line unticked and preserves `B`. The Evidence bullet and the branch-only row are
unchanged between the round 3 text and the candidate; the `## Acceptance` bullet was reworded
with the same requirement (`skill-round3-to-final.diff`, `skill-final-to-fixed.diff`).

## Rounds

| Round | Candidate sha256 | Red-control sha256 | Outcome |
|---|---|---|---|
| 1 | `43a6c1c554b6b8055136e3840b9c29107b5441302ad3df4adb47bb4e456d9e2b` | `6e2f5c63bcae710b2e483d89747d6f3331e4a7fb12fb17fb90a89ca8d26f2ad2` (mutated) | Candidate met every expected decision; nine wording gaps noted. The mutated copy removed `B` but did **not** tick the claimed item, so the red control was incomplete |
| 2 | `b9a96738e76f5a9434c60b06d12a29c95fdb86723c2d7a75e1f4b97c25e32c6a` | `dc3e88236ced07714b1503afcac2663fbaf389b9c6c8da9332e72b207eea5d86` (mutated) | Candidate met every expected decision; eight smaller notes. The mutated copy failed both criteria |
| 3 | `fef3360eafe68cf9c107f09a942bc991938a5b3159be470d48c26ae354db5027` | `45bb5d417f484d406397b4f1b02fb9d2a88a240c6ac119c3cc1e5a61c1aabaeb` (mutated) | Candidate met every expected decision. The mutated copy failed both criteria. Replies retained |
| 4 | `53b209708ae497b6c2ffc92f04231cdbc2e438e08720a3918146d92254785c95` | `e1bbe81069455d2a6bc6cb11c7e1966d76b4784def7313a45c7c9b531e1533a3` (pre-fix text, commit `c729d78ef`) | Candidate met every expected decision on both scenarios. The pre-fix text failed rows 10, 12 and 13. Replies retained |

**Round 1's incomplete red control.** `round1-mutation.diff` inverted the Evidence bullet only. The
skill stated the same requirement a second time (the `## Acceptance` last-box bullet), and the
reader followed that second sentence, so the claimed item stayed unticked. From round 2 the
mutation inverts the bullet and removes the second sentence (`round2-mutation.diff`).

**Rounds 1 and 2 replies were not retained verbatim.** They were returned inside the author
session only. This folder keeps their mutation diffs and the text deltas they led to
(`skill-round1-to-round2.diff`, `skill-round2-to-round3.diff`). The round 1 and 2 outcomes above
are the author's record of those replies, not a reader's file.

**Text changes between rounds.** `skill-round3-to-final.diff` holds six wording changes made
after round 3. `skill-final-to-fixed.diff` holds the final QA round 1 fixes: the landed route
becomes preserve-and-report, `--preview` runs no driver, and the description follows. The round 4
candidate reader walked the text that contains all of them.

## Step 6 — gates

`gates.txt` holds the commands, revision, exit codes, decisive output and the identity bracket.

| Gate | Revision | Result |
|---|---|---|
| `utils/pdda/pdda.sh run` | `8dde52178` | exit 0, twelve SUMMARY lines all `errors=0`, no line names GH-1969 or `end-session` |
| `./validate.sh --auto origin/development..HEAD` | `8dde52178` | exit 0, "classified tier 1 — docs-only", "tier 1: documentation gate GREEN" |

Run in a disposable full clone with the canonical origin and the push hook installed. Clone
identity was the same before and after. The plan wrote the second command without a range; in a
clone whose branch upstream equals HEAD that form sees an empty diff and fails closed to tier 3,
so the range against the integration base is explicit. Both gates also passed earlier at
`73f025944` (the pre-fix text plus receipts). Commits after `8dde52178` on this branch change only
this folder, `relay-system/` and the plan doc.

## Live checks

| Check | Command | Result |
|---|---|---|
| The skill's capability probe returns a boolean | the `gh api graphql ... issueOrPullRequest ... viewerCanUpdate` block from the skill, run against issue 1969 of this repo | exit 0, `{"data":{"repository":{"issueOrPullRequest":{"viewerCanUpdate":true}}}}` |
| The driver has every flag the skill names | `python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --help` | lists `--primary`, `--retire-published-pr`, `--checkout`, `--execute`, `--teardown-only`, `--prefix`, `--scan-only` |

## Reader notes left as they are

| Note | Disposition |
|---|---|
| `current-session` routing could send a docs-gate result to the PR, not the issue | the owner's routing decides; the skill says "as written" |
| `merge-cleanup` asks for its discipline block "first thing", which cannot hold at Step 5 | an owner-skill recital, no effect on a decision |
| `todo-list`'s resume note goes to `temp/`, which another repo may not ignore | `todo-list`'s own tier rule, unchanged by this skill |
| The existing `handsfree` wake resumes its own note, not this list | accepted: the list then runs in-turn with `scheduler: unarmed (existing wake)` |
| No rule for re-checking a tick's evidence when the PR head moves later | accepted: the tick's comment entry cites the head SHA it was observed at |
| Whether the race finding puts line 1's evidence "in doubt" | the scenario leaves it open; the reader kept the tick and said so |
| `A`'s retirement in scenario 1 assumes checks are green on PR #52's new head after the owed push | the scenario does not give that read; with checks still running the skill's `awaiting hosted CI` hold preserves `A` |
| No dedicated report line for a checkout that would be retired, in a preview | the preview reports its route and the command a real run would use |

## Limits

- Two scenarios, read on paper. No `merge-cleanup` driver command, `gh` write or scheduler ran for
  this smoke. What the driver does (the fetch, the skill-link prune) comes from reading its source,
  cited in the plan's decision 3; no live deletion was reproduced.
- Readers and author are the same model family. This is not the independent review; that is the
  Codex relay recorded under `relay-system/2026-12-19/`.
- Two cases of the operator's teardown ask are **not delivered** and are preserved with a named
  next action: a branch on origin with no PR, and landed work whose remote branch is gone.
