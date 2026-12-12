---
gh_issue: 1846
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1846
title: "Increase task-sync T3 snapshot target limit from 10 to 15 and align the skill text"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-05
updated: 2026-12-05
owner: task-sync skill maintainer (skills/3-weekly)
doc_type: feature
effort: 1
complexity: 1
risk: 2
phases: 1
ratings_provisional: true
goal: "Raise the T3 snapshot target budget from 10 to 15 in adapters/t3.py and align the three budget phrases in SKILL.md, keeping every other snapshot safeguard."
rating: "pri/sev/appeal/effort 40/15/50/95 · calc 200"
rating_ovr:
is_manual_override: false
---

# GH-1846 · T3 target limit 15

## Status

| What was just completed | What's next |
|---|---|
| Read-only recon at the prepared commit: located the single code bound (adapters/t3.py:238), the three skill-text mentions (SKILL.md:98/109/114), confirmed no test or fixture pins the number, confirmed the GH-1712 manual probe stays green, and confirmed the bug present today (grep counts 1 / 3 / 0). | Builder raises the bound to 15 and rewrites the three phrases, then witnesses the 15-accept/16-reject red control as a manual check under TESTS-RESULTS/2026-12-05+GH-1846/ with provenance.jsonl and replays the committed GH-1712 probe; a valid plan review must run first (the prior relay approval is invalid: review-body-rewritten, exit 4). |

## Recon Map

Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024` by a `/10days` prepare-only
sweep. Research receipt: `TESTS-RESULTS/2026-12-05+GH-1851/research/GH-1846.md`.

### Current behavior and boundaries

`skills/3-weekly/task-sync/scripts/adapters/t3.py:238` holds the only numeric bound, inside the `normalize_snapshot` validation chain: `... not isinstance(selected, list) or len(selected) > 10 or any(...) ...` — exceeding 10 raises `ValueError`, surfaced as `AdapterError('invalid or incomplete snapshot')` (t3.py:277). The skill text pins the same budget in three places: `skills/3-weekly/task-sync/SKILL.md:98` "successive batches of at most ten; the ten-target budget is per snapshot, not per request.", `:109` "...and at most ten explicit target IDs.", `:114` "Within the ten-target budget prioritize the caller and recent activity candidates." Safeguards to keep, all verified present: the bounded capture `not 1 <= len(pages) <= 5` (t3.py:238) and 300-second freshness window (t3.py:51); `recheck` caller/project/environment binding (t3.py:280-295); the read-only planner guard `'T3 is read-only; use native tools'` (t3.py:304). No suite under `test/` covers the adapter; no fixture pins the number; `t3_spike.py` has no bound of its own. Baseline grep counts: `len(selected) > 10` = 1 in t3.py, ten-phrases = 3 in SKILL.md, `len(selected) > 15` = 0. Note: `TESTS-RESULTS/2026-12-02+GH-1778/manual-check.md:31` embeds an assertion that SKILL.md contains the literal phrase `successive batches of at most ten`; that artifact is retained history — a verbatim replay failing after the wording change is expected, not a defect.

## Acceptance

The issue has no acceptance section. These criteria are derived from its ask by the sweep and need confirmation before execution.

- [ ] Increase the task-sync T3 snapshot target limit from 10 to 15: normalize_snapshot accepts a snapshot with exactly 15 selected_thread_ids and rejects one with 16.
- [ ] Keep the existing bounded capture, recheck, and native rename safeguards: the at-most-five list-pages bound, the 300-second freshness window, recheck's caller/project/environment binding, and the read-only planner guard are unchanged.
- [ ] Update the skill instructions to match: SKILL.md lines 98, 109 and 114 state a fifteen-target budget and contain no 'ten' budget phrases.

## PRS

Ledger selection `rmi-01M94J3HS7F5N6D1WW53FYZ3Q9` · rated **40/15/50/95** · no override.
Read back from the ledger after pickup. `ratings_provisional: true` keeps this row out of automatic selection until the rating is confirmed.

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "85b517e965002bab422dd7e95579fedb06564024",
  "gate": "python3 -B TESTS-RESULTS/2026-11-29+GH-1712/probe.py",
  "fix_probes": [
    {
      "type": "grep_present",
      "path": "skills/3-weekly/task-sync/scripts/adapters/t3.py",
      "pattern": "len\\(selected\\) > 10"
    },
    {
      "type": "grep_present",
      "path": "skills/3-weekly/task-sync/SKILL.md",
      "pattern": "batches of at most ten|and at most ten explicit target|Within the ten-target budget prioritize"
    },
    {
      "type": "command",
      "cmd": "python3 -I -B -c 'import copy, sys\nfrom datetime import datetime, timezone, timedelta\nsys.path.insert(0, \"skills/3-weekly/task-sync/scripts\")\nimport core\nfrom adapters.t3 import normalize_snapshot\nnow = datetime.now(timezone.utc)\nat = (now - timedelta(hours=1)).isoformat()\ndef snap(n):\n    ids = [\"t%d\" % i for i in range(n)]\n    rows, reads = [], {}\n    for i, tid in enumerate(ids):\n        row = dict(threadId=tid, projectId=\"project\", title=\"Review task %d\" % i, latestRunId=\"run%d\" % i,\n                   parentThreadId=None, relationshipToParent=None, status=\"completed\")\n        rows.append(row)\n        detail = dict(row, runCount=1, archived=False, activeRunId=None, titleRegeneration=None)\n        run = dict(runId=\"run%d\" % i, ordinal=5, requestedAt=at, startedAt=at, completedAt=at)\n        item = dict(position=0, type=\"user_message\", visibility=\"local\", sourceThreadId=tid, updatedAt=at)\n        reads[tid] = [dict(request=dict(environmentId=\"environment\", threadId=tid, view=\"messages\", limit=100,\n                                        maxCharsPerItem=1, runLimit=5),\n                           response=dict(thread=detail, recentRuns=[run], items=[item], nextPosition=0, hasMore=False))]\n    return dict(captured_at=now.timestamp(), environment_id=\"environment\", selected_thread_ids=ids,\n                list_pages=[dict(request=dict(environmentId=\"environment\", includeSubagents=False, cursor=0, projectId=\"project\"),\n                                 response=dict(projectId=\"project\", currentThreadId=\"self\", total=n, threads=rows, nextCursor=None))],\n                reads=reads)\ndef accepted(snapshot):\n    try:\n        normalize_snapshot(snapshot, \"self\")\n        return True\n    except core.AdapterError:\n        # the adapter refused the snapshot (it wraps the ValueError of the limit check);\n        # anything else is a real fault and must surface\n        return False\n# one fixture: the sixteen-target snapshot, and the same snapshot without its sixteenth target\nfull = snap(16)\nminus = copy.deepcopy(full)\nlast = minus[\"selected_thread_ids\"].pop()\nminus[\"list_pages\"][0][\"response\"][\"threads\"] = [r for r in minus[\"list_pages\"][0][\"response\"][\"threads\"] if r[\"threadId\"] != last]\nminus[\"list_pages\"][0][\"response\"][\"total\"] = 15\nminus[\"reads\"].pop(last)\na, b = accepted(minus), accepted(full)\nprint(\"same fixture without its sixteenth target accepted:\", a, \"| with the sixteenth target rejected:\", b)\nsys.exit(0 if (a and not b) else 1)'",
      "expect_nonzero": true
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1846/provenance.jsonl"
    }
  ],
  "artifacts": [
    "skills/3-weekly/task-sync/scripts/adapters/t3.py",
    "skills/3-weekly/task-sync/SKILL.md",
    "TESTS-RESULTS/2026-12-05+GH-1846/provenance.jsonl"
  ],
  "remediation": {
    "source": "issue#1846",
    "criteria": "normalize_snapshot accepts exactly 15 selected_thread_ids and rejects 16, all other snapshot safeguards unchanged, and SKILL.md's budget wording says fifteen."
  },
  "lanes": {
    "agy_safe": [
      "skills/3-weekly/task-sync/scripts/adapters/t3.py",
      "skills/3-weekly/task-sync/SKILL.md",
      "TESTS-RESULTS/2026-12-05+GH-1846/provenance.jsonl"
    ],
    "orchestrator_only": []
  },
  "artifacts_new": [
    "TESTS-RESULTS/2026-12-05+GH-1846/provenance.jsonl"
  ]
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Effective writable scope (from the preflight dry-run)

Preflight adds covering tests and helpers it infers to the lane's writable paths (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`) and hands them to the builder lane. They are listed here so the full set is visible when artifacts and lanes are verified. This capture does not approve editing them: a lane that needs to change one stops for a contract refresh.

| Lane | Paths |
|---|---|
| Declared, agy_safe | `skills/3-weekly/task-sync/scripts/adapters/t3.py` `skills/3-weekly/task-sync/SKILL.md` `TESTS-RESULTS/2026-12-05+GH-1846/provenance.jsonl` |
| Declared, orchestrator_only | none |
| Declared, builder lane | none |
| Added by preflight, not approved | none |

## Phase 1

- [ ] Edit skills/3-weekly/task-sync/scripts/adapters/t3.py line 238: change len(selected) > 10 to len(selected) > 15; change nothing else on the line (string checks, dedupe check, and the not 1 <= len(pages) <= 5 bound stay).
- [ ] Edit skills/3-weekly/task-sync/SKILL.md lines 98, 109 and 114: replace the three 'ten' budget phrases with fifteen-target wording; touch no other lines.
- [ ] Witness receipt (required): TESTS-RESULTS/2026-12-05+GH-1846/provenance.jsonl cites the contract's boundary probe, which takes one sixteen-target snapshot and the same snapshot without its sixteenth target, and passes only when the smaller is accepted and the full one refused. Baseline reading: both rejected (seen in this sweep). The committed gate TESTS-RESULTS/2026-11-29+GH-1712/probe.py never tests the limit, so the gate alone does not prove this change. Done means the gate passes and the receipt exists; its last line is a JSON record whose "result" is "PASS".
- [ ] Replay the committed gate from the repo root: python3 -B TESTS-RESULTS/2026-11-29+GH-1712/probe.py must exit 0 and the same command with --red must exit 1, before and after the change.
- [ ] Do not edit TESTS-RESULTS/2026-12-02+GH-1778/manual-check.md, TESTS-RESULTS/2026-11-29+GH-1712/*, PROJECT/3-COMPLETED/GH-1778-T3-ALL-PROJECTS.md or PROJECT/3-COMPLETED/GH-1724-T3-ACTIVE-TITLES.md; they are retained history describing the old contract.
- [ ] Run a valid plan review before implementation (the earlier positive relay verdict is invalid: review-body-rewritten, exit 4); do not reuse it as approval.
