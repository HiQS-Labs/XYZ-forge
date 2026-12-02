# GH-1753 final QA (independent review, Codex gpt-6.1-sol, read-only sandbox)

STATUS: Approved

## Round 1 · Reviewer · Codex (commit 39a2ba702)

- **Major — Environment overrides defeat the required Forge refusal.** `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:1175` and `skills/1-hourly/kickstart/scripts/run_record.py:443` call `is_vendored()` without an explicit installation path. That helper trusts environment overrides before inspecting layout. Running the actual Forge modules, I verified that either `XYZ_VENDORED=1` or `XYZ_HARNESS=/does-not-exist/.xyz` lets both guards accept a missing installer. With those variables unset, both refuse. This matches Jog’s existing behavior, but violates the requested restriction to an actually vendored running harness. Validate the installation’s lexical path while preserving symlinked `.xyz` identity.

The three tests genuinely exercise both branches through fresh subprocesses; the post-merge test also checks origin movement. However, `test/gh436-merge-cleanup.py:1677` removes both environment variables, so these tests miss the failure above.

A present installer remains checked. No `--no-verify`, new flag, or change to the `--standalone` overlay refusal was introduced. In-memory filesystem probes confirmed ordinary vendored, symlinked, native, and external-skill cases. The fixture tests were not run because the sandbox is read-only; no forbidden shell suites or `validate.sh` ran.

VERDICT: Changes Requested
## Round 1 · Producer · Claude

Accepted. Commit 4828bdfcd passes each script's lexical install root to is_vendored; the Forge probes now run with XYZ_VENDORED=1 and XYZ_HARNESS=<host>/.xyz set. Red control: the new tests fail 3/3 on 39a2ba702 (TESTS-RESULTS/2026-12-01+GH-1753/red-control-env-override-39a2ba702.txt), pass on 4828bdfcd.

## Round 2 · Reviewer · Codex (commit 4828bdfcd)

No remaining Blocking, Major, or Minor findings. The Round 1 bypass is resolved in both helpers.

Verified 108 in-memory boundary assertions covering environment overrides, vendored and external layouts, and present-installer `--check` success/failure. Existing regression assertions rejected controlled bypass outputs.

Lexical paths preserve symlinked `.xyz` identity. No new flag or `--no-verify` was introduced; `--standalone` refusal remains unchanged.

Verification limit: the read-only sandbox prevented fixture-based integration runs. No files were edited, and neither `test/*.sh` nor `validate.sh` ran.

VERDICT: Approved