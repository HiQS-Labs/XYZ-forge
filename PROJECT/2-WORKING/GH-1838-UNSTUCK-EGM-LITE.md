---
gh_issue: 1838
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1838
title: "unstuck: Rung 2 should name the owning workflow, its record and recovery path before choosing the milestone"
status: "Active (2-WORKING)"
created: 2026-12-05
updated: 2026-12-05
owner: start-task
doc_type: docs
effort: 2
complexity: 2
risk: 2
phases: 2
goal: "/unstuck names the workflow that owns the next action before the milestone is chosen (Part A, shipped in PR #1839), and qualifies its inactivity tripwires and Rung 5 re-drive so a stall interrupt never starts a second writer or acts on a held run (Part B)."
---

# GH-1838 · unstuck owner check and shared wait/re-entry guard

## Status

| What was just completed | What's next |
|---|---|
| Part A (Rung 2 owner check) is in PR #1839 with Codex plan and final approval. Part B scope (guard plus two consumer surfaces) is planned here on a fresh clone from the live PR head. | Fresh Codex plan review of Part B, then edits, evidence, fresh final review, qualify and update PR #1839. |

## Rating (existing `rated` vocabulary)

2026-12-05, Part A: `45/25/50/90`. 2026-12-05, reassessed for the expanded scope and written with `roadmap rate --force` (retained: no operator `ovr` existed, appeal neutral): **`pri 55 / sev 45 / appeal 50 / effort 70`**, read back from the ledger.

- Severity 45 (was 25): the Rung 5 text instructs relaunching with a generic `--resume` and not exiting until the engine is moving. Source says that is wrong when the owner holds the run (terminal handback, live or unknown writer, unknown outcome). Wrong action means a second writer, a mutation after a terminal handback, or an attempt or deadline reset. Recoverable and not yet observed as an incident, so it stays below the high band.
- Priority 55 (was 45): the contradiction is source-verified and sits in a skill that Flywheel and Workhorse tell agents to invoke at exactly the moment a run stalls. Recurrence trend: unknown (no counted incidents).
- Appeal 50: neutral, no operator value given. Effort 70 (was 90): one skill edit in five places plus two short consumer edits and seven tabletop checks.

## Observed problem (recon)

Part A (shipped): see the earlier plan text in the PR history; Rung 2 had no owner/record/recovery check before the milestone. Base `f10379fcf`, PR head `6ee5a2279`.

Part B, source-verified on PR head `6ee5a2279` (owner text also read at `origin/development` `81667da66`):

1. `skills/1-hourly/unstuck/SKILL.md` Rung 5 says the action MUST re-launch the primary command (for example `--resume`) and the interrupt "must not exit until the autonomous execution loop is actively moving again" (`:188`). The recital and ladder repeat it (`:41`, `:65`, heading `:184`), and the watchdog handshake says Workhorse must "re-enter the outer driver loop" (`:211`).
2. The owners say the opposite where they hold the run:
   - Workhorse step 5: re-enter the parent "by the mechanism that matches the item's actual state, never a universal resume" (`skills/2-daily/workhorse/SKILL.md:346-364`); for Jog `resume` only reconciles, `retry-gate` and `retry-build` differ; marathon has no resume or re-fire verb.
   - Kickstart: after a matching posted handback "a resume only re-reads", zero writes (`skills/1-hourly/kickstart/SKILL.md:916-928`, Terminal rule `:756-766`); Transition 4 requires stopped-ownership proof, saved-result reconciliation, then `resume` first on the same budgets, "never retry an unknown outcome" (`:494-519`); a bare `releases jog resume <GH>` reconciles durable state and spends no build turn (the sentence added to development after the PR base, at `kickstart/SKILL.md:876` there).
   - Flywheel: wait on an exact-head native continuation with awaited identity, next action, hard deadline and job identity in the existing handoff; no duplicate watchers or polling; accounting belongs to the operation's owner (`skills/2-daily/flywheel/SKILL.md:157-175`); its step 5 already says to preserve Jog's recovery order and never reset counters (`:265-276`).
3. Inactivity Tripwires 1 to 3 (`unstuck/SKILL.md:52-54`) fire on missing movement, a non-zero exit, or waiting phrases with no exception for a verified native wait, so a correct wait can trigger an interrupt that then arms a second watcher or polls.
4. Two user-facing consumers restate the old behavior and are changed here because they would describe superseded behavior once the canonical text lands (operator steer, repo instruction sweep): `PAGES/skills.html:110-138` (five tripwires with no wait qualifier; ladder line "re-launch the primary engine (e.g. --resume)"; bullet "the interrupt does not exit until the orchestrator is running again") and `skills/2-daily/review-code-xyz/SKILL.md:262-284` (three inactivity tripwires with no qualifier; Rung 5 "re-drive ... resume"). `PAGES/` is static and hand-edited (`SOP.md` "The project website"), served as committed, and deployed by `.github/workflows/pages.yml` when a merge to `development` touches `PAGES/**`. This change does not deploy; the merge step does. Pins: `test/gh778-review-code-skill.sh:29` greps only `/unstuck` in the review skill; no suite reads `PAGES/skills.html` or the Rung 5 wording; `gh589` and `gh620` check published skill names and paths.
5. Input evidence: the Codex-only consult verdict (Agy quota 429, replacement declined) says yes, but not the slogan alone. It is advisory, not cross-model consensus; its wording is a bounded recommendation adjusted below after live source review.

## Plan (one ordered list)

Existing subsystem and writer: the `/unstuck` skill text, extended in place, plus the two existing summaries that repeat it. No owner-skill edit, new file, queue, record, receipt field, watcher, consult or review loop, and no automatic deadline or budget extension.

1. `skills/1-hourly/unstuck/SKILL.md` (Part B, canonical). Keep the Rung 2 paragraph (Part A), the UNSTUCK receipt, no-bandages law and the Workhorse parent-rung return untouched.
   1. Tripwire lead-in (`:50`): end it with a period instead of a colon and add one "Wait check for Tripwires 1-3" paragraph before item 1. Wording:

      > **Wait check for Tripwires 1–3.** These three detect inactivity, so check the affected work before acting on them. Missing movement or waiting language is not a stall while a supported continuation is currently verified for the exact awaited result, with its current owner, watch or job identity, next action and unexpired deadline recorded in the existing handoff. Honor a pending operator decision, a required confirmation or a documented hold only while its condition applies, and let independent work follow the parent's rules. A lost, expired or mismatched continuation, a required failed check, or an authorized next step left unattended is not a protected wait; apply the owner's existing disposition. Do not arm another watcher or poll to manufacture verification. This check never excuses Tripwire 4 or 5.

   2. Recital item 5 (`:41`): "immediately resume execution (or return to parent `/workhorse` ladder)" becomes "return control to the owning workflow under its own rules (or to the parent `/workhorse` ladder)". Ladder line 5 (`:65`): "Act, verify, re-drive ... re-launch primary engine" becomes "Act, verify, return ... return control to the owning workflow". Rung 5 heading (`:184`): "re-drive the engine" becomes "return control".
   3. Rung 5 (`:186-188`). Round-1 review finding adopted: the owner check must come before the selected action, not after it, so the opening sentence changes from "Take the selected action." to "Take the selected action, after the owner check below when it would write or dispatch under an owning workflow." Then replace the "Re-drive the primary execution engine" paragraph with the following, ordered as Kickstart orders it (terminal boundary, then stopped-ownership proof at `kickstart:506-509`, then saved-result reconciliation at `:510-511`, then the supported verb):

      > **Return control through the owning workflow.** For batch runners or orchestrators (`merge-cleanup`, `jog`, `marathon`, Kickstart, Flywheel), a micro-action such as resolving one conflict, granting a permission or deleting a stale lock is only the first beat of the recovery, and the owner check below comes before that micro-action itself whenever it writes or dispatches under the parent, not only before re-entry. First re-read the parent's existing record and apply its terminal boundary: a terminal handback is read-only, and uncertain terminal or prior-outcome state holds. Before replacing a writer, prove the prior writer and its associated writers stopped under the owner's rules; live, paused or unknown ownership holds, and diagnosing it does not transfer it. Then reconcile any saved result before a rebuild. Re-enter only through the owner's supported verb for the item's actual state (Workhorse step 5, Jog's recovery order), on the same record, attempt history, absolute deadlines and remaining budgets, never creating a second writer, a fresh allowance or an extended deadline. The recovery is complete when the owner's loop is moving again under its own rules, or its hold, terminal state or exact blocker is reported.

   4. Watchdog handshake (`:211`): "`/workhorse` must return by re-entering the outer driver loop rather than terminating" becomes "`/workhorse` must report and follow the owning workflow's disposition, re-entering that workflow by its own rules (Workhorse step 5) only when the owner allows it". Round-2 finding adopted: "rather than terminating" is removed entirely, because a posted Kickstart handback ends read-only (`kickstart:916-928`) and Workhorse step 5 itself ends on a pause, cancel or concrete external blocker (`workhorse:360-366`). The front-matter description's tripwire list is a trigger summary and stays unchanged; the body qualifier governs (round-1 reviewer agreed).
   -> expect: `git diff <PR head 6ee5a2279> -- skills/1-hourly/unstuck/SKILL.md` shows exactly these hunks (lead-in plus qualifier, recital 5, ladder 5, Rung 5 heading, Rung 5 paragraph, handshake) and no change to Rungs 1-4, the Rung 2 paragraph, the receipt or the routing section.
2. `PAGES/skills.html` (smallest consistency edit; static page, hand edit, relative links only, no new files):
   1. After the tripwire `<ul>` add one `<p>`: the first three are inactivity signals; a supported continuation for the exact awaited result with owner, watch or job identity, next action and unexpired deadline in the existing handoff, a pending operator decision or a documented hold is not a stall while it applies; false completion, a required failed check and a lost, expired or mismatched wait still fire.
   2. Ladder line 5: "5. Act, verify, return ──► one action, check the milestone itself, return control through the owning workflow's own recovery path, emit the receipt".
   3. Replace the "Re-drive the engine." bullet with one concise "Return through the owner." bullet, in the owner's order (round-2 finding adopted): a micro-fix is only the first beat, and the owner's check comes before it when it writes or dispatches; a terminal handback ends read-only; live, paused or unknown writers hold; once prior writers are proven stopped, a saved result is adopted before any rebuild; re-entry uses the owner's supported verb for the item's actual state on the same record and budgets; the interrupt ends when the owner's loop is moving again or its hold, terminal state or blocker is reported.
   4. Round-1 finding adopted: the page's Workhorse section also restates the old behavior at `PAGES/skills.html:90-95`. Edit those two bullets minimally: the "Tripwire to /unstuck" bullet gains "unless a verified wait covers it (see the wait check under <a href="#unstuck">Unstuck</a>)" using the existing `#unstuck` anchor; the "Orchestrator re-entry" bullet replaces "re-invokes the parent with `--resume`" with "re-enters the parent by the mechanism that matches the item's actual state, never a universal resume". The page's merge-cleanup command example (`:184-185`) is merge-cleanup's own documented command, not unstuck's, and stays.
   Do not fix the page's unrelated stale `skills/unstuck/SKILL.md` source link or any other legacy item.
3. `skills/2-daily/review-code-xyz/SKILL.md` (shortened summary, no copy of the new paragraphs): after the tripwire list add one sentence that Tripwires 1-3 fire only when no valid wait covers the affected work, that a required failed check or false completion still fires during a wait, and that the canonical wait check in `/unstuck` governs (link `../../1-hourly/unstuck/SKILL.md`); change the Rung 5 bullet to "Act once, verify movement, and return control" with "return control through the owning workflow's own recovery path (see `/unstuck` Rung 5)". Keep the `/unstuck` reference that `gh778` greps.
4. Manual evidence in the existing home `TESTS-RESULTS/2026-12-05+GH-1838/` (no suite, no registry entry, GH-831), with `provenance.jsonl` rows appended and the earlier `SUMMARY.md` given a pointer to the scope addition:
   1. `guard-markers.txt` (round-1 finding adopted: positive and unique-negative markers pinned to their actual paths, placement asserted, retained text not required absent). Positive markers, each exit 1 at the PR head `6ee5a2279` (red control) and exit 0 at the new head, in the file that should carry it: in `unstuck`, "Wait check for Tripwires 1", "Return control through the owning workflow.", "after the owner check below", "Act, verify, return"; in `PAGES/skills.html`, "Return through the owner" style marker text and "never a universal resume"; in `review-code-xyz`, "wait check" and "return control". Unique negative markers, each exit 0 at `6ee5a2279` and exit 1 at the new head: in `unstuck` "The action MUST include re-launching the primary command", "re-launch primary engine", "re-entering the outer driver loop"; in `PAGES/skills.html` "re-launch the primary engine (e.g. --resume)", "does not exit until the orchestrator", "re-invokes the parent with"; in `review-code-xyz` "re-drive". Placement checks: the qualifier paragraph sits between the "Autonomous Trigger Tripwires" lead-in and item 1, and items 1-5 are all still present (count of the five item openers equals 5 at both heads), so retained tripwire text is asserted present, not absent. Baseline sanity probes: a phrase that must exist in each file at `6ee5a2279` exits 0 first, so an unread or wrong file cannot count as red.
   2. `guard-diff-check.txt`: per-file hunk counts and the exact removed lines against `6ee5a2279` (the expected removed lines are only the replaced lead-in colon, recital 5, ladder 5, Rung 5 heading, opening sentence and paragraph, the handshake sentence, and the named PAGES and review-code-xyz lines), and the full changed-path list against the allowed set.
   3. `guard-tabletop.md`: scenarios with the expected result written before the walk, each comparing the unchanged text with the new text on action, writes and dispatches, attempt and deadline effect, and parent state, citing owner source lines. For changed behavior the red control is a quoted line of the unchanged text that mandates the wrong action, for example `unstuck:52` treating an exact-head quiet wait as a stall and `:188` mandating another launch for a held writer. Preserved-behavior rows (the unchanged text and the new text both interrupt) carry no such control and are labelled preserved. Rows: (a) valid exact-head native wait across two quiet turns, with variants lost or mismatched continuation (interrupt), pending operator decision, required confirmation and documented hold while the condition applies and after it expires (interrupt), and parent-permitted independent work (proceeds); (b) genuine no-wait stall (interrupt, preserved) and an expired wait following the owner's expiry rule without extending its deadline; (c) live, paused or unknown writer, and a stale-lock cleanup selected while the writer is unknown (zero cleanup, zero dispatch); (d) verified-stopped writer with a saved result matching target and head (reconcile once, zero rebuilds, no new attempt charge); (e) unknown prior outcome (hold); (f) Kickstart terminal handback with a moved base, a queued recovery dispatch and a stale-lock cleanup after it (zero writes), and a mirror without its matching comment (hold, read-only), plus a Workhorse handoff with an unknown writer and a repaired parked marathon lane (the parent's supported recovery, never a generic resume); the watchdog-handshake wording is walked on a matching Kickstart handback (ends read-only) and on a parked marathon lane awaiting firing confirmation (stays held), with no dispatch or restart in either; (g) false completion and, separately, a required failed check, each during an otherwise valid wait (the finding still fires; preserved). For (g) a manual mutation of the new qualifier to an overbroad rule ("any waiting is protected") is walked as well and must fail the written expectation, which shows the check can reject. This is the author's source walk, labelled as such; it is not independent review and not an execution.
   4. `guard-consumer-walk.md` (smoke): main path, load `/unstuck` and walk tripwire, wait check, owner check, Rungs 1-5 once; adjacent consumer paths, read the changed review-code-xyz summary, the PAGES Workhorse and Unstuck passages, Workhorse step 5 and Flywheel step 5 against the new Rung 5, and confirm no contradiction; the PAGES summary is also read alone on rows (c), (d) and (f), where unknown ownership must not reach cleanup or result adoption, verified-stopped ownership permits adoption without a rebuild, and a matching terminal handback ends read-only. Flywheel step 5 (`:265-276`) preserves Jog's recovery order but still says "re-drive the primary engine" (`:273`); that owner wording is outside this diff and is reported as a remaining limitation, not edited.
5. Process: fresh Codex plan relay on this expanded plan (paraphrase first), then `roadmap update --accepted-start` and attempt booking with `--accounting-root` set to the verified maintained primary, then edits, final Codex relay on the complete expanded diff, qualify the exact approved head with `utils/ci-route.sh` on the actual paths, push from a separate disposable full clone, update PR #1839, issue and closeout.

## Acceptance map

| Requirement | Observed by | Falsifier |
|---|---|---|
| Tripwires 1-3 are qualified by a bounded wait check that cannot excuse Tripwire 4 or 5 or a lost, expired or mismatched wait | `guard-markers.txt`; tabletop (a), (b), (g) | Marker absent at the head; or (g) shows the wait suppressing a false-completion or red-gate finding |
| Rung 5 returns control through the owner, in the owner's order: owner check before any write or dispatch, terminal boundary, stopped-writer proof, then saved-result reconciliation, then the supported verb on the same record, attempts, deadlines and budgets; the same order in the PAGES bullet | `guard-markers.txt`; tabletop (c)-(f) | Old "MUST include re-launching ... `--resume`" still present; or a scenario shows a dispatch, write or budget reset under the new text |
| Recital, ladder, watchdog handshake consistent; owner check precedes the selected action | `guard-markers.txt` unique negative markers and placement checks in `unstuck`; tabletop stale-lock and Workhorse-handoff rows | A remaining unique old phrase, a missing tripwire item, or a row where the first executable instruction writes or dispatches before the owner check |
| Rung 2 paragraph, receipt, no-bandages law, parent return preserved | `guard-diff-check.txt` (hunks confined; Rungs 1-4 unchanged) | A hunk outside the planned set |
| PAGES and review-code-xyz match the canonical behavior, minimally | marker and old-phrase checks; consumer walk | Old wording remains, a new full paragraph is copied in, or an unrelated link is changed |
| No owner-skill edit, new queue, record, artifact, review loop, watcher, deadline extension, test or registry entry | changed-path list | A path outside the allowed set |
| Fresh Codex plan and final approval; routed gate passes on the exact head | relay receipts, gate output | `STATUS: Approved` absent for the new scope, nonzero driver exit, or gate failure |

Red control for the markers: every new-clause search must exit 1 at `6ee5a2279`.

## Non-goals

- Editing Flywheel, Workhorse, Kickstart, Jog or merge-cleanup; a universal `--resume`; a new queue, record, artifact or review loop; duplicate watchers or polling; automatic budget or deadline extension; treating a dead local client as proof of a remote mutation's outcome.
- Treating every quiet session as protected: the wait check applies to Tripwires 1-3 only and names what stays a stall.
- Copying the new paragraphs into PAGES or review-code-xyz, fixing the PAGES page's unrelated legacy links, or touching other pages.
- Installing or deploying the skill, running the Pages deploy, or touching `~/.agents` or any installed copy. Merge and the resulting Pages deploy stay a separate step.
- A new test, suite or registry entry.

## Preflight bet check

- **Outcome sought:** when `/unstuck` fires over a live Kickstart, Flywheel, Jog or merge-cleanup run, it neither interrupts a verified wait nor starts a second writer, writes after a terminal handback, or resets a budget; and the public summaries say the same.
- **Smallest viable bet:** a bounded qualifier for Tripwires 1-3 and one owner-controlled Rung 5 paragraph, with the three restating spots in the same file and one-sentence consumer edits. Not built: new records, verbs, watchers, tests, or a rewrite of any owner skill.
- **Alternatives rejected:** the slogan-only sentence leaves Rung 5's mandatory `--resume` contradicting Workhorse and Kickstart (source at `:188` vs `workhorse:346-364`, `kickstart:916-928`). Treating every quiet session as a wait would excuse false completion and lost continuations. Leaving PAGES and review-code-xyz as parked drift leaves user-facing instructions describing superseded behavior.
- **Rollback / containment:** text only in three files; revert the Part B commit. Reversibility: Easy. PAGES goes live only through the later merge-triggered Pages deploy.

## Risks and blast radius

- The skill is loaded at the moment a run is stalled. Over-broad wait protection could suppress a real stall interrupt; the qualifier requires all of: exact awaited result, owner, watch or job identity, next action, unexpired deadline, in the existing handoff, and names what is not protected.
- Over-conservative Rung 5 could stop a recovery that the owner allows; the paragraph defers to the owner's supported verb for the item's actual state instead of naming one.
- The XYZ-mini child and the live site receive the text only through the later downstream publication and Pages deploy, which are not part of this PR.
- Consumers outside this diff: the edited set is `unstuck`, `PAGES/skills.html` (the Unstuck section and the Workhorse bullets at `:90-95`) and `review-code-xyz`. Flywheel step 5 (`:265-276`) preserves Jog's recovery order and never resets counters, so it is compatible, but it still says "re-drive the primary engine" (`:273`); owner skills are excluded, so that wording is reported as a limitation. `review-code-xyz:74-75` only names the tripwires and defines no trigger, so it needs no edit.

## Verification

Focused: the marker, diff and tabletop evidence above, run while iterating. Final gate: the existing classifier (`utils/ci-route.sh`) on the actual changed paths against `origin/development`, recorded and not assumed; the published-skill suites `gh589` and `gh620` and `pdda.sh run` run in the disposable gate clone, and `gh778` is the suite that reads `review-code-xyz`.

## Lessons Learned

Evaluated at handoff: edits are one confounded documentation change with no execution evidence, so the expected outcome is `NO_ENTRY`.
