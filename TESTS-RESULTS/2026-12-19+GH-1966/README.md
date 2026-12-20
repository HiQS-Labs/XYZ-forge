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
