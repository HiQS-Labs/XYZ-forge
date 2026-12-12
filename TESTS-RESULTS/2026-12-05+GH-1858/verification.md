# Verification GH-1858

- Plan retry: Claude Opus 5.5, round 1 Changes requested; F1/F2/O1/O2 accepted. Round 2 Approved and driver-attested, reviewed head 5f9bb6e37911. Full review and attestation in relay-system/2026-12-05/gh1858-plan-qa-retry.md.
- First existing gh534 run at ab99f15a7: 71 tests, failures=2/errors=2 (new fixture pin/head lookup mistakes and parent confirmation expectation). Completed before attempted stop; no signal sent. Identity stable.
- Corrected full gh534 file: 72 tests, OK, 378.610s at dc3966b08. TMPDIR contained within disposable verify clone. HEAD, bare=false, canonical origin and unset local email stable. Later source change is skill consent wording only; guard/test bytes unchanged.
- Red replay: same #1809-shaped regression against base guard from 1236155ed. First missing-confirmation subcase reached the fixture landing and failed because 'closure confirmation required' was absent. Later flag-bearing subcases failed on argparse too (1 failure, 5 errors); those errors are NOT counted as sensitivity proof. Candidate restored from a byte copy in finally; no shared checkout used for experiment.
- Read-only CLI smokes against actual #1809 range 85b517e965..b8a6fa5650: none exits 2 with full canonical linked set and confirmation diagnostic; 12,1340 exits 0 with the same set. Commit scan empty in both. No publication, issue changes or live destructive replay.
- Test scope: existing gh534 file only; no new suite/registry. Existing commit-authorization and local-rung rejection cases retained. NO_ENTRY.

## Final QA round 1 disposition and re-verification

F1 accepted: move final closure refusal before dependent retarget write. Injection moved to final eligibility read; assert retarget not called and no PR edit recorded. At fbb07cc30 the full existing gh534 file passed 72 tests in 574.407s, identity stable. Old-order replay (570b7ab06 guard with current test) fails both strategy subcases specifically at retarget.assert_not_called; source restored from byte copy. No live GitHub write. Live issue and comments fetched through REST after reviewer TLS error; requirements match plan (live-requirements.md).

## Final result

Final QA: Claude Opus 5.5 round 2 Approved, driver-attested, explicitly confirms whole #1858 coverage. Qualification at bcd4ada88 failed baseline evidence lint (qualification-failed.txt and baseline-lint.txt). Full push hook not run; no push/PR. No gate bypass. One manual attempt finished failed; task and verify checkouts preserved. Source unchanged since attested review. NO_ENTRY.
