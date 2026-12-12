# GH-1742 requirements (verbatim copy of the issue for isolated reviewers)

Source: https://github.com/HiQS-Labs/XYZ-forge/issues/1742 (body and first comment, copied 2026-11-30). The live issue is the authority; this file exists only so a reviewer without network access can read the approved scope.

## Issue title

skill: /anti-stall — thin router that classifies a stall, examines it with /triangulate, and routes to unstuck / workhorse / todo-list / handsfree / a pre-approved retry budget

## Issue body

## 1. Context & Operator Alignment

**Problem.** During Flywheel Run D Attempt 2 (#1719; work on #1671 and #1673) the agent stalled repeatedly, and the operator had to ask afterwards how the stalls could have been caught and fixed sooner. The stalls fell into five classes:

1. **Waiting on the operator for every retry.** The publish cap (2 attempts, `LANE_MAX_ATTEMPTS`) was reached; each extra attempt needed a fresh approval, so hours passed between attempts.
2. **Long jobs killed with the session.** A ~20-minute full gate was started as a child of the agent session; when the session ended it was killed mid-gate with no verdict, and its attempt reservation stayed `active`.
3. **Idle gaps expired the run's own time limits.** The session sat idle about 3 hours twice; a wall-clock cutoff set earlier had already passed when approvals arrived.
4. **Red gates retried before diagnosis.** Three publish attempts failed for one cause (the caller's `CLAUDE_AUTH_MODE` / `LANE_MAX_ATTEMPTS` leaking into the gate, filed as #1734) before logs were captured and the cause was found.
5. **Sub-sessions that ended a turn with "I'll wait".** Delegated children yielded with no verified wake source, so the parent could not tell a healthy wait from a stall.

**Operator decisions (this /idea):**
- Build a **new thin `/anti-stall` router skill** (the operator chose this over extending `/unstuck`; the recommendation to extend `/unstuck` was offered and declined).
- Cover four gaps: retry budget up front; detach long jobs; diagnose before retry; clock and sub-session checks (the last gap covers classes 3 and 5).
- The skill's core move is to examine the current blocker with `/triangulate`, then name which existing skill or pre-approval gets the session to the finish line.
- `/finish-line`: the operator chose "keep, add cross-links". Consult found this repo already retired `/finish-line` in favour of `/laser-focus` (GH-1585), so the cross-link goes to `/laser-focus`; `/finish-line` is mentioned only as a retired personal alias. **Operator to confirm this adjustment at filing.**

## 2. Recon & Code Seams

Recon: 977cbdf55 · base: development@977cbdf55

Existing skills in this repo (all under `skills/`):
- `skills/1-hourly/unstuck` — already a stall interrupt. Self-fires on tripwires (two turns with no milestone change, tool exit-code inertia, passive "waiting" narration, false completion, re-litigating a reviewed plan) and runs a five-rung recovery ladder. Verified by consult: it has **no** `/triangulate` call and no rule for detaching long jobs, up-front retry budgets, or clock gaps (`skills/1-hourly/unstuck/SKILL.md:48-56,81-84,134-139,211-217`). It already routes scope creep to `/laser-focus` (`:216`).
- `skills/1-hourly/triangulate` — three lenses in fixed order, with a Step 0 fast exit when fewer than two lenses pull in opposite directions (`:12-14,28-46`).
- `skills/2-daily/workhorse`, `skills/2-daily/todo-list`, `skills/1-hourly/handsfree` (10-minute wake for up to 3 hours), `skills/1-hourly/sanity-check`.
- `skills/2-daily/laser-focus` — shipped by GH-1585, replaces `/finish-line` for parking scope creep against a release target (`PROJECT/3-COMPLETED/GH-1585-LASER-FOCUS.md`).
- Existing owners of the relevant contracts the new skill must point to, not redefine: Kickstart (detached jobs with a surviving completion notification; original absolute deadline kept on resume; `skills/1-hourly/kickstart/SKILL.md:630-647,695-717,732`), Flywheel (wait handoff and verified continuation; `skills/2-daily/flywheel/SKILL.md:154-172,260-268`), and the attempt reservation (`utils/py/gate_receipt.py:190-193,360-368` reads `LANE_MAX_ATTEMPTS`; parked-lane override rule at `AGENTS.md:344-347`).
- **Not in this repo:** `/stay-focused` and the retired `/finish-line` exist only as personal installs.

Seams the new skill touches: its own folder and `SKILL.md`, and the mandatory Skills Index row in `ARCHITECTURE.md` (`skills/README.md:23-24`; `ARCHITECTURE.md:49-73`). No scripts, no state writes by the skill itself.

## 3. Proposed Sketch & Approach

One new skill, `skills/1-hourly/anti-stall/SKILL.md`, as a **router, not a framework** (target: well under 150 lines; no scripts).

Trigger: `/anti-stall`, plus operator phrases such as "why do we keep stalling", "how could we have caught this sooner", "we're blocked again". It does not self-fire; `/unstuck` keeps the self-firing tripwires.

Flow (one pass):
1. **Classify the stall.** If more than one class fits, take the first in this precedence order: (a) expired deadline or limit, (b) long job at risk, (c) red result, (d) waiting on retry approval, (e) child session waiting with no wake source, (f) scope creep, (g) plain no-progress loop. Or "none: the session is waiting on a verified wake source".
2. **Examine with `/triangulate`** on the blocker, once, as the single examination entry. Honor its Step 0 fast exit: a purely mechanical stall (clock re-read, wake-source check, detaching a job) skips the full three lenses and goes straight to routing.
3. **Route to exactly one move:**
   - (a) expired deadline or limit → re-read the system clock, hold, and ask the operator for an explicit extension; keep the original absolute deadline on resume (Kickstart contract). An attempt budget replaces a wall-clock cutoff only when the operator says so.
   - (b) long job → use the owning workflow's supported background path (a harness background task with a surviving completion notification; where the host kills children, a detached session with log and `.done` marker as Kickstart already prescribes), capture logs while it runs, and hand the wait to `/handsfree`. The skill points to those contracts and defines no new one.
   - (c) red result → **diagnose before retry**: capture failing logs, run the examination on the cause, spend another attempt only if something changed; two identical reds in a row means stop and report; large or unclear cause → `/workhorse`.
   - (d) retry approval → ask the operator **once** for a bounded retry budget ("up to N attempts; stop after 2 consecutive reds failing the same suites"). The operator owns the override; it is applied through the workflow owner's supported reservation path (for the publish cap, the booking command only, never the gate or test commands themselves, since a leaked cap breaks the gate: #1734), and recorded in the run record or issue by the operator or the owning orchestrator. Otherwise `/todo-list` to park the blocked item and continue the rest.
   - (e) child waiting → verify it has a wake source (a background task that will notify) or nudge it once; reuse Flywheel's verified continuation.
   - (f) scope creep → `/laser-focus` (release target), `/sanity-check` (one blocker's necessity).
   - (g) no-progress loop → `/unstuck`.
4. Emit a short receipt: stall class, deciding evidence, the one move taken, and what would have caught it earlier.

Alternatives considered: extend `/unstuck` (rejected by the operator; recorded above); a standalone duplicate of `/unstuck` (rejected: overlap). Rollback: delete the folder and the `ARCHITECTURE.md` row.

## 4. Acceptance & Non-Goals

- [ ] `skills/1-hourly/anti-stall/SKILL.md` exists with frontmatter (name equals folder, description with trigger phrases), and passes the existing checks: `python3 mini/skills/skill-viewer/scripts/list_skills.py --root .` (or `bash test/gh589-skill-viewer.sh`) and `bash test/path-integrity.sh`. Note neither runs in the Tier-1 `small` route (`utils/ci-route.sh:38`), so they are run by hand and recorded.
- [ ] `ARCHITECTURE.md` Skills Index has the new `1-hourly` row, keeping parity with the folder.
- [ ] The skill text names all five stall classes, the precedence order, and routes each to a named existing skill or contract, with `/triangulate` as the single examination step (with its Step 0 exit).
- [ ] Every referenced in-repo skill resolves to a real path via relative or `blob/development/` links.
- [ ] Retry-budget wording: an operator-owned, bounded approval, applied only through the owner's reservation path; the skill never raises a cap or passes an override flag on its own initiative, and never uses `--no-verify` or `XYZ_SKIP_PREPUSH`. An operator-authorized override per `AGENTS.md:344-347` is allowed.
- [ ] Manual walkthrough (no new test, GH-831; record under `TESTS-RESULTS/` per the existing convention, citing GH-589): replay the five Run D stalls plus one multi-class case against the skill text and record that each lands on exactly one route.
- [ ] Under 150 lines; no scripts; no new suite or registry entry.

**What it's not (non-goals):**
- Not an edit to `/unstuck`, and not a new self-firing tripwire.
- Not a change to attempt accounting, caps or gates; a retry budget is an operator approval applied through the existing reservation path, not new code.
- Not a new definition of detached jobs, deadlines or child-session handoff; those stay with Kickstart and Flywheel.
- Not a fix for the leaked-environment gate failure (#1734) or the `jog-queue` flake (#1736).
- Not a change to personal installs of `/finish-line` or `/stay-focused`.
- Deferred, not rejected: a tripwire in `/unstuck` for "ended a turn waiting with no wake source" could follow once this router proves useful.

Recon: 977cbdf55 · base: development@977cbdf55 · review: consult (Codex + Agy) done; dispositions in the first comment

Related: #1719 (Flywheel Run D), #1734, #1736, #1727.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

## First comment (consult dispositions)

## Consult dispositions (Codex + Agy, EGM comprehension lens, both verdicts "changes requested" on the first draft)

Both advisors independently paraphrased the proposal correctly (a thin, manual `/anti-stall` router that classifies a stall, examines it with `/triangulate`, and routes to one existing skill or bounded pre-approval) and both confirmed it is **not redundant** with `/unstuck` (verified: no `/triangulate` call and no rules for detaching jobs, retry budgets or clock gaps).

| # | Finding | Severity | Disposition |
|---|---|---|---|
| 1 | Scope-creep route used `/finish-line`; the repo retired it for `/laser-focus` in GH-1585 | Blocking | Accepted. Route is now `/laser-focus` (+ `/sanity-check`); `/finish-line` appears only as a retired personal alias. Operator confirmation requested for this adjustment. |
| 2 | Missing mandatory `ARCHITECTURE.md` Skills Index row | Blocking | Accepted. Added to Seams and Acceptance. |
| 3 | AC 4 banned "force flags" outright, contradicting the operator-override rule at `AGENTS.md:344-347` | Blocking | Accepted. Ban is now on the skill acting unilaterally; operator-authorized overrides allowed; `--no-verify` and `XYZ_SKIP_PREPUSH` stay banned. |
| 4 | Retry budget must go through the workflow owner's reservation path (`gate_receipt.py attempt-start` reads `LANE_MAX_ATTEMPTS`); a run-record note alone does not change what the reservation admits | Blocking | Accepted. Route (d) now says: applied through the owner's reservation path for the booking command only, recorded by the operator or owning orchestrator. |
| 5 | Preserve the governing deadline and the owner's detached-job and completion contract (Kickstart) | Blocking | Accepted with one adjustment: an attempt budget replaces a wall-clock cutoff only when the operator says so (it did in Run D). Routes (a) and (b) now point to Kickstart and Flywheel instead of defining their own. |
| 6 | One-route walkthrough not executable: overlapping classes, duplicate examination | Blocking | Accepted. Added a precedence order and made `/triangulate` the single examination step. |
| 7 | AC 1 named no real checks | Blocking | Accepted. Named `list_skills.py`, `test/gh589-skill-viewer.sh`, `test/path-integrity.sh`; noted they do not run in the Tier-1 `small` route. |
| 8 | Mandatory `/triangulate` conflicts with its own Step 0 fast exit for mechanical stalls | Optional | Accepted. Routing honors the Step 0 exit. |
| 9 | Wording drift ("five classes" vs "four gaps"; "no state writes" vs "run record") | Optional | Accepted. Clarified in Context and Sketch. |
| 10 | Name GH-589 in acceptance; keep the GH-831 manual-replay convention | Optional | Accepted. |

Rejected: none. Skipped as out of scope: none.

