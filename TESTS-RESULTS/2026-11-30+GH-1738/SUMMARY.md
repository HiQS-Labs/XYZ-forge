# GH-1738 smoke: stale-issues Tier 0 script and Tier 2 replay

Manual, read-only checks of `skills/3-weekly/stale-issues` (no suite, no registry entry, GH-831). Raw
responses from the private sample repo stayed outside the repo; this folder keeps only issue numbers,
buckets, counts, PR/commit ids and exit codes. `cases.sh` and `replay.sh` are the recorded commands
(they need `LT` and `RAW`); `fake-gh` is a throwaway read-call stand-in used only by `replay.sh`.

Verdict: **PASS** for the main path, the rerun path, every red control and the Tier 2 replay below, run against
the script as of the commit named in `provenance.jsonl`. **Final Codex QA is not approved** (see "Final QA status").

## Main path (`smoke-output.txt`, `# main path`)

`--repo BinoidCBD/LTVera-Pandas --base development --limit 75` against a checkout whose origin is that
repo, after a one-time `git fetch origin development` (kept separate from the script). The remote branch
moved during the work, so this receipt is the last run: rc 0; 75 rows; `base_sha` 7416947a equals the
remote branch tip (`gh api .../branches/development`); `repo` is the host-qualified
`github.com/BinoidCBD/LTVera-Pandas`; counts HOLD 24, SWEPT 0, UMBRELLA 11, T1 0, T2 22, NONE 18 (sum 75);
`truncated: [issues, merged_prs]`. Spot checks with `gh` / `git`, one or more per bucket:

| Row | Script said | Independent check | Result |
|---|---|---|---|
| #1344, #1343 | HOLD, open PR 1345 | PR 1345 is OPEN and references both | match |
| #1285 | T2, PR 1286, merge de784fb3 | PR 1286 MERGED into development, merge commit de784fb3, body references #1285 | match |
| #1320 | T2, PR 1321, merge 514033b4 | PR 1321 MERGED into development, merge commit 514033b4 | match |
| #1281 | T2, PRs 1298, 1296, 1294 plus a commit entry a952df8b | PR 1298 MERGED, merge commit 5f9d828c, references #1281 | match |
| commit entry for #1297 (5f9d828c) | evidence kind `commit` | `git merge-base --is-ancestor` rc 0 against origin/development | match |
| #1331, #1348 | NONE | no commit subject mentions either; the one PR each text search returns has no true reference | match |
| #1280 | UMBRELLA | its title/labels match the protected-shape pattern | match |

T1 is 0 in this sample (no merged PR used a closing keyword), which agrees with the run report. No commit-only
T2 row occurred; the commit evidence kind is exercised on the entries above.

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
| V0 positive | bucket T1, evidence PR 1300 at a 40-character merge commit (plus real commit entries from the checkout's log) -> one would-close `gh issue close 1299 -R github.com/BinoidCBD/LTVera-Pandas --reason completed --comment '<!-- stale-issues sweep --> PR 1300 (7d0ecc9c); app/campaigns/status_label.py:47'` |
| V2 body edited ("Leave this open until rollout") after review | `content_sha` changed -> NO CLOSE, back to QA |
| V2b new comment after review | `content_sha` changed -> NO CLOSE, back to QA |
| V9 merge commit changed, issue content unchanged | evidence changed -> NO CLOSE, back to QA |
| V9b merged PR body edited (same merge commit, same issue content; adds "Keep #1299 open until deploy") | `body_sha` changed, so evidence changed -> NO CLOSE, back to QA |
| V10 repo resolved on another host | scan refused, rc 2 -> NO CLOSE |
| V11 base moved since review (advance or rollback), PR and issue metadata equal | base_sha differs -> NO CLOSE until the acceptance code is re-read at the fresh base (final QA round 4) |
| V3 open PR references it by `#` | HOLD -> NO CLOSE |
| V3b open PR references it by the same-repo issue URL | HOLD -> NO CLOSE |
| V3c open PR references an issue URL of another repo | still T1 -> would-close (the URL does not hold it) |
| V3d open PR references the same owner/name on another host | still T1 -> would-close (the URL does not hold it) |
| V4 title now says "roadmap" | UMBRELLA -> NO CLOSE |
| V5 open-PR list capped | rc 3 -> NO CLOSE |
| V6 closed meanwhile | in `skipped` -> NO CLOSE |
| V7 prior sweep marker on a reopened issue | SWEPT -> NO CLOSE |
| V8 merge-sequence title, all boxes ticked, PR landed | UMBRELLA -> NO CLOSE (a person closes it) |

The re-read of the cited file:line at the fresh base is a model step. V11 shows the mechanical predicate that
sends the row back to it; it does not perform the read.

Judgement steps done by hand on live base-branch code (read-only `git show origin/development:...`):
- Complete case, issue #1299 (evidence read; the issue is closed): `app/campaigns/status_label.py:47`
  maps `"queued without recipients"` to `("Scheduled — no recipients", "warning")`; acceptance met,
  so Tier 2 would close and cites that line.
- Incomplete case, OPEN issue #1285 (live row, bucket T2): its question is whether
  `catalog_resolver_for` joins on platform. `app/campaigns/ranking_source.py:304-308` selects
  `Product.shopify_id, Product.id` with only `tenant_id` and `shopify_id` conditions, no platform
  condition, so an acceptance item has no matching code on base: KEEP, zero close commands.

## Final QA status

Codex final QA: round 1 FAIL, round 2 FAIL, round 3 FAIL (cap of 3, escalated), round 4 FAIL (operator-authorised
last round, escalated). Round 4's one blocker and its nit were remediated after review and are **unreviewed**:
a changed `base_sha` (advance, rollback or rewritten branch) now requires repeating the acceptance check at the
fresh base before any close (`SKILL.md` Tier 2 step 3; replay V11), and the stale unqualified selector wording in
the plan, the script comment, this summary and the call-site extractor in `cases.sh` was refreshed. This work
is **not approved**: the PR is a draft.

## Gate

Focused gate: `utils/pdda/pdda.sh run` clean at the merge head (0 errors, 58 existing warnings), after
integrating `origin/development` (the ledger conflict was resolved by taking the integration ledger and
replaying only the GH-1738 row through the CLI, then `utils/releases-merge-resolve.sh`). Route classifier:
`docs_only=true route=docs tier=1`. The pre-push hook re-decides its route at push time and may fall back to
the full gate; its output is quoted in the PR body, not here, because a receipt committed after the push
would change the pushed head.
