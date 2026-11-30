# GH-1727 manual checks: Jog defers, not parks, on GitHub quota/transient failures

Manual evidence under AGENTS.md *No new tests* (GH-831). Nothing here is under `test/` or registered in
`validate.sh`. `build-overlay.py` writes a throwaway copy of `test/gh280-jog-marathon-adapter.sh` into a
disposable clone with `stub-preamble.sh` (mode-driven stub `gh`) and `cases.sh` (the GH-1727 cases) added,
runs it with `TEST_SOFT_FAIL=1`, and deletes the copy. Reproduce from a disposable full clone:
`python3 TESTS-RESULTS/2026-11-30+GH-1727/build-overlay.py "$PWD" && TEST_SOFT_FAIL=1 bash test/zz-gh1727-manual.sh; rc=$?; rm -f test/zz-gh1727-manual.sh; exit $rc`.

| Run | Revision | Result |
|---|---|---|
| Existing `gh280-jog-marathon-adapter.sh` | candidate `916c56c61` | 270 pass, 0 fail (`candidate-gh280-suite.out`) |
| GH-1727 overlay | candidate `916c56c61` | 27/27 GH-1727 cases pass; whole copy 301 pass, 0 fail (`candidate-overlay.out`) |
| GH-1727 overlay (red control) | `origin/development@ed2faea19` | 7 pass, 20 fail (`base-redcontrol.out`); the 7 passes are unchanged-behaviour controls |
| `utils/pdda/pdda.sh run` | candidate | exit 0, no errors (`pdda-run.out`) |

The base failures are for the intended reason in the first cases (the classifier is absent; M1 `jog run` parks the row
with `hold-check-unavailable: live issue lookup failed`, exit 0; `retry-build` parks and returns 0; the checkpoint
wake parks and publishes a `published` journal). The later dry-run cases fail on base only as a consequence: M1 already parked
the row, so the dry run has an empty queue. The spin red control (M2) is not applicable on base (no deferral `break` to mutate).

## Cases (candidate, all pass)

Classifier table (11 real `gh` strings and `TimeoutExpired`); M1 plain `jog run` (exit 2, named stop, exact reset time,
row `pending||0`, no execution, one REST + one GraphQL + one `rate_limit` call); M2 spin red control (continue-mutation
repeats the first row's GraphQL lookup); M3 `retry-build` (exit 2, distinct message, row untouched, one attempt per endpoint);
dual-failure precedence (malformed REST + GraphQL limit gives the GraphQL window; REST limit + GraphQL generic error is
deferred, not parked; REST limited but GraphQL answers is admitted; network is deferred with no hint; auth and unknown stay
`hold-check-unavailable`); REST normalisation (`body:null` accepted, absent `body` falls back to GraphQL, real `status:held`
over REST parks with the exact string); dependency (`Notes after #42`: rate-limited #42 defers; with `status:held` it parks
with zero #42 lookups; closed issue and merged PR resolve; closed-unmerged PR stays open and holds); checkpoint wake M5
(exit 2, `jog: checkpoint held: hold check deferred:`, journal phase `published`, primary HEAD and remote `development`
unchanged, row pending) and M6 (origin unreachable at close-out: deferral line printed first, publication stop wins, journal
retained at `committed`).

## Smoke (Step 7, GH-1088)

Main path: M5, a checkpoint wake that hits a quota failure. Adjacent path: the same fixture once GitHub answers again
(`body_null`, `dep_done`, `rest_rl_gql_ok`): the hold check admits and the dry run reaches `preflight: ready`, parking
nothing.

## Not exercised

`[Unverified — needs clone run]` A checkpoint wake that publishes earlier owned work and then defers a later task: it needs a
second completing task in one wake, which this fixture does not build. The code path is the unchanged `checkpoint.finish()`
that already publishes a wake's own delta, called before the new exit.
