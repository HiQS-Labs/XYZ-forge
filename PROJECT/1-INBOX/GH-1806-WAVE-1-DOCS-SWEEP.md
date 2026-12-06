---
gh_issue: 1806
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1806
title: "Wave 1 sweep: stale status tables in three docs, two inherited broken links, plus GH-1751 doc addenda"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-05
updated: 2026-12-05
owner: PDDA docs owner (PROJECT/2-WORKING, PROJECT/3-COMPLETED) and relay-automation README owner
doc_type: documentation
effort: 1
complexity: 1
risk: 1
phases: 1
ratings_provisional: true
goal: "Bring the three Wave 1 doc status tables in line with recorded merge evidence, fix the two inherited broken links in relay-automation/README.md, and correct the stale GH-1751 doc status/row-ID addenda."
rating: "pri/sev/appeal/effort 45/40/50/85 · calc 220"
rating_ovr:
is_manual_override: false
---

# GH-1806 · Wave 1 docs sweep fixes

## Status

| What was just completed | What's next |
|---|---|
| Verified all five issue-named defects plus both evaluator addenda at the sweep baseline: three stale status tables (GH-1777 line 17, GH-1778 line 17, GH-1782 line 19), two inherited broken links (relay-automation/README.md lines 5 and 26, both targets absent), the invalid ledger row citations in the GH-1751 doc (lines 27/74; 0 hits in releases.sql, live row rmi-01M8ZC3EN4N3PMGWMA61E260V0) and the stale GH-1751 status table/front-matter (PR #1801 merged 2026-12-04). Probe patterns confirmed to hit on the baseline; artifact list limited to the five named files. | Builder edits the five docs: update each status table to the recorded merge facts (PRs #1779, #1781, #1784, #1801 all merged), remove or repoint the two dead README links, and correct the GH-1751 row ID and front-matter status. Then run the PDDA docs gate and record a manual link-target existence check under TESTS-RESULTS/2026-12-05+GH-1806/ with provenance.jsonl (GH-831: no new suite). |

## Recon Map

Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024` by a `/10days` prepare-only
sweep. Research receipt: `TESTS-RESULTS/2026-12-05+GH-1806/research/GH-1806.md`.

### Current behavior and boundaries

`PROJECT/2-WORKING/GH-1777-DURABLE-WORKFLOW.md:17` — status table 'What's next' cell still says 'Final hooked publication and hosted checks; awaiting merge afterward' while line 73 records 'PR #1779 merged 2026-12-04'; issue scope: only the status table changes, #1777 stays OPEN. `PROJECT/3-COMPLETED/GH-1778-T3-ALL-PROJECTS.md:17` — still says 'PR #1781 open ... await merge'; PR #1781 merged (merge commit e89de106e). `PROJECT/3-COMPLETED/GH-1782-FINAL-VERIFICATION.md:19` — 'What's next' still 'Exact-head gate and PR publication'; PR #1784 published and merged (7fc95de82). `relay-automation/README.md:5` links to `PROJECT/1-INBOX/EXP-AUTOMATION/PROPOSAL-AUTOMATION.md` — the whole `PROJECT/1-INBOX/EXP-AUTOMATION/` directory is absent (file last seen at 2f9b99597); line 26 links to `decisions/2026-06-15-unattended-agent-containment.md` — absent from decisions/ (last seen at d8d856ec3); both broken on the range base (inherited, per the issue). Addenda (evaluator, verified): `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md:27` and `:74` cite ledger row `rmi-01M8X7TQ0JV6APRQAMJ8E0W3NK` — 0 occurrences in releases.sql; live #1751 row is `rmi-01M8ZC3EN4N3PMGWMA61E260V0` (re-registered 2026-12-04), so the line-74 `roadmap update --gid ...` step would fail today; same doc's status table (line 23) and front-matter status (line 5, 'Active — Plan QA (Option B diff, Round 2)') predate final QA and the merge of PR #1801 on 2026-12-04 (91d233306) which the doc's own Merge evidence section records. Also verified, parent-decision: GH-1777 doc line 27 cites `rmi-01M8WS5Z2QQYFP17MTP0RGPHK8` — dead today; live row `rmi-01M8Z6JTDY78ZBVTEAH01E9GH4` — but the issue says 'only the status table changes' for that doc.

## Acceptance

The issue has no acceptance section. These criteria are derived from its ask by the sweep and need confirmation before execution.

- [ ] PROJECT/2-WORKING/GH-1777-DURABLE-WORKFLOW.md line 17 no longer 'lists publication and merge as upcoming'; the issue is still open and 'only the status table changes'.
- [ ] PROJECT/3-COMPLETED/GH-1778-T3-ALL-PROJECTS.md line 17 no longer 'says the PR is open and awaiting merge'.
- [ ] PROJECT/3-COMPLETED/GH-1782-FINAL-VERIFICATION.md line 19 no longer 'lists the gate and publication as next'.
- [ ] relay-automation/README.md line 5 no longer links to the missing PROJECT/1-INBOX/EXP-AUTOMATION/PROPOSAL-AUTOMATION.md, and line 26 no longer links to the missing decisions/2026-06-15-unattended-agent-containment.md.
- [ ] Docs only: 'None affects behavior' — every edited path is a documentation file; the PDDA docs gate (utils/pdda/pdda.sh run) passes on the edited docs.
- [ ] Addenda: PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md cites no nonexistent ledger row ID and its status table/front-matter no longer list completed work (PR #1801 merged) as next.

## PRS

Ledger selection `rmi-01M94HZR5R9FCH5V0H9X1Y4360` · rated **45/40/50/85** · no override.
Read back from the ledger after pickup. `ratings_provisional: true` keeps this row out of automatic selection until the rating is confirmed.

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "85b517e965002bab422dd7e95579fedb06564024",
  "gate": "utils/pdda/pdda.sh run",
  "fix_probes": [
    {
      "type": "grep_present",
      "path": "PROJECT/2-WORKING/GH-1777-DURABLE-WORKFLOW.md",
      "pattern": "awaiting merge afterward"
    },
    {
      "type": "grep_present",
      "path": "PROJECT/3-COMPLETED/GH-1778-T3-ALL-PROJECTS.md",
      "pattern": "PR #1781 open"
    },
    {
      "type": "grep_present",
      "path": "PROJECT/3-COMPLETED/GH-1782-FINAL-VERIFICATION.md",
      "pattern": "Exact-head gate and PR publication"
    },
    {
      "type": "grep_present",
      "path": "relay-automation/README.md",
      "pattern": "PROPOSAL-AUTOMATION\\.md\\]\\("
    },
    {
      "type": "path_absent",
      "path": "PROJECT/1-INBOX/EXP-AUTOMATION/PROPOSAL-AUTOMATION.md"
    },
    {
      "type": "grep_present",
      "path": "relay-automation/README.md",
      "pattern": "decisions/2026-06-15-unattended-agent-containment\\.md"
    },
    {
      "type": "path_absent",
      "path": "decisions/2026-06-15-unattended-agent-containment.md"
    },
    {
      "type": "grep_present",
      "path": "PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md",
      "pattern": "rmi-01M8X7TQ0JV6APRQAMJ8E0W3NK"
    },
    {
      "type": "grep_present",
      "path": "PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md",
      "pattern": "and open PR"
    },
    {
      "type": "grep_present",
      "path": "PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md",
      "pattern": "^status: Active — Plan QA"
    },
    {
      "type": "grep_present",
      "path": "PROJECT/2-WORKING/GH-1777-DURABLE-WORKFLOW.md",
      "pattern": "rmi-01M8WS5Z2QQYFP17MTP0RGPHK8"
    }
  ],
  "artifacts": [
    "PROJECT/2-WORKING/GH-1777-DURABLE-WORKFLOW.md",
    "PROJECT/3-COMPLETED/GH-1778-T3-ALL-PROJECTS.md",
    "PROJECT/3-COMPLETED/GH-1782-FINAL-VERIFICATION.md",
    "relay-automation/README.md",
    "PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md"
  ],
  "remediation": {
    "source": "issue#1806",
    "criteria": "Docs-only cleanup: status tables match recorded merge evidence, no broken or dead link targets remain, ledger row citations resolve; none affects behavior."
  },
  "lanes": {
    "agy_safe": [
      "PROJECT/2-WORKING/GH-1777-DURABLE-WORKFLOW.md",
      "PROJECT/3-COMPLETED/GH-1778-T3-ALL-PROJECTS.md",
      "PROJECT/3-COMPLETED/GH-1782-FINAL-VERIFICATION.md",
      "relay-automation/README.md",
      "PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md"
    ],
    "orchestrator_only": []
  }
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Phase 1

- [ ] Edit PROJECT/2-WORKING/GH-1777-DURABLE-WORKFLOW.md line 17: rewrite the 'What's next' cell so it no longer lists final hooked publication/hosted checks or 'awaiting merge afterward'; PR #1779 merged 2026-12-04 per the doc's own Merge evidence (line 73). Leave #1777 open; touch only the status table (issue scope).
- [ ] Edit PROJECT/3-COMPLETED/GH-1778-T3-ALL-PROJECTS.md line 17: replace 'PR #1781 open ... await merge' with the merged fact (PR #1781 merged, merge commit e89de106e, 2026-12-04).
- [ ] Edit PROJECT/3-COMPLETED/GH-1782-FINAL-VERIFICATION.md line 19: replace 'Exact-head gate and PR publication' with the merged fact (PR #1784 published and merged, merge commit 7fc95de82, 2026-12-04).
- [ ] Edit relay-automation/README.md line 5: remove the sentence or repoint the link — target PROJECT/1-INBOX/EXP-AUTOMATION/PROPOSAL-AUTOMATION.md no longer exists (file last seen at 2f9b99597); prefer removing/rewording over restoring deleted files.
- [ ] Edit relay-automation/README.md line 26: repoint the containment-contract link to an existing doc (candidate: PROJECT/3-COMPLETED/GH-661-662-682-RELAY-CONTAINMENT.md) or reword the sentence; current target absent since d8d856ec3.
- [ ] Edit PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md: update front-matter status (line 5) and status table (line 23) to reflect final QA passed and PR #1801 merged 2026-12-04 (the doc's own Merge evidence records it); correct the invalid row ID at lines 27 and 74 to the live row rmi-01M8ZC3EN4N3PMGWMA61E260V0.
- [ ] Parent decision before build: include or defer the GH-1777 doc line 27 row-ID correction (rmi-01M8WS5Z2QQYFP17MTP0RGPHK8 is dead; live row rmi-01M8Z6JTDY78ZBVTEAH01E9GH4) — the issue scopes that doc to 'only the status table changes'.
- [ ] Gate: run utils/pdda/pdda.sh run (targeted: utils/pdda/pdda.sh status-table) on the edited docs; all must pass.
- [ ] Manual check (GH-831: no new suite): grep relay-automation/README.md for the two dead link targets and test -e every remaining repo-relative markdown link target in the five edited files; record output under TESTS-RESULTS/2026-12-05+GH-1806/ with provenance.jsonl; retain provenance.jsonl in the same PR (GH-430).
- [ ] No CHANGELOG entry (principle 8: trivial reversible docs work); docs only — 'None affects behavior' per the issue.
