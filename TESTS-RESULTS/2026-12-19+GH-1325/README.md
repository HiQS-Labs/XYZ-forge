# GH-1325: manual witnesses and smoke receipts

No suite, registry entry or gate was added (AGENTS.md "No new tests", GH-831). These are manual checks, kept here with
`provenance.jsonl` (one row per witness: `ac, title, command, exit_code, passed, output_snippet, notes, revision, timestamp`).
Plan: `PROJECT/2-WORKING/GH-1325-PROMOTION-FLOW.md`.

| File | What it is |
|---|---|
| `witness_defer.py` | Part B. Drives the real `merge_cleanup.py --record-sweep ... --defer-to-promotion` against throwaway primaries. D01-D17. |
| `witness_promotion.py` | Part A. P01-P21 drive the real `wave_reconcile.py` CLI; Q00-Q15 call the same functions in process with one patched `gh` answer each. |
| `defer-witnesses.log` / `promotion-witnesses.log` | Captured output. Part B 18/18 (plus D18, the manual base replay), Part A 43/43 (plus P24, the manual before/after), deliberate breaks 6/6. |
| `witness_mutations.py` / `mutation-witnesses.log` | Deliberate-break receipts M1-M6: one behaviour broken in a scratch COPY, the named witness must turn red (below). |
| `provenance.jsonl` | 69 rows (D01-D19, P01-P25, Q00-Q18, M1-M6), all `passed: true`. |

## How to rerun

Use a disposable full clone (never the task clone or the primary), with the Jog primary pin out of the way for Part B.

```
python3 TESTS-RESULTS/2026-12-19+GH-1325/witness_defer.py <clone> <provenance.jsonl>
python3 TESTS-RESULTS/2026-12-19+GH-1325/witness_promotion.py <clone> <new-empty-scratch-dir> <provenance.jsonl>
```

Part A builds a throwaway bare remote from real `development`/`main` history and moves its `development` ref with
`update-ref`. Nothing is pushed to GitHub. `gh` is used read-only (`run view`, `run list`, `pr view`, `pr list`).

## What each requirement is witnessed by

| Requirement | Positive | Red controls (the unchanged or wrong input that must be refused) |
|---|---|---|
| A: verify a promotion run | P01 real run 49030559739 qualifies | P02 real failed run, no receipt. P03 nonexistent run. P05-P08 wrong gate, failed result, rc 1, `tier` key. P09 one bad MIDDLE entry among five (a first-entry-only verifier would pass it). P02 is deliberately a pair (a failed run also has no receipt); Q18 isolates the empty selection with a successful run. P10 two tested commits. P11 human commit after the tested commit. P12 bot commit touching an undeclared path. P22 a bot commit adds an undeclared path and a later bot commit deletes it (net diff empty; every commit's paths are checked). P24 before/after: the pre-fix net-diff verifier qualified that range (exit 0), the fixed one refuses (exit 1). P13 real current `development`. P14 stale local ref. P15 unreachable origin. Q01 dispatch head not the tested commit. Q02 run not success. Q03 deferred log line. |
| A: PR recheck at the live head | Q05, P23 (a bot change to a declared path that a later bot commit reverts still qualifies) | P04 merged PR. Q06 head not in history. Q07 head moved to a human commit. Q16 PR from another branch at a qualifying head. Q17 fork PR named `development`. |
| A: dispatch picks its own run | Q12 | Q08-Q11 none, one, two new runs; no baseline; no run appears. |
| A: open the PR, never merge | Q13, P21 | Q15 no command issued was a merge or a push. |
| A: argument discipline | P20 dry-run | P17-P19 refusals. |
| B: composed terminal `deferred` verdict | D01, D02 | D03 rerun refused. D04 per-batch policy. D05 Small gate. D06 undeclared policy. D07-D08 empty or blank evidence. D09-D17 see the log. D18 base replay: pristine `origin/development@1927cb730` exits 2 "unrecognized arguments: --defer-to-promotion". |

Isolation rule for the red controls (P02 is the stated exception, isolated by Q18): each control mutates one input and asserts that only its named predicate refused
(`only=` and `nfail=` in `witness()`); the positive control in the same run proves the other predicates pass.

## Smoke (GH-1088)

The witnesses double as the smoke receipts, because they run the changed entry points for real.

| Entry point | Main path | Adjacent path |
|---|---|---|
| `wave_reconcile.py --verify-promotion` | P01 | P16 (recovery after refusal), P14 (stale local ref) |
| `wave_reconcile.py --dispatch-promotion` | P20 (dry-run) | Q09-Q12 (patched `gh`) |
| `wave_reconcile.py --open-promotion-pr` | P21 (dry-run) | Q13 (create faked) |
| `merge_cleanup.py --record-sweep --defer-to-promotion` | D01 | D03 (second invocation on the same batch) |

## Limits (stated plainly)

- **No live dispatch and no live PR creation.** Dispatch and `gh pr create` were never run against GitHub; they are covered by
  `--dry-run` and by patched `gh` answers (Q08-Q13). The first real use will exercise them.
- **No live queued-run mismatch.** All six real successful dispatch runs examined had `run.headSha == tested_commit`
  (49030559739, 49019848654, 48643135462, 47010424600, 46347349476, 46074422792). Q01 substitutes the reported head.
- **Q03 substitutes the deferred log line at the reader.** No real run log containing it was available. Q00 and P01 show the
  real clean log passes.
- **Q05, Q12, Q13, Q16, Q17 use patched or faked `gh` answers** because no open promotion PR exists to read.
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
`subprocess.run` captured as `watched` and asserted by Q12 (`["gh","run","watch","2","--exit-status"]`). The Q15 title, log and
provenance row now say so. That the promotion modes have no merge or push path is a separate, source-inspection kind of evidence:
in the promotion block (`PROMOTION_WORKFLOW` to `def main`, `utils/py/wave_reconcile.py`), the only `git`/`gh` invocations are
`fetch`, `rev-parse`, `cat-file`, `merge-base`, `log`, `ls-tree`/`show` (reader), `gh run view|list|watch`, `gh workflow run`,
`gh pr view|list|create`; the sole occurrence of `merge` as a verb is the printed advice `gh pr merge N --merge` (a string in
an output line, never an argv). Recomputed: Part A 43/43, 69 rows, all `passed: true`.
