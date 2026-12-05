---
title: Deploy-day run sheet in the /yesterday-today morning run
status: Complete
created: 2026-11-25
updated: 2026-12-05
owner: Noel Saw
branch: docs/XYZ-forge-gh1612-run-sheet-2026-11-25
gh_issue: 1612
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1612
doc_type: feature
complexity: 1
risk: 1
effort: 1
phases: 1
non_goals:
  - Scripts, helper code, a new skill or a new subsystem (prompt-only edit of one existing skill)
  - Restating any deploy procedure (link the repo's own deploy docs instead)
  - Executing, approving or scheduling any deploy step, or any server access
  - Installing or deploying the skill
goal: >
  On a deploy day, the morning ledger refresh puts one run sheet at the top of today's ledger:
  one row per step, gates first, each with a named owner, a planned time, an exact method,
  what a pass looks like and what stops the deploy. Gates missing any of these become
  questions. On a day with no deploy the skill adds nothing.
---

# GH-1612 — Deploy-day run sheet in `/yesterday-today`

## Status

| What was just completed | What's next |
|---|---|
| Complete. PR #1613 merged 2026-12-03 and the two step 5a wording fixes landed in PR #1808; the operator closed #1612 as completed on 2026-12-04. History: plan QA Approved (Codex, round 3); final QA ran 3 rounds (the cap) and ended Escalated, with round 3's two findings fixed in step 5a and smoked but not re-reviewed (A4 stays unticked below: the operator closed the issue without a further review round). | Nothing. The earlier "PR stays a DRAFT" status is superseded by the merge and the closure. |

## Requirement (operator brief, 2026-11-25)

"Add the short run sheet for any deploy day every morning." Seven lessons, encoded briefly and generically:
(1) a gate with no owner, time and method is a morning question, not prose, including who deploys, who gives the go-ahead and when, and who does after-deploy checks (also a late-evening one);
(2) test each step against the real code and target environment first, and a step from an older checklist is a claim;
(3) check access early (sign-ins, VPN, Docker, disk) and name the fallback machine;
(4) a pass is evidence, not absence;
(5) some checks only count right before the deploy, so use a timer and rehearse the method early;
(6) known review findings per included PR are listed once with grade and who accepted them, and a new finding is first compared with earlier reviewer views;
(7) read-only by default, the sheet is a plan and never an approval, server writes need explicit per-action approval and backups first.

Constraints: about 20 to 30 added lines, file under about 140 lines, plain English, repo-agnostic, generic examples only, no client, product, people, host or private-link names, no new tests or scripts (GH-831), one validator-checklist line in step 8.

## Rating rationale (2026-11-25)

`rated 30/10/50/90` (pri/sev/appeal/effort).

- **Severity 10.** Without it the skill still works; the cost is deploy gates left as prose. No data is lost.
- **Priority 30.** Direct operator ask, used on deploy mornings; not urgent.
- **Appeal 50.** Neutral; none supplied.
- **Effort 90.** About 30 added lines in one `SKILL.md`.
- **Recurrence.** Windows 2026-11-11 to 2026-11-25 versus 2026-10-28 to 2026-11-10: one operator-reported incident class (an unplanned gate found on a deploy day); the earlier window is unknown. Trend unknown.

## Recon (base `b479f74e0`)

- **Subsystem extended:** `skills/2-daily/yesterday-today/SKILL.md` (107 lines, merged in PR #1602). Its morning flow is steps 1-9; step 5 already collects the live state of every open PR in the ledger, step 7 writes today's body, step 8 holds the validator checklist (items 1-5).
- **Existing deploy docs:** deploy procedure belongs to each target repo's own docs; the skill links them by reference and names the step. No deploy procedure is restated.
- **Overlap:** `daily-planner` (per-operator claim comments) and `todo-list` do not own a deploy run sheet; nothing similar exists (`prior_art_recon.py` found only this issue).
- **Registration:** the `ARCHITECTURE.md` Skills Index row for `yesterday-today` stays accurate; no catalog edit.
- **Gate route:** a single `skills/2-daily/*/SKILL.md` edit plus docs is the docs route (`utils/ci-route.sh`), confirmed before the push.

## Preflight bet

- **Outcome sought.** Deploy-day gates are planned or loudly flagged each morning, and a "pass" always carries evidence.
- **Smallest viable bet.** A new step 5a (about 25 lines) between "live state of every PR" and "classify", one sentence in step 7 putting the sheet first, one validator line in step 8. Not built: a template file, a script, a deploy checker.
- **Alternatives rejected.** A separate `/deploy-day` skill (the trigger is the morning ledger refresh and a second skill would split it); a template file (more surface than prose rows).
- **Rollback.** Revert the commit; the skill is not installed by this change.

## Plan

1. Edit `skills/2-daily/yesterday-today/SKILL.md`: add step `5a. Deploy-day run sheet` with the six row columns and the seven lessons as short bullets; add "run sheet first" to step 7; add one validator line (item 6) to step 8. Keep numbering of steps 6-9 unchanged. Trim elsewhere if the file would pass about 135 lines.
2. Smoke (GH-1088): run the full drafting flow of A4 below, from the consumer entry point, on fictional ledgers; record under `TESTS-RESULTS/2026-11-25+GH-1612/`.
3. Final relay QA (Codex via relay-xyz), then the single push through the pre-push gate (attempt budget 2, reserved) and PR against `development`.

## Draft wording (step 5a, to be inserted after step 5)

```
## 5a. Deploy-day run sheet (only when a deploy is planned today)

Applies when yesterday's ledger, today's ledger or a linked deploy checklist plans a deploy
today; otherwise add nothing. Read today's side from the same first read of today's body that
step 7 uses as its baseline, and recompute if step 7 redrafts from a newer read. The sheet is
the first section of today's body. Link the repo's deploy docs; do not restate a procedure.

One row per step, gates first (go-ahead, deploy, after-deploy checks): step | named owner |
planned time | exact method (where it runs, with which access) | what a pass looks like |
what stops the deploy.

- A gate missing any field (above all owner, time or method) is not planned. Ask it as a morning
  question, never carry it as prose: who deploys, who gives the go-ahead and when, who does the after-deploy checks
  (a late-evening one too).
- Check each step against the real code and the target environment using what is recorded: the
  repo, the PR, a deploy log. Example: a staging config change is valid only if the code running
  there supports it; that host's recorded commit says what runs. A step copied from an older
  checklist is a claim, not a fact. If only a read or run on the host could settle it, ask it as
  a question and plan it as an owner's step; this skill makes no host read.
- Check access early (sign-ins, VPN, Docker, free disk) and name the fallback machine in the row.
- A pass is evidence, not absence: each check says what it must have seen (row counts, named
  items), so a query that matched nothing cannot read as "all on".
- Some checks only count right before the deploy. Put a timer on them and say why in the row;
  plan an early rehearsal of the method as its own row.
- List known review findings on every included PR once, with grade and who accepted each. A new
  finding: first see whether a reviewer already considered it.
- Read-only by default. The sheet is a plan, never an approval: any later server write needs the
  operator's explicit approval for that action, with backups made first.
```

Final QA changed the wording in four places; the skill is canonical: the row-spec sentence says "six columns" and "Gate rows first ..., then support rows ..., each in time order"; the no-deploy rule reads "otherwise add nothing (no section, question or note)"; the timer bullet says "set for just before the deploy itself (not the earlier go-ahead)"; item 6 of step 8 is one line.

Step 7 gains one clause ("a run sheet from step 5a goes first and is recomputed on a redraft"). Step 8 gains item 6: "If a deploy is planned, is the run sheet first, one row per step with owner, time, method, pass evidence and stop condition, gates missing a field asked as questions, and no approval implied? On a no-deploy day, was nothing added?"

## Acceptance

Simplified after final QA escalated (the original A1-A6 scripted checks were more machinery than a 30-line prompt edit needs; they are in git history at `90c4bed52`). Manual, recorded under `TESTS-RESULTS/2026-11-25+GH-1612/` (GH-831).

- [x] A1 The skill's step 5a carries the six columns, gate rows first, the no-deploy "add nothing" rule, the baseline link, one bullet per lesson 1-7, plus step 7's clause and step 8 item 6; 30 added lines, 136 total, steps 1-9 keep their numbers. Observation: the diff itself.
- [x] A2 One smoke run from the consumer entry point on a fictional deploy-day ledger (`smoke-deploy-day.md`): one six-column sheet first, gate rows first, every incomplete gate's missing fields asked, the rehearsal matches the timed check, nothing published.
- [x] A3 One `rg` privacy check over the skill and the evidence folder: 0 matches.
- [ ] A4 Delivery: independent review approves the final artifact. Not met: final QA escalated at the cap, and the last two fixes were not re-reviewed, so the PR stays a draft.

## Verification

Docs route: `utils/pdda/pdda.sh run`, the two existing suites, then the push, whose hook decides the real route from the changed paths. No new suite or registry entry; checks are manual and recorded under `TESTS-RESULTS/` with provenance.

## Risks

- A sheet read as a go-ahead → the text says "plan, never an approval" and server writes need per-action approval and backups first.
- The file grows past its size budget → trim existing prose, not the new rows.

## Merge evidence

- commit 036ad9682c36 landed 2026-12-02 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Merge evidence

- PR #1613 merged 2026-12-03 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
- PR #1808 merged 2026-12-05 (step 5a wording fixes). Issue #1612 closed as completed by the operator on 2026-12-04, so the doc moved to `PROJECT/3-COMPLETED` in the closeout reconcile; the two "linked issue still OPEN" notes above describe the state at their dates.

## Follow-up: two wording fixes in step 5a (Flywheel OL-19 run, 2026-12-04)

Source: issue #1612 comment of 2026-12-03T02:04Z (PR #1613 re-test, supervisor QA, Dec 2), recon at base `1ae2f36d45c2b1ff8c2ece6e8cec4feb9350109e`. Prompt-only wording in `skills/2-daily/yesterday-today/SKILL.md`; no behaviour beyond what step 5a already describes, and no widening of execution authority (the sheet stays "a plan, never an approval").

1. **Line 68 (moderate).** After "plans a deploy today" add "and today's ledger has not cancelled or moved it to another day", so a deploy planned in yesterday's ledger or a linked checklist but cancelled today cannot yield a stale sheet.
2. **Lines 69-70 (minor).** In the recompute sentence say "recomputed on a redraft, dropping any prior sheet if no deploy is planned today".

Not in scope: the step 7 "Changed: ... redraft, check again, or stop" wording the same comment calls pre-existing and out of the two asks; park it, do not edit it here.

### Acceptance (follow-up)

- [ ] F1 Line 68 states that a deploy cancelled or moved by today's ledger yields no sheet.
- [ ] F2 The recompute sentence drops any prior sheet when no deploy is planned today.
- [ ] F3 Only those two sentences change in `SKILL.md`; the file stays at or under 140 lines; no new file, script or test (GH-831); no approval or execution wording added.
- [ ] F4 An independent Codex relay review attested on the final head approves the SKILL.md edit.

## Swarm Preflight Contract

```json
{
  "target": { "repo": ".", "ref": "development" },
  "gate": "bash utils/pdda/pdda.sh run",
  "prepared_commit": "1ae2f36d45c2b1ff8c2ece6e8cec4feb9350109e",
  "fix_probes": [
    { "type": "grep_absent", "path": "skills/2-daily/yesterday-today/SKILL.md", "pattern": "has not cancelled or moved it" },
    { "type": "grep_absent", "path": "skills/2-daily/yesterday-today/SKILL.md", "pattern": "dropping any prior sheet" }
  ],
  "artifacts": [
    "skills/2-daily/yesterday-today/SKILL.md"
  ],
  "remediation": {
    "source": "issue#1612",
    "criteria": "skills/2-daily/yesterday-today/SKILL.md step 5a line 68 says a deploy planned by yesterday's ledger or a linked checklist counts only if today's ledger has not cancelled or moved it to another day, and its recompute sentence says a redraft drops any prior sheet if no deploy is planned today; nothing else in the file changes, the file stays at or under 140 lines, and no approval or execution authority wording is added."
  },
  "lanes": {
    "agy_safe": [],
    "orchestrator_only": [
      "skills/2-daily/yesterday-today/SKILL.md"
    ]
  }
}
```

## Merge evidence

- PR #1808 merged 2026-12-05 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
