# GH-1738 smoke: stale-issues Tier 0 script and Tier 2 replay

Manual, read-only checks of `skills/3-weekly/stale-issues` (no suite, no registry entry, GH-831). Raw
responses from the private sample repo stayed outside the repo; this folder keeps only issue numbers,
buckets, counts, PR/commit ids and exit codes. `cases.sh` and `replay.sh` are the recorded commands
(they need `LT` and `RAW`); `fake-gh` is a throwaway read-call stand-in used only by `replay.sh`.

Verdict: **PASS** for the main path, the rerun path, every red control and the Tier 2 replay below, run against
the script as of the commit named in `provenance.jsonl`. **Final Codex QA is not approved** (see "Final QA status").

## Main path (`smoke-output.txt`, `# main path`)

`--repo BinoidCBD/LTVera-Pandas --base development --limit 75` against a checkout whose origin is that
repo, after a one-time `git fetch origin development` (kept separate from the script). rc 0; 75 rows;
`base_sha` de784fb3 equals the remote branch tip (`gh api .../branches/development`); counts
HOLD 18, SWEPT 0, UMBRELLA 12, T1 0, T2 25, NONE 20 (sum 75); `truncated: [issues, merged_prs]`.
Spot checks with `gh` / `git`, one per bucket:

| Row | Script said | Independent check | Result |
|---|---|---|---|
| #1334 | HOLD, open PRs 1336, 1333 | both PRs are OPEN and reference #1334 | match |
| #1285 | T2, PR 1286, merge de784fb3 | PR 1286 MERGED into development, merge commit de784fb3, body references #1285 | match |
| #1320 | T2, PR 1321, merge 514033b4 | PR 1321 MERGED into development, merge commit 514033b4 | match |
| #1281 | T2 with a commit entry a952df8b | `git merge-base --is-ancestor` rc 0; `git show` shows a change | match |
| #1340 | NONE | no commit subject mentions it; the one PR returned by a text search (#492) does not contain "1340" | match |
| #1341 | UMBRELLA | not independently checked (bucket comes from the title/label rule) | by rule |

T1 is 0 in this sample (no merged PR used a closing keyword), which agrees with the run report. A
commit-only T2 row did not occur; the commit evidence kind is exercised on #1281 (a commit entry, verified reachable from base).

## Adjacent path A: rerun (`--only`) and all-closed

`--only 1334,1285,1299` -> rc 0; #1334 stays HOLD (open_pr 1336, 1333); #1285 stays T2 with the same PR
evidence; #1299 (closed) is in `skipped`. `--only 1299,1250` (both closed) -> rc 0, `issues: []`,
`skipped: [1299, 1250]`: a valid empty result, distinct from a failed read.

## Red controls (each fails the way the plan says)

| Input | rc | stdout |
|---|---|---|
| Forge checkout with `--repo BinoidCBD/LTVera-Pandas` | 2 ("checkout ... is not github.com/BinoidCBD/LTVera-Pandas (origin: github.com/HiQS-Labs/XYZ-forge)") | empty |
| same owner/name on another host (`https://github.example/...`) | 2, before any log read | empty |
| `git@github.com:` SCP-style origin of the right repo | passes identity (rc 1 later from the missing ref, not 2) | empty |
| repo resolved on another host (replay V10, `FAKE_URL=https://github.example/...`) | 2 ("only github.com repos are supported") | empty |
| nonexistent repo slug | 1 | empty |
| `STALE_ISSUES_OPEN_PR_LIMIT=1` (open-PR list capped) | 3 | empty |
| `--only 99999999` (no such issue) | 1 | empty |
| sandboxed TLS failure | 1 | empty |

No failed read printed a clean zero. The script contains no `gh` write verb (`write verbs present: False`).
The reference-matching probe (25 cases, 0 bad) includes same-repo, other-repo and other-host issue URLs.

## Tier 2 replay (`replay-output.txt`, `replay.sh`)

The OPEN decision path cannot use real OPEN eligible issues (the sample's #1299 and #1250 are closed
now, and #1250 had unticked items), so the mechanical pre-close re-check (SKILL.md Tier 2 step 3) is
replayed on synthetic fixtures modelled on #1299, with the issue OPEN, a merged PR #1300 carrying a
closing keyword, an all-ticked acceptance list and no open PR. `echo gh issue close` is the only output
for a pass; nothing runs against GitHub.

| Variant | Result |
|---|---|
| V0 positive | bucket T1, evidence PR 1300 at a 40-character merge commit (plus real commit entries from the checkout's log) -> one would-close `gh issue close 1299 -R BinoidCBD/LTVera-Pandas --reason completed --comment '<!-- stale-issues sweep --> PR 1300 (7d0ecc9c); app/campaigns/status_label.py:47'` |
| V2 body edited ("Leave this open until rollout") after review | `content_sha` changed -> NO CLOSE, back to QA |
| V2b new comment after review | `content_sha` changed -> NO CLOSE, back to QA |
| V9 merge commit changed, issue content unchanged | evidence changed -> NO CLOSE, back to QA |
| V9b merged PR body edited (same merge commit, same issue content; adds "Keep #1299 open until deploy") | `body_sha` changed, so evidence changed -> NO CLOSE, back to QA |
| V10 repo resolved on another host | scan refused, rc 2 -> NO CLOSE |
| V3 open PR references it by `#` | HOLD -> NO CLOSE |
| V3b open PR references it by the same-repo issue URL | HOLD -> NO CLOSE |
| V3c open PR references an issue URL of another repo | still T1 -> would-close (the URL does not hold it) |
| V3d open PR references the same owner/name on another host | still T1 -> would-close (the URL does not hold it) |
| V4 title now says "roadmap" | UMBRELLA -> NO CLOSE |
| V5 open-PR list capped | rc 3 -> NO CLOSE |
| V6 closed meanwhile | in `skipped` -> NO CLOSE |
| V7 prior sweep marker on a reopened issue | SWEPT -> NO CLOSE |
| V8 merge-sequence title, all boxes ticked, PR landed | UMBRELLA -> NO CLOSE (a person closes it) |

Not exercised: the "base advanced, re-read cited file:line" sentence of Tier 2 step 3. It is an
instruction; the replay uses a fixed `base_sha`.

Judgement steps done by hand on live base-branch code (read-only `git show origin/development:...`):
- Complete case, issue #1299 (evidence read; the issue is closed): `app/campaigns/status_label.py:47`
  maps `"queued without recipients"` to `("Scheduled — no recipients", "warning")`; acceptance met,
  so Tier 2 would close and cites that line.
- Incomplete case, OPEN issue #1285 (live row, bucket T2): its question is whether
  `catalog_resolver_for` joins on platform. `app/campaigns/ranking_source.py:304-308` selects
  `Product.shopify_id, Product.id` with only `tenant_id` and `shopify_id` conditions, no platform
  condition, so an acceptance item has no matching code on base: KEEP, zero close commands.

## Final QA status

Codex final QA: round 1 FAIL, round 2 FAIL, round 3 FAIL and `STATUS: Escalated` (cap of 3 reached). Every
finding was adopted and fixed, but the round-3 fixes (keep every PR in `evidence`, not only the first ten;
host-qualified `github.com/OWNER/NAME` selector on every `gh` call and in the JSON) have **not been
re-reviewed**. `probe-evidence-selector.py` reproduces the reviewer's two probes against the fixed script
(11 PRs: an edit to the closing PR changes the evidence; every `-R` target is `github.com/o/r`).

## Gate

Focused gate before QA: `utils/pdda/pdda.sh run` clean (0 errors). The classified qualification gate and the
pre-push hook run at publication on the approved commit; their result is reported in the PR, not here,
and is **pending** at the time of this receipt.
