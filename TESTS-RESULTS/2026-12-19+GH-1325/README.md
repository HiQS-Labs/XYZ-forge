# GH-1325: manual witnesses and smoke receipts

No suite, registry entry or gate was added (AGENTS.md "No new tests", GH-831). These are manual checks, kept here with
`provenance.jsonl` (one row per witness: `ac, title, command, exit_code, passed, output_snippet, notes, revision, timestamp`).
Plan: `PROJECT/2-WORKING/GH-1325-PROMOTION-FLOW.md`.

| File | What it is |
|---|---|
| `witness_defer.py` | Part B. Drives the real `merge_cleanup.py --record-sweep ... --defer-to-promotion` against throwaway primaries. D01-D17, D19-D23. |
| `witness_promotion.py` | Part A. P01-P36b drive the real `wave_reconcile.py` CLI; Q00-Q25 call the same functions in process with one patched `gh` answer each. |
| `defer-witnesses.log` / `promotion-witnesses.log` | Captured output of the run at the head named in each row. Part B 22/22 (plus D18, the manual base replay), Part A 63/63 (plus P24, the manual before/after), deliberate breaks 25/25 (one run at `576758be7`, see the last section). |
| `witness_mutations.py` / `mutation-witnesses.log` | Deliberate-break receipts M1-M25: one behaviour broken in a scratch COPY, exactly the named witnesses must turn red (below). Runs the six Part A copies in parallel, staggered. |
| `provenance.jsonl` | 112 rows (D01-D23, P01-P36b, Q00-Q25, M1-M25), all `passed: true`. |

## How to rerun

Use a disposable full clone (never the task clone or the primary), with the Jog primary pin out of the way for Part B.

```
python3 TESTS-RESULTS/2026-12-19+GH-1325/witness_defer.py <clone> <provenance.jsonl>
python3 TESTS-RESULTS/2026-12-19+GH-1325/witness_promotion.py <clone> <new-empty-scratch-dir> <provenance.jsonl>
python3 TESTS-RESULTS/2026-12-19+GH-1325/witness_mutations.py <clone> <new-empty-scratch-dir> <provenance.jsonl>
```

Run them as the real operator would, with a working `gh` login passed by `GH_TOKEN` (the run log is read with `gh run view --log`,
which needs a token) and an empty `HOME`, `GIT_CONFIG_GLOBAL=/dev/null` and `GIT_CONFIG_NOSYSTEM=1` (the GH-1797 Jog pin lives in
global git config). Part A binds each fixture clone's origin to the canonical GitHub URL and reaches the throwaway bare remote
through `url.<remote>.insteadOf`, because the promotion modes read origin's raw URL for the repository identity.

Part A builds a throwaway bare remote from real `development`/`main` history and moves its `development` ref with
`update-ref`. Nothing is pushed to GitHub. `gh` is used read-only (`run view`, `pr view`, `pr list`); dispatch and PR creation are faked in process.

## What each requirement is witnessed by

| Requirement | Positive | Red controls (the unchanged or wrong input that must be refused) |
|---|---|---|
| A: verify a promotion run | P01 real run 49030559739 qualifies | P02 real failed run, no receipt. P03 nonexistent run. P05-P08 wrong gate, failed result, rc 1, `tier` key. P09 one bad MIDDLE entry among five (a first-entry-only verifier would pass it). P02 is deliberately a pair (a failed run also has no receipt); Q18 isolates the empty selection with a successful run. P10 two tested commits. P11 human commit after the tested commit. P12 bot commit touching an undeclared path. P22 a bot commit adds an undeclared path and a later bot commit deletes it (net diff empty; every commit's paths are checked). P24 before/after: the pre-fix net-diff verifier qualified that range (exit 0), the fixed one refuses (exit 1). P13 real current `development`. P14 stale local ref. P15 unreachable origin. Q01 dispatch head not the tested commit. Q02 run not success. Q03 deferred log line. |
| A: PR recheck at the live head | Q05, P23 (a bot change to a declared path that a later bot commit reverts still qualifies) | P04 merged PR. Q06 head not in history. Q07 head moved to a human commit. Q16 PR from another branch at a qualifying head. Q17 fork PR named `development`. |
| A: dispatch uses the run it returned | Q10 (run id from the URL, watched by id and repo), Q12b | Q08 URL for another repository. Q09 no URL: refused after one dispatch, nothing watched. Q11 watch failure is exit 2 with the run id. Q12 a completed watch followed by a failing verifier is exit 1. |
| A: open the PR, never merge | Q13 (READY line pins `--repo` and the full verified SHA with `--match-head-commit`), P21 | Q15 no command issued was a merge or a push. Q23 the PR head moved to a human commit after creation. Q21 fork PR is not reused. Q22 the temporary PR body is removed when `gh pr create` times out. |
| A: one repository identity | P20, Q19 (every spied gh argv ends `--repo <origin repo>`) | P27/P27b conflicting `GH_REPO`. P28 non-GitHub origin. Q24 a live dispatch under a conflicting `GH_REPO` issues no gh or fetch command. |
| A: dry runs mutate nothing | P26 (no ref or `FETCH_HEAD` change in a clone with no `origin/development`, all three modes) | M10 |
| A: tracking ref resolved by full name | P01 | P29 a tag named `origin/development` at a qualified commit does not hide the fetched tip. |
| A: argument discipline | P20 dry-run | P17-P19, P30-P35 refusals: id 0, negative ids, a second mode hidden by `0`, `--promotion-pr 0`, `--offline`. |
| B: composed terminal `deferred` verdict | D01, D02 | D03 rerun refused. D04 per-batch policy. D05 Small gate. D06 undeclared policy. D07-D08 empty or blank evidence. D09-D17 see the log. D20 a resumed batch whose sweep inputs describe fewer landings is refused, then recorded after the refresh. D21 conflict-site format. D22 Step 6 documents the file with no `verdict:` first line. D18 base replay: pristine `origin/development@1927cb730` exits 2 "unrecognized arguments: --defer-to-promotion". |

Isolation rule for the red controls (P02 is the stated exception, isolated by Q18): each control mutates one input and asserts that only its named predicate refused
(`only=` and `nfail=` in `witness()`); the positive control in the same run proves the other predicates pass.

## Smoke (GH-1088)

The witnesses double as the smoke receipts, because they run the changed entry points for real.

| Entry point | Main path | Adjacent path |
|---|---|---|
| `wave_reconcile.py --verify-promotion` | P01 | P16 (recovery after refusal), P14 (stale local ref) |
| `wave_reconcile.py --dispatch-promotion` | P20 (dry-run) | Q08-Q12b (patched `gh`), Q24 |
| `wave_reconcile.py --open-promotion-pr` | P21 (dry-run) | Q13 (create faked) |
| `merge_cleanup.py --record-sweep --defer-to-promotion` | D01 | D03 (second invocation on the same batch) |

## Limits (stated plainly)

- **No live dispatch and no live PR creation.** Dispatch and `gh pr create` were never run against GitHub; they are covered by
  `--dry-run` and by patched `gh` answers (Q08-Q13). The first real use will exercise them. In particular, that `gh workflow run`
  prints the run URL on the installed gh (2.101.0; its help says "will be returned if available") is **unverified live**: Q10 feeds a
  URL in, and Q09 shows the refusal when none comes back.
- **No live queued-run mismatch.** All six real successful dispatch runs examined had `run.headSha == tested_commit`
  (49030559739, 49019848654, 48643135462, 47010424600, 46347349476, 46074422792). Q01 substitutes the reported head.
- **Q03 substitutes the deferred log line at the reader.** No real run log containing it was available. Q00 and P01 show the
  real clean log passes.
- **Q05, Q10-Q13, Q16, Q17, Q21-Q23 use patched or faked `gh` answers** because no open promotion PR exists to read.
- **Readiness is point-in-time.** "READY TO MERGE" is verified for the printed SHA at that moment; the merge is the operator's.
- **Deliberate substitution of the issue's sentence "records origin/development at dispatch".** The check is
  `tested_commit == run.headSha`, with only bot commits after it, re-checked against the PR head. There is no local dispatch record.
- Part B's first run failed 15 of 17 because the GH-1797 Jog primary pin is read from global git config. The witness now runs
  the CLI with an empty `HOME`, `GIT_CONFIG_GLOBAL=/dev/null` and `GIT_CONFIG_NOSYSTEM=1`; that was a fixture defect, not a code defect.
- Part A's first run reported 5 failures. They came from the witness helper (it counted only continuation FAIL lines, and the
  in-process `gh` calls lacked `GH_REPO`), not from the code: every refusal printed the expected single check. Fixed in
  `158e94998`, and the provenance file was reset to the passing run.

## Source provenance

Ported selectively from the read-only clone `XYZ-forge-gh1325-promotion-flow-2026-11-03` (HEAD
`e0e97ab1ab55847996f84d8e082ca4ebd6b83039`, 27 local commits, never pushed). Backups:
`_backups/XYZ-forge/2026-12-15_114958/zips/` and `_backups/XYZ-forge/2026-11-30_091434/zips/`. Its QA approvals are stale and
were not used. Its `releases.db`/`sql` rows and relay threads were not replayed.

## Final QA round 1 (Codex) and what changed

Round 1 asked for four changes, all taken: S1 per-commit path validation (`git log --name-only -m` union instead of the
endpoint diff; P22, P23, P24), S2 PR source identity (`headRefName == development`, not cross-repository; Q16, Q17), S3 the
generated batch text in `batch_record.py` reworded so a batch awaiting a covering hosted `clean` stays pending, S4 the
witness claims (P09 mutates a middle entry, Q18 isolates the empty selection, Q15 spies the commands routed through `wr._promo_sh`,
now installed for the whole in-process part: 62 commands, none a merge or push; see the scope note below). The first Part A run after the fix also reset `provenance.jsonl` rows P/Q before re-recording.

## Final QA round 2 (Codex) and what changed

S1-S3 were closed. Two more `[Should]` items and one evidence request were taken:

- **S4 (rest):** Q15 only spied the segments that installed a spy. `spy_sh` is now installed as `wr._promo_sh` before the first
  promotion call and restored to itself, so Q05-Q07, Q16-Q18 and the dispatch cases are covered too (scope narrowed again in round 3, below).
- **S5:** `promotion_fetch` used `git fetch origin development main`, which leaves `origin/development` stale in a clone whose
  fetch mapping excludes it. It now maps explicit destinations (the pattern `pull_upstream` uses). P25 builds such a clone
  (`remote.origin.fetch` restricted to `main`, stale tracking ref at the publishing commit, remote advanced to human commits):
  fixed code updates the ref and refuses; the plain fetch (M4) leaves it stale and P25 turns red.
- **Deliberate breaks (fix-delta coverage):** `witness_mutations.py` copies `utils/py` or the merge-cleanup scripts to scratch, breaks one
  behaviour in the copy and runs the existing witness against it. Results (`mutation-witnesses.log`):

| Mutation | Witness that must turn red | Observed |
|---|---|---|
| M1 verifier checks only the first receipt entry | P09 | red: P09 |
| M2 empty-selection refusal removed | Q18 | red: P02, Q18 |
| M3 PR source check removed | Q16, Q17 | red: Q16, Q17 |
| M4 plain fetch, no explicit destinations | P25 | red: P25 |
| M5 endpoint diff instead of every commit's paths | P22 | red: P22 |
| M6 generated batch text restored to the old wording | D19 (rendered text) | red: D19 |

## Final QA round 3 (Codex): the spy's scope, stated exactly

Q15 observes only commands routed through `wr._promo_sh`. It does **not** observe (a) the receipt reader's own `git ls-tree` and
`git show` (`committed_qualifications` calls `subprocess.check_output` directly) or (b) the `gh run watch` call, which is a direct
`subprocess.run` captured as `watched` and asserted by Q10 (`["gh","run","watch","2","--repo","HiQS-Labs/XYZ-forge"]` after the CodeRabbit round; `--exit-status` was dropped). The Q15 title, log and
provenance row now say so. That the promotion modes have no merge or push path is a separate, source-inspection kind of evidence:
in the promotion block (`PROMOTION_WORKFLOW` to `def main`, `utils/py/wave_reconcile.py`), the only `git`/`gh` invocations are
`fetch`, `rev-parse`, `cat-file`, `merge-base`, `log`, `ls-tree`/`show` (reader), `gh run view|list|watch`, `gh workflow run`,
`gh pr view|list|create`; the sole occurrence of `merge` as a verb is the printed advice `gh pr merge N --merge` (a string in
an output line, never an argv). Recomputed: Part A 43/43, 69 rows, all `passed: true`.

## CodeRabbit fix round (PR #1968, 2026-12-19)

CodeRabbit's review of `f0111a92c` (11 inline findings, 2 in the review body) was triaged by the operator into 12 items plus two
judgment calls; the full table with dispositions is in `PROJECT/2-WORKING/GH-1325-PROMOTION-FLOW.md` ("CodeRabbit fix round").
Every item that changed code has a new or updated witness and a deliberate break, run against a scratch COPY (M7-M22). The
one declined item is the PR body staleness (a reused PR's body keeps its run and SHA): the heading says "checked before opening",
overwriting would clobber operator edits, and `--verify-promotion N --promotion-pr P` is the recheck.

| Mutation | Witness that must turn red |
|---|---|
| M7 final PR head check skipped | Q23 |
| M8 `--repo` dropped from every gh command | P20, Q10, Q19 |
| M9 conflicting `GH_REPO` accepted | P27, P27b, Q24 |
| M10 `--verify-promotion --dry-run` fetches and verifies | P26 |
| M11 tracking ref resolved by its short name | P29 |
| M12 non-positive ids accepted | P30, P32, P33 |
| M13 run id 0 not counted as a mode | P31 |
| M14 `--offline` allowed with a promotion mode | P34 |
| M15 dispatch URL for another repository accepted | Q08 |
| M16 watch failure no longer exit 2 | Q11 |
| M17 fork PRs not filtered | Q21 |
| M18 temporary PR body not removed on timeout | Q22 |
| M19 merge command pins a short SHA | Q13 |
| M20 composer ignores the landing set | D20 |
| M21 conflict sites rendered the old way | D21 |
| M22 Step 6 says the evidence file has a `verdict:` first line | D22 |

Safety of the deliberate breaks: every Part A mutation is exercised through `--dry-run`, faked `gh` answers or read-only `gh`
calls, so a mutated copy cannot dispatch a workflow, create a PR, merge or push (M13 keeps the presence-based `any(...)` so that
a run id of 0 still reaches the promotion path and is refused there). A first mutation run showed M11 not red because P29 raised
`IndexError` on a one-line output instead of recording a failure; the witness now joins the last two output lines.

## CodeRabbit fix round 2 (PR #1968, 2026-12-19, review of `4a6fb2145`)

Three new findings; each was re-checked against the code (the review text is untrusted data). Fix commit `38facf485`.

| # | Finding | Disposition | Witness / deliberate break |
|---|---|---|---|
| 1 | Major: a hostless `--repo OWNER/NAME` follows `GH_HOST`, so a dispatch could go to a same-named repository on another server | Fixed: every gh argv and printed command names `github.com/<origin OWNER/NAME>` (`_promo_target`), and a `GH_HOST` that is not github.com is refused (exit 2). Reproduced on gh 2.101.0: with `GH_HOST=ghes.invalid.example`, `gh repo view HiQS-Labs/XYZ-forge` tried that host | P20, P36 (red), P36b (positive control, `GH_HOST=GITHUB.COM/`), Q10, Q13, Q19, Q25 / M23, M24 |
| 2 | Minor: Step 6 offers `--defer-to-promotion` to a Small-gate batch the composer refuses | Fixed in the docs (the composer is unchanged): terminal deferral is only for a batch whose Sweep inputs print "Full sweep deferred to the promotion dispatch"; a passed Small sweep is a `verdict: clean` file for plain `--record-sweep` | D23 / M25 |
| 3 | Minor: plan frontmatter lacks `effort`, `complexity`, `risk`, `phases` | Fixed (`3`, `4`, `3`, `8`; PDDA "Triage ratings for medium-large work", 1-5 scales, `phases` a positive integer) | frontmatter |

The mutation run for this round: run 1 turned 15 of 25 red; the other ten (M7-M9, M15-M19, M23, M24) failed with GitHub HTTP 403
"API rate limit exceeded" inside their Part A copies (the 5,000/hour limit is shared with other tools). They were re-run alone with two
workers (`WIT_ONLY`, `WIT_WORKERS`) after the limit reset: 10/10 red. `mutation-witnesses.log` shows the red line from whichever run
produced it, with this note at the top. Part A and Part B were single clean runs at `38facf485`.

## Re-run with an exact red set, 2026-12-21 (#1979)

The CodeRabbit thread on `witness_mutations.py` was right: a run passed when the expected witnesses were red, even if unrelated
ones were red too. The check now requires the red set to **equal** the expected set, so an outage or a rate limit fails the run.

- All 25 mutations, Part A (63/63) and Part B (22/22) were re-run at `576758be7` (this branch with `development` at `6f2e550ed`
  merged). 25/25 turned exactly the named witnesses red. The logs and 110 of the 112 `provenance.jsonl` rows are from this run;
  D18 and P24 are the earlier manual rows. These results replace the two-run mutation log described above.
- M10-M14 had shown 18-19 unrelated red witnesses in the old log. Each now shows only its named witnesses, so the extras came from
  the environment, not from the mutations.
- M2, M8 and M23 have real extra witnesses, now part of their expected sets: P02 also asserts the empty-selection line; P21, P36b
  and Q09 read the same bound repository name.
