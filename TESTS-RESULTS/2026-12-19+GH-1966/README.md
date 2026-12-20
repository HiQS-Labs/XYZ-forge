# GH-1966 evidence: shebangs for the GH-1910 race probes

Manual check (AGENTS.md *No new tests*, GH-831): the repo's own shellcheck scan before and after a two-line fix,
then `ci-local.sh --fast` once. Nothing is added to any suite.

The scan is the exact command in `ci-local.sh` (`shellcheck_tracked`, default width 4), shellcheck 0.11.0:

```
git ls-files -z -- '*.sh' | xargs -0 -P 4 -n 1 shellcheck -S error
```

Base `94e0e8b38a76ddc3301668afb77f58a0a3b61aa6` (origin/development, 2026-12-19). Fix commit
`7c04c6454a68249bb6cc7338e383fd899bc0e37e`. Both runs were in a disposable full clone of the canonical origin; its
HEAD, `core.bare`, origin and local `user.email` were the same before and after the runs.

| Run | Tree | Result |
|---|---|---|
| `shellcheck-before.log` (red control) | base, unfixed | exit 1: two findings, SC2148 at line 1 of `TESTS-RESULTS/2026-12-12+GH-1910/race-probe.sh` and `race-probe-2.sh`; 708 tracked `.sh` files, no other finding |
| `shellcheck-after.log` | fix commit | exit 0, no findings, 708 tracked `.sh` files |
| `ci-local-fast.log` | fix commit | exit 0, all 7 steps passed, including `shellcheck tracked scripts` (clone path redacted as `<VERIFY_CLONE>`) |

Adjacent path (the issue's own single-file form): `git show <rev>:<path> | shellcheck -S error -` on each file exits
1 at the base and 0 at the fix commit.

Also checked:

- `git diff 94e0e8b38 7c04c6454 -- TESTS-RESULTS/2026-12-12+GH-1910/` adds exactly one line per file, `#!/usr/bin/env bash`.
  Each file after line 1 is byte-identical to the base. Mode stays 100644.
- `bash -n` passes on both files. Their recorded invocation is `bash race-probe.sh <seed>`
  (`TESTS-RESULTS/2026-12-12+GH-1910/README.md:10`), so the shebang is a comment there and does not change how they run.
- `TESTS-RESULTS/2026-12-12+GH-1910/provenance.jsonl` lists file names only, with no digest that would go stale.
- The resulting blobs are `c9571054c6c36336f0c66d62ce3accf2076f301a` (`race-probe.sh`) and
  `2bcd9aa859850e7e301a6afd85ef8e1cf64bc76e` (`race-probe-2.sh`), the same blobs as open PR #1960's head
  `8b0de0943aeea335d53fd909a0c93d7b3638f858`. These two paths merge without conflict in either order.

Not done, by scope: the race probes were not executed (they drive the pre-push hook against a seeded suite copy);
hosted CI routes `TESTS-RESULTS/*` as docs (`utils/ci-route.sh:65`) and skips its shellcheck steps, so it is not
evidence for this change. No commit-time check was built; see the PR for the recommendation.

## Part B: pre-push shellcheck of pushed `.sh` files (operator decision 2026-12-19)

Hook commit `9a7f6667192c1ae6809475c4f904d0385ea04d7d`. All runs in a disposable full clone (identity bracket unchanged)
or, for the probe, a throwaway repo under one `mktemp -d` directory that the probe's `EXIT` trap removed.

### Real pushes through the real hook (`hook-probe.sh`, output `hook-probe-output.txt`)

`bash hook-probe.sh <task clone> 9a7f6667192c 94e0e8b38a76` clones the candidate, keeps the canonical `origin` URL (gate
admission reads it), and pushes `development` to a second remote, a local bare repository seeded at the candidate. The
docs route runs the real PDDA gate. Local paths are redacted as `<PROBE_DIR>`.

| Case | Push | Observed |
|---|---|---|
| A | adds shebang-less `TESTS-RESULTS/2026-12-19+GH-1966-probe/probe.sh`, new hook | SC2148 on that path, `shellcheck of the pushed .sh files (GH-1966) RED (exit 1) after 0s — push REFUSED`; push exit 1; remote stays at the candidate |
| E (red control) | the same commit, hook from `94e0e8b38` | docs route, PDDA GREEN, push exit 0; remote advances to it |
| B | adds the shebang to that file, new hook | `shellcheck -S error on 1 added/modified .sh file(s)`, `shellcheck clean`, docs route GREEN, push exit 0 |
| C | changes only a `.md`, new hook | no shellcheck line at all; docs route GREEN, push exit 0 |
| D | adds another shebang-less `.sh` with `shellcheck` removed from `PATH` (precondition printed: not on PATH) | `WARNING — shellcheck is not installed, so 1 added/modified .sh file(s) in this push were NOT linted`; docs route GREEN, push exit 0 |

Cases A-D use the resolved update range (`_base_ok=1`). The fallback ranges (remote SHA, or the empty tree when no base
resolves) are exercised by the gh544 fixtures below: with the old fixtures their pushes are refused by this lint.

### Existing suites (`suite-*.log`)

| Suite at `9a7f66671` | Result |
|---|---|
| `test/gh544-pre-push-gate.sh` with the fixtures from before this change (`suite-gh544-old-fixtures.log`) | 101 pass, 20 fail: every failing case pushes the shebang-less `utils/hq/hq.sh`, which the new lint refuses before the route under test runs. This is why the twelve fixture lines now write a shebang. |
| `test/gh544-pre-push-gate.sh` | 121 pass, 0 fail |
| `test/gh365-shellcheck-parallel.sh` | 10 passed, 0 failed (S1 now names three scan sites, found 3) |
| `test/gh35-test-tiers.sh` | 72 pass, 0 fail |

No suite, `validate.sh` entry or assertion was added (GH-831).

### Final QA F1: the gh365 S1 census could not fail

Final QA round 1 found that S1 counted matches in exactly three listed files against `-le 3` (before this change,
two files against `-le 2`), so it passed for any count. Fixed at `7f40bf14da9409e92297dcc0fccd49d5e25a713f` to require
`-eq 3`. Controls in the disposable clone at that commit:

| Run | Result |
|---|---|
| `suite-gh365-f1-green.log`: suite as committed | S1 `found 3 of 3`; 10 passed, 0 failed |
| `suite-gh365-f1-red.log`: same suite with every `shellcheck -S error` / `shellcheck "` marker removed from `githooks/pre-push` in the working tree, then restored | S1 FAIL `only 2 of the 3 named sites run a shellcheck scan`; exit 1 |

S1 is a text census: a first mutation that changed only the executable line still passed, because the hook's header
comment and messages also carry the marker. The red control therefore removes every occurrence.
