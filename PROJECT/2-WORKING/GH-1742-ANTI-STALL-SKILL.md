---
title: "GH-1742: /anti-stall router skill (classify a stall, examine it once, route to one existing move)"
status: active
created: 2026-11-30
updated: 2026-11-30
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
| Intake: ledger row picked up (rated 60/40/50/85), recon at base `4065b33e9`, this plan written. | Codex plan QA (relay), then build the two-file change, verify, smoke, final QA, ready PR. |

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
| R5 | Retry budget is operator-owned and bounded, applied only at the owner's booking command; the skill never raises a cap, passes an override flag, or uses `--no-verify` / `XYZ_SKIP_PREPUSH` on its own; an operator-authorized override stays allowed | route (d) and "Limits" |
| R6 | Receipt: stall class, deciding evidence, the one move, what would have caught it earlier | "Receipt" section |
| R7 | `ARCHITECTURE.md` Skills Index gains the `1-hourly` row | index row |
| R8 | Under 150 lines, no scripts, no new suite or registry entry; every in-repo link resolves | whole change |

Route map the skill will carry (precedence top to bottom; first match wins):

| Class | One move | Owner it points to |
|---|---|---|
| (a) deadline or limit already expired | re-read the clock, hold, ask the operator for an explicit extension; an attempt budget replaces a wall-clock cutoff only on the operator's word | Kickstart §6 Step 8 |
| (b) long job tied to the session | move it to the owner's supported background path, capture logs while it runs, hand the wait over | Kickstart §6 Step 7, `/handsfree` |
| (c) red result | diagnose before retry; retry only if something changed; two identical reds stop; large or unclear cause escalates | `/workhorse` (unknown cause: its `/debug-mantra` rung) |
| (d) waiting on retry approval | ask once for a bounded budget; apply it only at the booking command; otherwise park the item and continue | attempt reservation (`gate_receipt.py attempt-start`), `AGENTS.md` override rule, `/todo-list` |
| (e) child waiting with no wake source | verify the wake source or nudge once; verify the result on wake | Flywheel "Wait on the result that can unlock work" |
| (f) scope creep | place it against the release target, or test one blocker's necessity | `/laser-focus`, `/sanity-check` |
| (g) plain no-progress loop | hand over | `/unstuck` |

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
   `bash test/path-integrity.sh`. -> expect the viewer to list `anti-stall` with its description, count equal to the
   folder count, both suites green.
4. Link check (manual, recorded): extract every markdown link target from the new `SKILL.md`; a relative target must exist
   on disk, a `blob/development/` target must exist at that repo path. -> expect zero unresolved.
   Red control: the same check on a copy with one planted dead link must report that link.
5. Index parity check (manual, recorded). Red control: the same comparison on the tree before step 2 reports `anti-stall` missing.
6. Manual replay (GH-589 convention, GH-831: no new test): the five Run D stalls plus one multi-class case, each recorded as
   facts from #1719/#1742, the class chosen by precedence, the quoted `SKILL.md` line that decides it, and the single route.
   -> expect one route per case. Red control: the multi-class case read without the precedence rule fits two routes,
   which shows the rule, not the reader, makes the choice.
7. Smoke (documentation-only work): read the skill from its consumer entry points, the viewer listing (main path) and the
   Skills Index link (adjacent path). Record under `TESTS-RESULTS/2026-11-30+GH-1742/`.
8. `utils/pdda/pdda.sh run` and `python3 utils/py/releases_app.py check`. -> expect zero errors.
9. Codex final QA on the committed diff and evidence, then the classified gate at push from a disposable `-gate` clone.

Test non-scope: no new `test/` file, `validate.sh` entry, fixture or runner. `test/path-integrity.sh` Check B scans tracked
shell scripts and four curated docs, not skill markdown, so it cannot witness the new links: step 4 does that by hand.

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
Recurrence: issues created 2026-11-16..11-30 that mention a stall include #1719, #1734, #1727 and #1637, against none of
that class in 2026-11-02..11-15 by the same title-and-body search; the search is keyword-based, so the trend is
indicative only. No user override.

## Checkout Manifest

Task ID `GH-1742-start-task`. Live entries are kept in the session handoff, outside the checkouts.
