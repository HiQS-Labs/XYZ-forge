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
  - Any change for pushes to development or main (their routing is unchanged)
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
| Plan review rounds 1–3 dispositioned; hook and suite built (115/115, red control 10 fail on the old hook, race probe clean). | Restricted fourth plan check, then final review, gate, PR. |

## Problem

`githooks/pre-push` classifies the first push of a new branch against the integration branch only when
the local tracking ref equals the tip the push remote advertises right now (`githooks/pre-push:283-306`,
freshness rule at `:288-292`). When the clone has not fetched since `development` moved, or has no
`origin/development` at all, the hook prints `no fresh merge-base with <remote>'s integration branch
(tracking ref stale or absent — fetch and retry, or take the full gate)` (`:304`) and runs the full
`validate.sh` suite. Agents rarely fetch and retry. On 2026-12-12 the push for #1909 went to the full gate, and
after a plain fetch the same push took a 129 s documentation gate; the same line appears in 12 earlier sessions since
2026-09-10 (evidence on #1910).

## Recon (base `2a7548c2e`)

- **Probe:** `probe_integration_tips` (`:150-198`) runs one `git ls-remote <push URL>
  refs/heads/development refs/heads/main` (perl alarm when perl exists, `XYZ_PREPUSH_PROBE_TIMEOUT_S`,
  default 30 s; HTTP low-speed limits) and caches `_adv_dev` / `_adv_main`. It is already called before
  the new-branch loop (`:275-277`). A successful probe of the push URL says nothing about whether the
  fetch URL is reachable; the refresh must stand on its own exit status.
- **New-branch loop:** `resolve_base_pairs` (`:259-323`). For each candidate (`development`, then
  `main`) it requires `rev-parse refs/remotes/<remote>/<name> == advertised` (`:292`), else `continue`;
  no candidate left → the `:304` note and `return 1` (full gate).
- **Today's fallthrough:** with `development` stale, the loop already falls through to a fresh `main`
  and routes narrow against it; the full gate is reached only when neither candidate is usable ("no
  usable main").
- **Why only "behind" is safe (`:288-291`, GH-487 round 1):** a stale ref cannot tell "behind" from
  "rewritten under us". After a fetch it can: the old ref is an ancestor of the new one only when the
  remote moved forward.
- **Push URL vs fetch URL (`:160-163`, CodeRabbit #2 on PR #488):** the probe reads the push URL; a
  fetch reads the fetch URL. When the two URLs advertise different tips, the refreshed tracking ref
  will not equal the advertised tip and the equality check still fails closed.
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

1. **When a refresh is allowed (eligibility).** Only when every ref pair in the push is the creation of
   a new branch (remote SHA all zeros) whose destination is `refs/heads/*` other than
   `refs/heads/development` and `refs/heads/main`. Any existing-branch update in the same push, or an
   integration-branch creation, keeps today's behaviour exactly (no fetch), so the GH-1537 own-diff
   path never sees a ref refreshed by this push. At most **one** refresh per push.
2. **Helper** `refresh_integration_ref <name> <advertised sha>` next to the probe:
   - Requires a hard deadline: perl present and `XYZ_PREPUSH_PROBE_TIMEOUT_S` (default 30) a positive
     integer. Otherwise no fetch, return 1.
   - `old = rev-parse refs/remotes/<remote>/<name>` (may be empty), read once and passed through.
   - `perl alarm <t> git -c fetch.prune=false -c submodule.recurse=false fetch --quiet --no-tags
     --no-recurse-submodules --no-write-fetch-head --refmap= <remote>
     +refs/heads/<name>:refs/remotes/<remote>/<name>` with the probe's HTTP low-speed bounds. Any
     nonzero exit (including a lock refusal or the alarm) → return 1.
   - `new = rev-parse` of that ref; return 1 unless `new == advertised`.
   - Return 1 when `old` is non-empty and `git merge-base --is-ancestor old new` does not exit 0
     (backward or sideways rewrite; an ancestry error also fails closed), with the note
     `pre-push: <remote>/<name> was rewritten (not a fast-forward) — running the full gate.`
   - Success: return 0 and record `<sha10>` / `<old10|absent>` for the caller's announcement.
3. **Call site (`resolve_base_pairs`, `:284-306`):**
   - Candidate loop: if tracking == advertised, use it (today). Otherwise, if a refresh is eligible and
     none has run yet, run it; on success use this candidate; on **any** refresh failure `return 1`
     immediately with the helper's reason (full gate). No fallthrough to `main` after a failed
     refresh. If not eligible, `continue` exactly as today.
   - Pin the verified SHA: compute `merge-base --all "$adv" "$local_sha"` from the advertised SHA that
     was just proven equal, not from the mutable ref name.
   - **Once a refresh has succeeded, that candidate is final.** Every later failure in its base
     selection (merge-base error, more than one best ancestor, missing base object, empty range)
     returns 1 at once (full gate) instead of `continue` to `main`. Candidates that needed no refresh
     keep today's `continue` behaviour, so `main` stays available when `development` is not advertised
     or is already fresh-but-unusable today.
   - Only after a base is selected for the refreshed candidate does the hook print `pre-push:
     refreshed <remote>/<name> to <sha10> (was <old10|absent>); routing by the fresh base.`
4. **Suite** (`test/gh544-pre-push-gate.sh`, cases added beside (2e); no new file). A fetch shim in
   the style of (b2) records each `fetch` call to a marker file.

## Acceptance (each check names what the unchanged hook does)

| # | Case | Unchanged hook | Required | Kind |
|---|---|---|---|---|
| A1 | (b) stale-behind, tier-2 change | full | tier 2, `refreshed` line, tracking ref == bare tip | red→green (intended inversion of (b)) |
| A2 | tracking ref absent | full | tier 2, `was absent` | red→green |
| A3 | two tips: tracking `main` fresh at X, tracking `development` stale, remote `development` rewound to an older commit; feature = X + a tier-2 change | tier 2 (falls through to fresh `main`) | full gate (`full gate GREEN`, no `tier 2`), rewrite note, exactly one fetch | red: routing and note differ |
| A3b | refresh succeeds, then the refreshed candidate's merge-base is forced to fail (git shim on `merge-base` for that SHA only), fresh `main` present | tier 2 via `main` | full gate, exactly one fetch, no `tier 2` | red |
| A4 | fetch fails (shim exits 1 on any argv containing `fetch`) | full, no fetch | `full gate GREEN`, exactly one fetch marker, a failure reason | red: fetch marker |
| A5 | fetch hangs (shim sleeps past `XYZ_PREPUSH_PROBE_TIMEOUT_S=2`) | full, no fetch | `full gate GREEN` within the bound, exactly one fetch marker | red: fetch marker |
| A6 | (b3) push URL and fetch URL advertise different tips | full | `full gate GREEN`, exactly one fetch marker | red: fetch marker (baseline makes none) |
| A7 | mixed push: new feature + an existing-branch update, stale development | full / own-diff veto | identical routing to the unchanged hook, zero fetch calls | preservation |
| A8 | new `refs/heads/development` creation with stale `main` | full | identical, zero fetch calls | preservation |
| A9 | rest of the suite | measured at baseline | all pass | preservation |

"Full gate" in a Required cell means the hook's `full gate GREEN` line and no `tier 2`; the stub's
`stub gate ran` line alone is not enough, since both routes print it.

Red control: run the edited suite against the unchanged hook; A1–A6 must fail. Race check (reviewer's
round-2 clone probe: the round-1 script with `317,319p;` added before `350,370p`, plus its guard that
both tips are nonempty and different): run once on the built hook and keep the output; required: the
move marker is written, the `refreshed` line prints, and the push routes to tier 2, never docs. Smoke (manual,
`TESTS-RESULTS/2026-12-12+GH-1910/`): a real first push of this branch from a helper made the
start-task way (clone the task clone, reset origin), recording the hook's routing lines.

## Risks and rollback

- **The hook now writes one ref** (`refs/remotes/<remote>/<name>`) during a push. That is what the
  operator was told to do by hand; no other ref moves.
- **Extra round trip:** only when the ref is stale, bounded by the existing timeout.
- **Rewrite case:** the fetched ref moves backward to the true tip, which is correct local state; the
  push still takes the full gate.
- **Rollback:** revert.
