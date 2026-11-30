# GH-1727 manual checks: Jog defers, not parks, on GitHub quota/transient failures

Manual evidence under AGENTS.md *No new tests* (GH-831). Nothing here is under `test/` or registered in
`validate.sh`. `build-overlay.py` writes a throwaway copy of `test/gh280-jog-marathon-adapter.sh` into a
disposable clone with `stub-preamble.sh` (mode-driven stub `gh`) and `cases.sh` (the GH-1727 cases) added,
runs it with `TEST_SOFT_FAIL=1`, and deletes the copy. Reproduce from a disposable full clone:
`python3 TESTS-RESULTS/2026-11-30+GH-1727/build-overlay.py "$PWD" && TEST_SOFT_FAIL=1 bash test/zz-gh1727-manual.sh; rc=$?; rm -f test/zz-gh1727-manual.sh; exit $rc`.

| Run | Revision | Result |
|---|---|---|
| Existing `gh280-jog-marathon-adapter.sh` | candidate `e0a4bbb79` (code unchanged since; docs and receipts only after) | 270 pass, 0 fail (`candidate-gh280-suite.out`) |
| GH-1727 overlay | candidate `7dfd07caa` | 36/36 GH-1727 cases pass; whole copy 314 pass, 0 fail (`candidate-overlay.out`) |
| GH-1727 overlay (red control) | `origin/development@ed2faea19` | 7 pass, 28 fail (`base-redcontrol.out`, run at the earlier 35-case revision); the 7 passes are unchanged-behaviour controls |
| Mutant: `timeout` not deferrable | `7dfd07caa` + one-line mutation | 35 pass, 1 fail: the timeout case (`mutant-timeout-overlay.out`) |
| `ci-local.sh --fast`, pre-push gates | `e95875466` | green (`ci-local-fast.out`, `prepush-gates.out`) |
| `utils/pdda/pdda.sh run` | candidate | exit 0, no errors (`pdda-run.out`) |

The base failures are first-hand and for the intended reason: M1 `jog run` parks the row with `hold-check-unavailable: live issue lookup failed` and exits 0; `retry-build` parks and returns 0; the checkpoint wake parks and publishes a `published` journal; L1 parks both rows with `hold: issue after #42` (the failed lookup counted as an open reference); L2 makes two #42 GraphQL lookups before the known hold; M7 publishes a parked 901 instead of its reconciled `pending`. The fixture is reset before M3, the dependency group, L1 and L2, so those base transitions are independent; M6 reuses M5's fixture, so its publication-error ordering is established by the candidate run only. The 7 base passes are unchanged-behaviour controls, not red controls. The spin red control (M2) is not applicable on base (no deferral `break` to mutate).

## Cases (candidate, all pass)

Classifier table (11 real `gh` strings and `TimeoutExpired`); M1 plain `jog run` (exit 2, named stop, exact reset time,
row `pending||0`, no execution, one REST + one GraphQL + one `rate_limit` call); M2 spin red control (continue-mutation
repeats the first row's GraphQL lookup); M3 `retry-build` (exit 2, distinct message, row untouched, one attempt per endpoint);
dual-failure precedence (malformed REST + GraphQL limit gives the GraphQL window; REST limit + GraphQL generic error is
deferred, not parked; REST limited but GraphQL answers is admitted; network is deferred with no hint; auth and unknown stay
`hold-check-unavailable`); REST normalisation (`body:null` accepted, absent `body` falls back to GraphQL, real `status:held`
over REST parks with the exact string); dependency, dry run and live (`Notes after #42`: rate-limited #42 defers and both rows stay unchanged live; with `status:held` it parks
with zero #42 lookups; closed issue and merged PR resolve; closed-unmerged PR stays open and holds, including a repo named `issues`; `merged_at` of `true`, `"not-a-timestamp"`, a date-only, timezone-less or impossible (Feb 30, hour 25) value is not MERGED); checkpoint wake M5
(exit 2, `jog: checkpoint held: hold check deferred:`, journal phase `published`, primary HEAD and remote `development`
unchanged, row pending) and M6 (origin unreachable at close-out: deferral line printed first, publication stop wins, journal
retained at `committed`).

## Smoke (Step 7, GH-1088)

Main path: M5, a checkpoint wake that hits a quota failure. Adjacent path: the same fixture once GitHub answers again
(`body_null`, `dep_done`, `rest_rl_gql_ok`): the hold check admits and the dry run reaches `preflight: ready`, parking
nothing.

## Earlier owned work

M7 covers a checkpoint wake whose first effect is an orphan-lease reconcile (row 901 `running` with a dead lease at start, committed and pushed first): the reconcile publishes (remote `development` advanced by a ledger-only commit, row 901 `pending`) and the deferral still exits 2 with the named stop. A wake that first completes a full Marathon task before the deferral is not built; it would exercise the same unchanged `checkpoint.finish()` call.
