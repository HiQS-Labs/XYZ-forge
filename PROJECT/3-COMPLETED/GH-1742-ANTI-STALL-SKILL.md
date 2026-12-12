---
title: "GH-1742: /anti-stall router skill (classify a stall, examine it once, route to one existing move)"
status: completed
created: 2026-11-30
updated: 2026-12-01
owner: operator (via /start-task)
gh_issue: 1742
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1742
doc_type: feature
complexity: 1
risk: 1
effort: 1
ratings_provisional: false
branch: feat/XYZ-forge-gh1742-anti-stall-skill-2026-11-30
non_goals:
  - Any edit to `/unstuck`, and any new self-firing tripwire
  - Any change to attempt accounting, caps or gates (a retry budget is an operator approval applied through the existing reservation path)
  - A new definition of detached jobs, deadlines or child-session handoff (Kickstart and Flywheel keep theirs)
  - A fix for the leaked-environment gate failure (#1734) or the `jog-queue` flake (#1736)
  - Scripts, new suites, registry entries or publish-manifest entries (GH-831)
goal: >
  Give the operator one manual command that names which kind of stall a session is in and which
  existing skill or contract gets it moving, so a stall is caught in one pass instead of after the run.
---

# GH-1742 — `/anti-stall` router skill

## Status

| What was just completed | What's next |
|---|---|
| Codex plan QA Approved on round 3 of 3 (`relay-system/2026-11-30/gh1742-plan-qa.md`, attested at `345646c71`). Skill and index row built (141 lines, no scripts). Codex final QA ran 3 rounds and hit the cap: `STATUS: Escalated`, round 3 `VERDICT: FAIL` (`relay-system/2026-11-30/gh1742-final-qa.md`). Each round found one blocker on the repeated-red and retry rules (unreachable stop for a diagnosed cause; bypass through row b; reclassification after diagnosis); all three are fixed, the third after the cap and **not independently re-reviewed**. Every other item was graded `[Pass]` in round 3. Existing suites, red controls, the 12-row replay and the smoke are green on the final text (`TESTS-RESULTS/2026-11-30+GH-1742/`). | Operator decision on the cap: accept the post-cap fix or run one more independent review of step 2's last sentence, then mark the PR ready. Not merged here; no round 4 was started. |

## Observed problem (base `4065b33e9`)

Flywheel Run D Attempt 2 (#1719) stalled in five ways the operator had to diagnose after the run (issue #1742 §1):
(1) each retry past the publish cap waited for a fresh approval; (2) a full gate started as a child of the session died
with it, leaving no verdict and an `active` reservation; (3) two idle gaps of about three hours outlived a wall-clock
cutoff; (4) three publish attempts failed for one cause before any log was read (#1734); (5) delegated children ended a
turn "waiting" with no wake source.

The repo already owns every remedy, in different skills, with no entry point that picks between them:

- `skills/1-hourly/unstuck/SKILL.md` self-fires on five tripwires and runs a recovery ladder. It has no `/triangulate`
  call and no rule for detached jobs, an up-front retry budget or clock gaps (read in full; lines 48-56, 81-84, 211-217).
- `skills/1-hourly/triangulate/SKILL.md` examines one decision and has a Step 0a/0b fast exit (lines 28-62).
- `skills/1-hourly/kickstart/SKILL.md` §6 Step 7 (bounded native waits; detached operation with a surviving completion
  notification where the host kills jobs after 600 seconds) and Step 8 (re-invoke with the same absolute
  `--supervise-until`; never extend or reset the deadline).
- `skills/2-daily/flywheel/SKILL.md` "Wait on the result that can unlock work" (verify the live head and terminal result
  on wake; say so when continuation is unarmed) and "Accounting belongs to the operation's owner".
- `utils/py/gate_receipt.py` `manual_attempt_start` reads `LANE_MAX_ATTEMPTS` at booking; `AGENTS.md` "Commit to the
  QUEUE" makes re-firing a parked lane an explicit operator override.
- `skills/1-hourly/handsfree`, `skills/2-daily/todo-list`, `skills/2-daily/workhorse`, `skills/1-hourly/sanity-check`,
  `skills/2-daily/laser-focus` (replaced the retired `/finish-line`, GH-1585) all exist at those paths.

## Preflight bet

- **Outcome sought:** a stalled session is put on exactly one existing recovery path in one pass, with the reason recorded.
- **Smallest viable bet:** one instruction-only `SKILL.md` under 150 lines and one `ARCHITECTURE.md` index row. Not built:
  scripts, state, a tripwire, a suite, any edit to the skills it routes to.
- **Alternatives rejected:** extending `/unstuck` (offered, declined by the operator, issue #1742 §1); a section in
  `/sanity-check` or `/triangulate` (each judges one blocker or one decision, not which workflow owns the stall);
  a standalone copy of `/unstuck`'s ladder (duplicate rules). This is the `skills/README.md` "Mode before skill" record.
- **Rollback:** delete `skills/1-hourly/anti-stall/` and the index row. Reversibility: Easy.
- **Prior art:** `prior_art_recon.py --query anti-stall` lists #473 and #626 (`/unstuck`) as possible existing fixes; the
  issue's consult already established they do not cover the four gaps, and the operator chose a new skill.

## Per-issue requirements (issue #1742 §3 and §4, with the consult dispositions in its first comment)

| # | Requirement | Where it lands |
|---|---|---|
| R1 | Frontmatter: `name: anti-stall` equals the folder; description carries the trigger phrases; manual only, no self-fire | `SKILL.md` frontmatter and opening |
| R2 | Classify into the five Run D classes plus scope creep and plain no-progress, with one precedence order and a "none" exit | "Classify" section |
| R3 | Examine the blocker once with `/triangulate`, honouring its Step 0 exit for a mechanical stall | "Examine" section |
| R4 | Route each class to exactly one move that names an existing skill or contract; no rule copied from them | route table |
| R5 | Retry budget is operator-owned and bounded ("up to N attempts; stop after 2 consecutive reds failing the same suites"), applied only at the owner's booking command by the workflow owner, and recorded in the run record or issue by the operator or the owning orchestrator. On its own initiative the skill never raises a cap or passes an override flag; an operator-authorized lane override stays allowed. Separately and without exception, this router never uses `--no-verify` or `XYZ_SKIP_PREPUSH` | route (d) and "Limits" |
| R6 | Receipt: stall class, deciding evidence, the one move, what would have caught it earlier | "Receipt" section |
| R7 | `ARCHITECTURE.md` Skills Index gains the `1-hourly` row | index row |
| R8 | Under 150 lines, no scripts, no new suite or registry entry; every in-repo link resolves | whole change |

Route map the skill will carry (precedence top to bottom; first match wins):

| Class | Fits when | One move | Owner it points to |
|---|---|---|---|
| (a) time limit already passed | the clock, read now, is past a wall-clock cutoff or supervision deadline that governs the run; a reached attempt cap is (d), not (a) | re-read the clock, hold, ask the operator for an explicit extension; keep the original absolute deadline on resume; an attempt budget replaces a wall-clock cutoff only on the operator's word | Kickstart section 6 Step 8 |
| (b) long job tied to the session | a job that outlives the turn is running as a child of the session, was already killed with it, or is about to start as one with nothing in (c) or (d) holding it back. Exception to the order: a job that has not started yet is (c) or (d), not (b), when either fits, and nothing is launched until that row's move is done | still live or not yet started: move it to the owner's supported background path and capture logs while it runs; the owner's continuation rules decide the wait (a verified native completion event is consumed as is, `/handsfree` is only the fallback those rules allow when no event continuation exists, and a host with neither holds). Already killed: owner recovery first (prove it stopped, reconcile its saved result and its still-active reservation) and no fresh launch on that reservation until then | Kickstart KS-07 and section 6 Step 7, Flywheel "Wait on the result that can unlock work" (which owns the `/handsfree` fallback); for the killed case Kickstart "Transition 4: Interruption & Session Recovery" and Flywheel "Accounting belongs to the operation's owner" |
| (c) red result, undiagnosed or repeated | a gate, test or publish attempt failed and its cause has not been read from the logs, or the last two reds in a row failed the same suites (cause known or not, cap reached or not, more attempts approved or not); a single red whose cause is already known is not (c) | two identical reds in a row: stop and report before any retry or budget decision. Otherwise diagnose before retry: the failing log is the evidence the single examination runs on; retry only if something changed; a large or unclear cause is handed over with that log | `/workhorse` |
| (d) waiting on the operator for each retry | an attempt cap is reached, the cause is already diagnosed, and each further attempt waits for a fresh approval | ask once for a bounded budget ("up to N attempts; stop after 2 consecutive reds failing the same suites"); if granted, the workflow owner applies it at the booking command only and the operator or owning orchestrator records it; if not granted, park the item and continue the rest | attempt reservation (`gate_receipt.py attempt-start`), `AGENTS.md` override rail, Flywheel accounting paragraph, `/todo-list` |
| (e) child waiting with no wake source | a delegated session ended a turn "waiting" and nothing verified will wake it | verify the wake source or nudge once; verify the result on wake | Flywheel "Wait on the result that can unlock work" |
| (f) scope creep | the work has grown past the request or the confirmed release target | one branch rule: new input against a confirmed release target goes to placement, even when it is also claimed to block the milestone; anything else is one claimed blocker whose necessity is tested | `/laser-focus` (first branch), `/sanity-check` (second branch) |
| (g) plain no-progress loop | activity with no milestone change, and none of (a)-(f) fits | hand over | `/unstuck` |

"None": no row fits and the session is waiting on a wake source it has verified. The skill says so and stops.

Recon note: Kickstart prescribes native background execution with a surviving completion notification, a host-native
detached operation where the background tool kills long jobs, and a halt where the host offers neither. It does not
prescribe a log file or a `.done` marker, so the skill points at Kickstart's wording and names no mechanism of its own.

## Smallest affected surface

- New: `skills/1-hourly/anti-stall/SKILL.md` (instruction only).
- Edit: `ARCHITECTURE.md`, one row in the `1-hourly` table, alphabetical position (first row).
- Evidence: `TESTS-RESULTS/2026-11-30+GH-1742/` (manual checks, `provenance.jsonl`), relay threads under `relay-system/2026-11-30/`.
- Ledger: `releases.db` / `releases.sql` through `releases_app.py` only. No publish manifest lists the new folder, so no child repo changes.

## Ordered implementation list

1. Write `skills/1-hourly/anti-stall/SKILL.md` to R1-R6, in the house style of `unstuck` and `triangulate`
   (block-scalar description, same-tier relative links, `blob/development/` URLs for cross-tier and root files).
   -> expect `wc -l` under 150 and no file other than `SKILL.md` in the folder.
2. Add the `ARCHITECTURE.md` row. -> expect the `1-hourly` index links to equal the `skills/1-hourly/` folder set.
3. Run the existing checks by hand, unsandboxed, in a disposable `-verify` clone of the committed branch:
   `python3 mini/skills/skill-viewer/scripts/list_skills.py --root .`, `bash test/gh589-skill-viewer.sh`,
   `bash test/path-integrity.sh`. -> expect the viewer output to contain an `anti-stall` row with its description (the
   generic count check alone would pass an unchanged tree, so the row is checked by name), count equal to the folder
   count, both suites green.
4. Link check: `test/path-integrity.sh` Check C already scans every `skills/**/*.md` and `ARCHITECTURE.md`, resolves both
   the `../` and the `blob/development/` link forms and fails on a missing target. -> expect its aggregate
   pass line (it prints a count of links checked, not each link); the planted link below is the link-specific witness. Red control, in the `-verify` clone only: plant one dead `../` link in the new `SKILL.md`, keeping
   its real folder so the relative base is unchanged, and expect Check C to fail naming that link; then discard the edit.
5. Index parity check (manual, recorded): the `1-hourly` index links must equal the `skills/1-hourly/` folder set.
   Red control: the same comparison on the tree before step 2 reports `anti-stall` missing.
6. Manual replay (GH-589 convention, GH-831: no new test). Eight cases: the five Run D stalls, one stall that fits (a) and
   (d), one scope-creep input that is also claimed to block the milestone, and one healthy verified wait ("none"). For each,
   the expected class and destination are written first, from the input facts in #1719/#1742 and this plan's route map,
   before the candidate text is read. The replay then records the quoted `SKILL.md` line that decides the case and the
   route the text gives. -> a case fails on a wrong class, a wrong destination, or more than one move. The red-gate case carries two
   sub-checks: a first undiagnosed red expects "diagnose, retry only if something changed", and two identical reds with
   a known cause, an attempted fix between them and a third attempt already approved expects "stop and report", not a
   third attempt (final QA round 1: the stop must be reachable when the cause is already diagnosed). Final QA round 2 adds
   two more rows: the same repeated red with the third gated push about to start as a session child expects "stop and
   report" with no background launch, and a first undiagnosed red whose retry is about to start as a session child
   expects "diagnose before retry", not a launch. Red control: the
   two-class case read with the precedence sentence removed exposes both candidate routes, which shows the rule, not the
   reader, makes the choice.
7. Smoke (documentation-only work): read the skill from its consumer entry points, the viewer listing (main path) and the
   Skills Index link (adjacent path). This proves discovery only; behaviour is covered by steps 3-6. Record under
   `TESTS-RESULTS/2026-11-30+GH-1742/`.
8. `utils/pdda/pdda.sh run` and `python3 utils/py/releases_app.py check`. -> expect zero errors.
9. Codex final QA on the committed diff and evidence, then the classified gate at push from a disposable `-gate` clone.

Test non-scope: no new `test/` file, `validate.sh` entry, fixture or runner. Neither named suite runs in the Tier-1
`small` route (`utils/ci-route.sh`), so both are run by hand and recorded.

## Risks

- **Rule duplication** (the skill restating Kickstart or `/unstuck` text that later drifts). Contained by naming the owner
  section and linking it, never quoting its procedure.
- **Authority creep** (a router that reads as permission to raise a cap). Contained by R5 wording and a "Limits" section.
- **Trigger overlap with `/unstuck`** ("we're stuck" is its phrase). Contained by using only the issue's phrases and
  stating that `/unstuck` keeps the self-firing tripwires.

## Rating (2026-11-30)

`rated 60/40/50/85`. Severity 40: no crash or data loss; the consequence is operator hours and expired run limits
(two idle gaps of about three hours and three wasted publish attempts in one run). Priority 60: operator asked for it now
and it serves the live Flywheel arc. Appeal 50: neutral, no operator value given. Effort 85: one markdown file and one row.
Recurrence: documented incidents only. Run D (#1719) shows five stall classes in one run, #1734 is the leaked-environment
cause behind three of its red attempts, and #1637 records a separate review-loop stall in the same fortnight. A keyword
search (`gh issue list --state all --search "stall in:title,body created:<window>"`) returned 18 issues for
2026-11-16..11-30 and 11 for 2026-11-02..11-15, but it matches the word, not the incident class, so the cross-window
trend is unverified. No user override.

## Checkout Manifest

Task ID `GH-1742-start-task`. Live entries are kept in the session handoff, outside the checkouts.

## Per-issue acceptance map (issue #1742 section 4)

| Acceptance item | Status | Evidence |
|---|---|---|
| `SKILL.md` with frontmatter, passes the viewer and path checks | met | `TESTS-RESULTS/2026-11-30+GH-1742/manual-checks.log` checks 2-4 and 6 |
| `ARCHITECTURE.md` `1-hourly` row, parity with the folder | met | same log, check 5 |
| Five classes, precedence, one named route each, `/triangulate` once with its Step 0 exit | met | `skills/1-hourly/anti-stall/SKILL.md` sections 1-3; `TESTS-RESULTS/2026-11-30+GH-1742/replay.md` |
| Every in-repo link resolves | met | path-integrity Check C; `TESTS-RESULTS/2026-11-30+GH-1742/smoke-run.log` |
| Retry-budget wording and the two bans | met by text | `SKILL.md` row d, "Row d, where a retry budget is applied", "Limits" |
| Manual replay of the five Run D stalls plus a multi-class case | met (8 cases, 12 rows) | `TESTS-RESULTS/2026-11-30+GH-1742/replay.md` and its two logs |
| Under 150 lines, no scripts, no new suite or registry entry | met (141 lines) | same log, check 1; `TESTS-RESULTS/2026-11-30+GH-1742/changed-paths.txt` |

Deviation from the issue text, recorded: issue section 3 route (b) says a detached session "with log and `.done` marker as
Kickstart already prescribes". Kickstart prescribes no such marker, so the skill cites Kickstart's actual wording. Plan QA
also made route (c)'s repeated-red stop unconditional, to match the issue, and final QA round 1 made it reachable for a
diagnosed cause by widening row (c)'s "fits when" to two identical reds in a row. Final QA round 2 closed the bypass
through row (b): a job that has not started yet is (c) or (d) first when either fits. Final QA round 3 (cap) closed
the reclassification path: a stall that entered as (c) stays (c) through its retry decision.
