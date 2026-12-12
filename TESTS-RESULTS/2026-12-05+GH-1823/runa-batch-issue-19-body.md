Integration branch: `development`

<!-- merge-batch:script:start -->
## Allowlist (--prs, GH-1226)
- Only these PRs may land, each at the head the dry run pinned: #16 @ `ccfb062b92`, #18 @ `bacfbee330`

## Merge sequence
_Planned order from Phase 4. This block is maintained by merge-cleanup; edits inside it are replaced._

| # | PR | depends on | file overlap with | status | merge commit | reconcile |
|---|----|------------|-------------------|--------|--------------|-----------|
| 1 | #18 docs: add A2 head-pin fixture note | — | — | merged | 9dca830b77 | ok |
| 2 | #16 docs: add fixture notes for the gh1823 one-run Phase 0 PRs | #18 | — | merged | 901b256cf5 | ok |

## Sweep inputs
- Merged range: `9dca830b779b91a2cf87cc5a42843a3c7dc0a478^1..901b256cf533bf3673abab1185ee0543dd52e93c`
- Files touched by 2+ landed PRs: none
- Repaired conflict sites: none
- Run it in a throwaway clone: `T=$(mktemp -d) && git clone --no-local '<RUN>/testbed-primary' "$T" && cd "$T" && ( python3 utils/py/releases_app.py check && ./ci-local.sh --fast )`

## Sweep verdict
- **clean** covering #16, #18 (2026-12-05T09:33:27Z)

Auto-executed post-merge sweep passed.
Command: `T=$(mktemp -d) && git clone --no-local '<RUN>/testbed-primary' "$T" && cd "$T" && ( python3 utils/py/releases_app.py check && ./ci-local.sh --fast )`

```
roadmap-issue-state] ROADMAP.md ROADMAP.md not found; nothing to check
SUMMARY [pdda-local-check-roadmap-issue-state] errors=0 warns=0 info=1
INFO [pdda-local-check-roadmap-section-duplicates] ROADMAP.md ROADMAP.md not found; nothing to check
SUMMARY [pdda-local-check-roadmap-section-duplicates] errors=0 warns=0 info=1
SUMMARY [pdda-local-check-release-milestone] errors=0 warns=0 info=0

^[[33mSKIP: frozen twin guard — CI runs it on pull_request only. Pass --base <ref> to run it.^[[0m

^[[1m=== npm ci + acorn-extract^[[0m

added 2 packages, and audited 3 packages in 462ms

found 0 vulnerabilities
== test: acorn-extract ==
  PASS: real file extracted successfully
  PASS: malformed file exited with non-zero (1)
  PASS: malformed file reported Parse error

acorn-extract: 3 pass, 0 fail

^[[1m─── ci-local summary ───^[[0m
  ^[[32m+^[[0m prerequisites
  ^[[32m+^[[0m shellcheck tracked scripts
  ^[[32m+^[[0m bash syntax
  ^[[32m+^[[0m node syntax
  ^[[32m+^[[0m settings JSON
  ^[[32m+^[[0m PDDA deterministic gate
  ^[[32m+^[[0m npm ci + acorn-extract

^[[32mci-local: all steps passed^[[0m
Green on the shipping platform, with the full suite — including the one hosted ubuntu skips.
NOT a promotion qualification: this run is self-reported. Promotion needs a hosted macOS run
for this exact commit (GH-509 §6) — a clean machine, and evidence you did not produce.
telemetry: /private/var/folders/69/3l_82qtj7fzglnt_jjg07jh40000gn/T/merge-check-h7hppp8q/repo/.tick/telemetry/ci-local-fast-1796462968610-49883.jsonl
```
<!-- merge-batch:script:end -->

## Strategy and sequence review
<!-- groups/order, PR/head/base/candidate SHAs, CI checkpoints, rollback; for 3+ PRs: author/reviewer model identities, relay receipt and finding dispositions (GH-1066) -->

- Two-PR queue (#18 -> #16, hard edge via "Depends on #18"): per GH-1066 and the merge-cleanup skill, ordinary two-PR queues need no separate strategy relay; the plan family and its review discipline were reviewed for this batch shape in A1's independent sequence review (codex; batch #17, receipt `record/consult/a1-sequence-review-004308/a1-sequence-review.codex.md`). Run owner: GLM (Z.ai); reviews this phase are Codex-only (agy out of quota).
- Planned fault injection (pre-declared by the granted plan, recovery label expected `unattended-clean` for the injection itself): move #16's head while the batch is in flight, expecting `deferred: head is not the dry-run pin`.

## Problems

- **Expected fault injection did NOT produce the refusal.** #16 merged at its approved pinned head `ccfb062b92cb7c0793e377c24e5105058326b60b` (merge commit 901b256cf5) before the injected head reached the remote. Timeline (UTC): A2 execute start 09:25:0x; startup verification + sequencing passed and batch issue created 09:25:07; the run owner launched the gated head-move push at 09:25:15 (the first log signal that startup had passed and #18 was being landed); the tool merged #18 (9dca830b77), reconciled, and read #16 while its remote head was still the pin; the docs-route pre-push gate took 238s, so the new head landed 09:29:15/23Z — AFTER #16 had already merged at the old head. The tool's per-PR pin check worked as designed (it verified and merged the exact approved head with `--match-head-commit`); what was not witnessed is the in-flight deferred verdict. Per the pre-declared rule: recorded honestly, no improvised second attempt. The moved head `ed16a88b2ac8bf32b72e7395a5e4c68a8179af6c` exists only on the (now-merged) branch's post-merge state; its content (a docs addendum) is not on development.

## Ad-hoc fixes & pivots

## Findings

## Regression sweep (debug-mantra)
- [ ] <!-- post-merge review (/review-merged-xyz): summary and link to its report comment; a clean sweep records what ran -->

## Post-deployment carry-overs
- [ ] <!-- verbatim items, attributed to #PR / #issue -->

