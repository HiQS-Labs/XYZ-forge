---
gh_issue: 1910
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1910
title: "pre-push: fetch the integration branch before falling back to the full gate on a stale tracking ref"
status: In progress
created: 2026-12-12
updated: 2026-12-12
owner: operator
doc_type: bugfix
complexity: 2
risk: 2
effort: 1
phases: 1
non_goals:
  - Any change to routing rules, tiers, or what counts as docs-only
  - Any change for pushes to development or main (full gate, unchanged)
  - The GH-1537 refresh-push path (own_diff_base, githooks/pre-push:211-257); it keeps today's stale-ref behaviour
  - A new test file or validate.sh entry (AGENTS.md No new tests, GH-831)
  - An opt-out switch or retry loop
goal: >
  When the first push of a new branch finds the local integration tracking ref stale or absent, the
  pre-push hook fetches that one branch once and, if the refreshed ref equals the advertised tip and
  moved only forward, routes by the fresh base instead of falling back to the full gate.
---

# GH-1910 · pre-push: fetch before falling back to the full gate

## Status

| What was just completed | What's next |
|---|---|
| Recon on `2a7548c2e` and this plan. | Codex plan review, then the hook change and suite cases. |

## Problem

`githooks/pre-push` classifies the first push of a new branch against the integration branch only when
the local tracking ref equals the tip the push remote advertises right now (`githooks/pre-push:283-306`,
freshness rule at `:288-292`). When the clone has not fetched since `development` moved, or has no
`origin/development` at all, the hook prints `no fresh merge-base with <remote>'s integration branch
(tracking ref stale or absent — fetch and retry, or take the full gate)` (`:304`) and runs the full
`validate.sh` suite. Agents rarely fetch and retry. The 2026-12-12 #1909 push paid a full gate that a
plain fetch turned into a 129 s documentation gate; the same line appears in 12 earlier sessions since
2026-09-10 (evidence on #1910).

## Recon (base `2a7548c2e`)

- **Probe:** `probe_integration_tips` (`:150-198`) runs one bounded `git ls-remote <push URL>
  refs/heads/development refs/heads/main` (perl alarm, `XYZ_PREPUSH_PROBE_TIMEOUT_S`, default 30 s; HTTP
  low-speed limits) and caches `_adv_dev` / `_adv_main`. It is already called before the new-branch loop
  (`:275-277`), so the network is known reachable when the stale case is hit.
- **New-branch loop:** `resolve_base_pairs` (`:259-323`). For each candidate (`development`, then
  `main`) it requires `rev-parse refs/remotes/<remote>/<name> == advertised` (`:292`), else `continue`;
  no candidate left → the `:304` note and `return 1` (full gate).
- **Why only "behind" is safe (`:288-291`, GH-487 round 1):** a stale ref cannot tell "behind" from
  "rewritten under us". After a fetch it can: the old ref is an ancestor of the new one only when the
  remote moved forward.
- **Push URL vs fetch URL (`:160-163`, CodeRabbit #2 on PR #488):** the probe reads the push URL; a
  fetch reads the fetch URL. If they disagree, the refreshed tracking ref will not equal the advertised
  tip and the equality check still fails closed.
- **Existing suite:** `test/gh544-pre-push-gate.sh`, cases (2e) at `:310-440`:
  (a) backward rewrite → full (`:321-347`); (b) stale-behind → full (`:349-373`); (b2) failed
  `ls-remote` → full (`:375-404`); (b3) separate pushurl → full (`:406-440`). The `ok` helper and
  `mkrepo` / `drive_as` / `mkorigin` fixtures (`:27`, `:66-108`, `:219-232`) build bare remotes in a
  temp dir. Registered in `validate.sh:294`.

## Triangulate routing

Recon applies (traced above). The mechanism is needed: the hook's own message already tells the
operator to fetch and retry, and the evidence on #1910 shows nobody does. Ponytail: one helper and one
changed line; no switch, no retry, no new file.

## Preflight bet check

- **Outcome:** a docs-only or tier-2 first push from a stale clone takes its narrow gate (minutes saved
  per push), with no case where a push now gets a weaker gate than its true diff deserves.
- **Smallest bet:** fetch the one stale candidate branch once, inside the existing loop.
- **Rejected alternative:** add a fetch step to `start-task`'s helper-clone recipe only. It covers one
  workflow; the hook covers every push.
- **Rollback:** revert the PR; behaviour returns to today's fail-closed full gate.

## PRS rating (2026-12-12)

`45/20/50/80`. Severity 20: time only, fails safe. Priority 45: recurring, 2–3 sessions a week in
2026-11-19..2026-12-09, each up to ~15 min. Appeal 50 neutral. Effort 80: one helper plus suite cases.
Recurrence window: 8 sessions in the 3 weeks to 2026-12-09 vs 4 in the 9 weeks before (agent session
logs on the maintainer Mac; trend up, coverage limited to that device).

## Implementation plan

1. **Helper** `refresh_integration_ref <name> <advertised sha>` in `githooks/pre-push`, next to the probe:
   - `old = rev-parse refs/remotes/<remote>/<name>` (may be empty).
   - `git fetch --quiet --no-tags <remote> +refs/heads/<name>:refs/remotes/<remote>/<name>`, under the
     same perl alarm and HTTP low-speed bounds as the probe. Nonzero exit → return 1.
   - `new = rev-parse` of the same ref. Return 1 unless `new == advertised`.
   - Return 1 when `old` is non-empty and not an ancestor of `new` (the remote was rewritten): today's
     full gate, with the note `pre-push: <remote>/<name> was rewritten (not a fast-forward) — running
     the full gate.`
   - On success print one line: `pre-push: refreshed <remote>/<name> to <sha10> (was <old10|absent>);
     routing by the fresh base.` and return 0.
2. **Call site:** at `:292`, `[ tracking = adv ] || refresh_integration_ref "$cand_name" "$adv" ||
   continue`. Nothing else in the loop changes; the `:304` message stays for the fallback.
3. **Suite** (`test/gh544-pre-push-gate.sh`, no new file):
   - (b) stale-behind: change the expected outcome from full to the narrow route (`tier 2`), assert the
     `refreshed origin/development` line, and assert the fixture's tracking ref now equals the bare tip.
   - (a) backward rewrite: unchanged expectation (full gate); add an assertion that the output names
     the rewrite.
   - New (b4) tracking ref absent (fixture deletes `refs/remotes/origin/development`): narrow route
     and the `was absent` line.
   - New (b5) fetch fails (git shim exits nonzero on `fetch`): full gate with today's `:304` message.
   - (b3) pushurl: unchanged expectation (full gate); it now also exercises "fetched, but still not
     equal to the push URL's tip".

## Acceptance (each check names what the unchanged hook does)

| # | Case | Unchanged hook | Required |
|---|---|---|---|
| A1 | (b) stale-behind, tier-2 change | full gate | tier 2 + `refreshed` line + tracking ref == bare tip |
| A2 | (b4) tracking ref absent | full gate | tier 2 + `was absent` |
| A3 | (a) backward rewrite | full gate | full gate + rewrite note |
| A4 | (b5) fetch fails | full gate | full gate + `:304` message |
| A5 | (b3) pushurl disagrees | full gate | full gate |
| A6 | rest of the suite | 78 pass | all pass |

Red control: run the edited suite against the unchanged hook; A1 and A2 must fail. Smoke (manual,
`TESTS-RESULTS/2026-12-12+GH-1910/`): a real first push of this branch from a helper clone made by
cloning the task clone and resetting origin (the start-task recipe), recording the hook's routing
lines.

## Risks and rollback

- **The hook now writes one ref** (`refs/remotes/<remote>/<name>`) during a push. That is what the
  operator was told to do by hand; no other ref moves.
- **Extra round trip:** only when the ref is stale, bounded by the existing timeout.
- **Rewrite case:** the fetched ref moves backward to the true tip, which is correct local state; the
  push still takes the full gate.
- **Rollback:** revert.
