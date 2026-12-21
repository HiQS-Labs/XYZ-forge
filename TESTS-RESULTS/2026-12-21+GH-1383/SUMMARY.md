# GH-1383 `--landing-plan local` — verification receipts (2026-12-21)

Code under test: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (`run_local_landing` and helpers,
the `local` choice, `default_landing_plan`, the list form of `run_local_wave_reconcile`). Suites and the
smoke ran on commit `7fc4a29d7`. The only later code commit, `aee9f8622`, changes the test file alone: it
looks up `_origin_slug` per test, so a run against the base fails per test instead of at import. The
mutation run below used that later test file.

## Focused suites (disposable verify clone of `7fc4a29d7`, unsandboxed)

| Suite | Result |
|---|---|
| `python3 test/gh534_phase_b_tests.py` | 95 tests OK (1371s), including the 23 in `TestGh1383LocalLanding` |
| `python3 test/gh436-merge-cleanup.py` | 309 tests OK (1012s); regression coverage for `direct` and `group` |
| `python3 test/gh534_phase_a_tests.py` | 46 tests OK (565s) |
| `python3 test/gh534_phase_c_tests.py` | 129 tests OK (2417s) |

No new suite or registry entry (GH-831): the new class lives in the existing phase-b module, which
`test/gh436-merge-cleanup.py` already collects.

## Red controls

- `red-control-base.txt`: this branch's test class against the base `merge_cleanup.py` (9094ea219):
  23 of 23 error. That failure is shallow (the helper does not exist on the base), so the mutations
  below are the behavioural controls.
- `mutations.txt`: eight one-line mutations of the new code, each run against its named test. All
  eight turn their test red, and the unmutated class passes:
  M1 environment not sanitized (A1), M2 reconcile SHA saved after push two (A1), M3 no folded Jog check
  (A9), M4 no ledger-only conflict filter, so B1 would run on a CHANGELOG conflict (A2b), M5 a reconciled
  re-run exits 0 while QA is pending (A5), M6 a lost acknowledgement replays the writer (A5 variant),
  M7 an interrupted issue creation is not detected (A5 variant), M8 `--strategy merge` overrides a
  squash project (A8).

## Smoke (GH-1088): the real hook, the real `validate.sh` and the real writer

`smoke-script.py.txt` builds a disposable bare origin from this branch's tree. It adds two PR branches,
each with a ledger-only edit (`roadmap update --raw-text` on two different rows), so both change the same
generation line and conflict. It then runs `main()` in process with the phase-b stub GitHub. The only
substitution is the origin slug, because the origin is a bare path. The suite and both pushes run
with the stub GitHub removed from the environment.

**Main path** (`smoke-main.log`): exit 4 (landed, QA pending), 2556s in total.

| Phase | Observed |
|---|---|
| Fold | PR #1 merged clean; PR #2 conflicted on the ledger, B1 resolved it (`keep=theirs`, replay 1 op) |
| Full suite, once, on the candidate | `./validate.sh --parallel 4` green, 408/408 suites, 1507s |
| Push one (leased on the base) | the hook classified the ledger-only diff as docs: "documentation gate GREEN in 354s"; no second full run |
| Confirm | both PRs MERGED at their pins, `mergeCommit` = their own merge commits |
| Reconcile | the real `wave_reconcile.py --pr 1 2` ran once (31s); one commit `chore: reconcile after PRs #1, #2` |
| Push two | 426s through the hook |
| Origin | base → `Merge pull request #1` → `Merge pull request #2` → reconcile; each merge's `^2` is its pin |

So the full suite ran once, both pushes went through the hook, and the writer ran once.

The reconcile commit rewrote one plan doc from the stub's canned issue answers. That is an artifact of
the stub GitHub, not of the landing.

**Adjacent path: re-run of the same command** (`smoke-rerun.log`): exit 4 in 0.1s, "already landed and
reconciled; nothing cloned or pushed", the same batch id, and the same record/sweep/review lines.

**First attempt** (`smoke-run1-env-leak-excerpt.log`): the stub GitHub leaked into `validate.sh`
(`gh777-start-task-prior-art.sh` and `gh267-express-skill.sh` read the stub). The suite went red, and the
landing stopped with "the full suite failed on …" and nothing pushed. This is the real-path A4
behaviour. The harness was then fixed to give the suite a real environment.

## Not covered here

- A real GitHub batch: the spec's rubric run (push count and time per phase against live PRs) is the
  operator's first batch after merge. Forge's `.merge-cleanup.json` is unchanged; `local` stays an
  explicit choice until then.
