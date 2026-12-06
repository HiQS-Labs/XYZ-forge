---
gh_issue: 1794
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1794
title: "stale-issues: `+ [ ]` task bullets are not counted, so an unticked issue can bucket as T1"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-05
updated: 2026-12-05
owner: skills/3-weekly stale-issues script maintainer
doc_type: bugfix
effort: 1
complexity: 1
risk: 1
phases: 1
ratings_provisional: true
goal: "Widen the two checkbox regexes at stale_issues.py:102 so `+ [ ]` GitHub task bullets are counted, making a merged-PR-closed issue with an unticked plus bullet bucket T2 instead of T1."
rating: "pri/sev/appeal/effort 30/30/50/95 · calc 205"
rating_ovr:
is_manual_override: false
---

# GH-1794 · plus-bracket checkbox gap

## Status

| What was just completed | What's next |
|---|---|
| Verified the line-102 regex gap at the prepared commit with repo-free probes (plus bullet unmatched; plus body buckets T1 while dash body buckets T2); confirmed merged PR #1796 touched only the line-13 SHAPE regex and left this gap open; mapped touch surface and the existing GH-1738 replay witness; wrote this proposal. | Builder widens both bullet classes to [-*+] at stale_issues.py:102; orchestrator runs the existing GH-1738 replay with a new plus-bracket case as a red-control witness (pre-fix T1/0 unchecked, post-fix T2/1 unchecked), records output and provenance.jsonl under TESTS-RESULTS/2026-12-05+GH-1794/, and PRs to development. |

## Recon Map

Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024` by a `/10days` prepare-only
sweep. Research receipt: `TESTS-RESULTS/2026-12-05+GH-1851/research/GH-1794.md`.

### Current behavior and boundaries

**stale_issues.py:102** (both regexes use `[-*]`, no `+`): `unchecked, ticked = len(re.findall(r"^\s*[-*]\s*\[ \]", body, re.M)), len(re.findall(r"^\s*[-*]\s*\[[xX]\]", body, re.M))`. **Lines 109-112** turn a false zero into T1: `elif n in closes and not unchecked: b = "T1"` / `elif n in ev: b = "T2"`. A skill-wide grep shows line 102 is the only checkbox-matching code. Repo-free probe `re.search(r"^\s*[-*]\s*\[ \]", "+ [ ] a task", re.M)` is False (bug present); the issue's own split reproduces: `+ [ ] Verify` -> unchecked=0 -> T1, `- [ ] Verify` -> unchecked=1 -> T2. Merged PR #1796 (GH-1793) changed only `SHAPE` at line 13 and recorded this gap as filed under #1794. Out of scope: line 71 caps merged PRs at `--limit 300` (that is #1833); the fix must not touch it.

## Acceptance

The issue has no acceptance section. These criteria are derived from its ask by the sweep and need confirmation before execution.

- [ ] Add `+` to the bullet class in the two checkbox regexes at line 102 (the issue's own smallest-fix wording)
- [ ] An issue whose body is `+ [ ] Verify` and which a merged PR closes no longer gets `unchecked=0` and T1; it buckets T2 with one unchecked item, matching the `- [ ] Verify` behavior the issue cites
- [ ] All-ticked `+ [x]` bullets are counted as ticked too, since both checkbox regexes gain `+`
- [ ] Witnessed via the existing TESTS-RESULTS/2026-11-30+GH-1738/replay.sh with no new test file (GH-831), receipts retained under TESTS-RESULTS/2026-12-05+GH-1794/ with provenance.jsonl
- [ ] The 300-PR merged window at line 71 is unchanged (belongs to #1833)

## PRS

Ledger selection `rmi-01M94HZJR43K4NPA83GE1A8JPM` · rated **30/30/50/95** · no override.
Read back from the ledger after pickup. `ratings_provisional: true` keeps this row out of automatic selection until the rating is confirmed.

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "85b517e965002bab422dd7e95579fedb06564024",
  "gate": "python3 -I -c 'import ast, re, sys;src = open(\"skills/3-weekly/stale-issues/scripts/stale_issues.py\").read();strs = [n.value for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Constant) and isinstance(n.value, str)];open_pats = [s for s in strs if \"\\\\[ \\\\]\" in s and \"^\" in s];tick_pats = [s for s in strs if \"[xX]\" in s and \"^\" in s];c = lambda pats, text: any(re.findall(p, text, re.M) for p in pats);plus_open = c(open_pats, \"+ [ ] Verify\");plus_tick = c(tick_pats, \"+ [x] Verify\");still_counts = all(c(open_pats, b + \" [ ] Verify\") for b in (\"-\", \"*\")) and c(tick_pats, \"- [x] Verify\");negative = c(open_pats, \"text [ ] not a task\");print(\"plus unchecked:\", plus_open, \"plus ticked:\", plus_tick, \"dash and star still counted:\", still_counts, \"non-task counted:\", negative);sys.exit(0 if (plus_open and plus_tick and still_counts and not negative) else 1)'",
  "fix_probes": [
    {
      "type": "grep_present",
      "path": "skills/3-weekly/stale-issues/scripts/stale_issues.py",
      "pattern": "\\[-\\*\\]\\\\s\\*\\\\\\[ \\\\\\]"
    },
    {
      "type": "grep_present",
      "path": "skills/3-weekly/stale-issues/scripts/stale_issues.py",
      "pattern": "\\[-\\*\\]\\\\s\\*\\\\\\[\\["
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1794/replay-output.txt"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1794/provenance.jsonl"
    }
  ],
  "artifacts": [
    "skills/3-weekly/stale-issues/scripts/stale_issues.py",
    "TESTS-RESULTS/2026-11-30+GH-1738/replay.sh",
    "TESTS-RESULTS/2026-12-05+GH-1794/replay-output.txt",
    "TESTS-RESULTS/2026-12-05+GH-1794/provenance.jsonl"
  ],
  "artifacts_new": [
    "TESTS-RESULTS/2026-12-05+GH-1794/replay-output.txt",
    "TESTS-RESULTS/2026-12-05+GH-1794/provenance.jsonl"
  ],
  "remediation": {
    "source": "issue#1794",
    "criteria": "Add `+` to the bullet class in the two checkbox regexes at line 102; an issue whose body is `+ [ ] Verify` and which a merged PR closes must then bucket T2 with one unchecked item, not T1 with unchecked=0. The gate checks both checkbox classes gained the plus sign; the replay script stays the manual witness, kept with its receipts."
  },
  "lanes": {
    "agy_safe": [
      "skills/3-weekly/stale-issues/scripts/stale_issues.py"
    ],
    "orchestrator_only": [
      "TESTS-RESULTS/2026-11-30+GH-1738/replay.sh",
      "TESTS-RESULTS/2026-12-05+GH-1794/replay-output.txt",
      "TESTS-RESULTS/2026-12-05+GH-1794/provenance.jsonl"
    ]
  }
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Effective writable scope (from the preflight dry-run)

Preflight adds covering tests and helpers it infers to the lane's writable paths (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`) and hands them to the builder lane. They are listed here so the full set is visible when artifacts and lanes are verified. This capture does not approve editing them: a lane that needs to change one stops for a contract refresh.

| Lane | Paths |
|---|---|
| Declared, agy_safe | `skills/3-weekly/stale-issues/scripts/stale_issues.py` |
| Declared, orchestrator_only | `TESTS-RESULTS/2026-11-30+GH-1738/replay.sh` `TESTS-RESULTS/2026-12-05+GH-1794/replay-output.txt` `TESTS-RESULTS/2026-12-05+GH-1794/provenance.jsonl` |
| Declared, builder lane | none |
| Added by preflight, not approved | none |

## Phase 1

- [ ] Edit skills/3-weekly/stale-issues/scripts/stale_issues.py line 102: change both bullet classes `[-*]` to `[-*+]` (the `[ \]` regex and the `[xX]` regex). -> expect neither fix-probe pattern still matches the file
- [ ] Extend TESTS-RESULTS/2026-11-30+GH-1738/replay.sh with one plus-bracket case (mk body `+ [ ] Verify`, merged closing PR, expect T2) — edit to an existing suite kept truthful, no new test file (GH-831). -> expect the new case fails on the pre-fix baseline (T1) and passes after the fix (T2), with V0-V16 still green
- [ ] Orchestrator runs the witness manually from the repo root with LT (sample-repo checkout) and RAW (scratch outside the repo): replay the plus case on the pre-fix baseline as the red control (T1, unchecked=0), then post-fix (T2, unchecked=1). -> expect the flip and a full green pass. The replay runs the real classifier and is the required witness: replay-output.txt (orchestrator-owned) ends with RESULT: PASS. The gate finds the checkbox regexes through the Python AST, in either quote style and across lines, and tries them on plus, dash, star and a non-task sample. It does not run the classifier, so the gate alone is not proof.
- [ ] Record replay output and provenance.jsonl under TESTS-RESULTS/2026-12-05+GH-1794/ and cite them in the PR (GH-430)
- [ ] Confirm the diff does not touch stale_issues.py line 71 (the 300-PR merged window is #1833, out of scope). -> expect `git diff` shows line 102, the replay case and the two receipts
- [ ] PR targets development with the logical scope (one-line code change plus witness case)
