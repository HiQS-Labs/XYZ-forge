---
Goal: GH-1858 final implementation QA
Date: 2026-12-05
NEXT: Host
STATUS: Approved
---

# Independent final QA, round 1

Reviewer: Claude Opus 5.5, different family from Codex author. Read-only source review; ONLY this relay file may change. No tests in relay worktree. Handback target codex-host; no manual tick changes needed.

Operational envelope: local landing CLI, human confirmation of exact GitHub-linked effect set, existing commit-closer guard preserved, no Markdown parser/new suite/schema. Review the whole diff from 1236155ed, especially:
- PROJECT/2-WORKING/GH-1858-CONFIRM-CLOSERS.md (approved plan, issue #1858 acceptance)
- skills/2-daily/merge-cleanup/scripts/merge_cleanup.py
- skills/2-daily/merge-cleanup/SKILL.md (EVERY edit requires your independently attested review)
- test/gh534_phase_b_tests.py
- TESTS-RESULTS/2026-12-05+GH-1858/verification.md and its receipts/provenance

Acceptance: display ALL body/manual linked closures even with empty commit scan; canonical repository-qualified identities; fail closed; exact --closes union comparison, rejecting missing/extra/different identities. All strategies confirm links; commit authorization stays merge-only and same-repository. Fresh re-read at preview, execute direct/B1, local rung, group decision, final group --check-closers; head pin alone cannot detect body edits. Operator supplies consent; no inference from GitHub output. No merge/hand closure. No new test file/suite/registry. Disclose non-atomic GitHub read/publication window.

Questions: Does each boundary actually enforce this, and preserve old commit-closer protection? Do tests exercise real entry points/publication refusal rather than mock away the guard? Do changes weaken old invariants or add machinery beyond the required small fix? Does SKILL.md accurately describe CLI behavior/confirmation and immediate group re-check? What prevents unchanged base from being reported delivered (red receipt asserts missing specific diagnostic; argparse errors do not count)? Are full #1858 requirements satisfied? Explicitly state whether this PR covers the WHOLE issue #1858 if approved, to support Step 9 closer proof. Grade against stated scope; no speculative infrastructure.

Evidence: existing gh534 file passed 72 tests at dc3966b08, guard/test unchanged since; candidate control at ec657ffba passed. Real read-only #1809 CLI smokes: --closes none refused with canonical set despite empty commit scan; 12,1340 passed. Base replay missing-confirmation assertion went red (later argparse errors separately disclosed). Identity unchanged. Exact approved revision qualification follows approval: ci-local.sh --fast and installed full push hook in separate disposable push clone, same manual attempt context. Do not treat intentionally subsequent qualification as executed now.

CRITICAL PLACEMENT: append the ENTIRE review at physical EOF, AFTER the complete automation block including closing triangle comment. Never insert above it or move it. Preserve existing body and marker bytes; only STATUS/NEXT headers may change. Use ### Round 1 · Reviewer · Claude. Give Verdict: Approved or Changes requested; approval sets STATUS Approved and NEXT Host. Source-backed findings with precise paths/lines and falsifiers; no self-review substitution.

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (claude-reviewer)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->

### Round 1 · Reviewer · Claude

Verdict: Changes requested

Reviewer: Claude Opus 5.5 (claude-opus-5-5), read-only review of `git diff 1236155ed HEAD` (HEAD 570b7ab06). No tests, validate.sh or git writes run. One blocking finding; everything else checked holds.

**F1 (blocking): the direct-path final re-read now runs AFTER a GitHub write, so a refusal leaves stacked dependents retargeted.**
- Observed: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3061` calls `_protect_stacked_dependents(...)`, which runs `gh pr edit <dep> --base <integration>` for every open stacked dependent (`merge_cleanup.py:765`). The final closure check comes after it, at `merge_cleanup.py:3062-3068`. In base 1236155ed the merge-strategy closer refusal sat BEFORE the GH-1656 conflict block and `_protect_stacked_dependents` (`git show 1236155ed:…/merge_cleanup.py`, lines 2992-2996 vs 3005-3006). So the old rule "a final-eligibility refusal leaves GitHub untouched" is weakened for merge, and squash/rebase get the new check in the same post-write spot.
- Failure scenario: PR #A is stacked under #B. The operator previews and confirms `--closes 12`. Before `--execute`, someone edits #A's body (head unchanged, which the plan says is the point of the fresh read), so the links become 12 and 1340. Execute retargets #B to `development`, then refuses #A with "closure confirmation required". #A stays open, and #B now targets `development` with #A's commits in its diff. #B's body closing keywords also become live, because #B now targets the default branch.
- Why it happened: the test `test_squash_and_rebase_confirm_body_links_and_final_body_edits` (test/gh534_phase_b_tests.py, ~line 540) uses `_protect_stacked_dependents` as its body-edit hook. That needs the check placed after it. Nothing in the plan requires that placement. The plan's "re-read directly before gh merge" is still met if the check runs first, because the retarget call does not change #A's links.
- Fix (small, stays in scope): move the `closing_keyword_refusal(...)` block at 3062-3068 above line 3061, after the CONFLICTING/strategy refusal (or keep base's slot before the GH-1656 block). Re-point the test's edit hook to a call that still runs after the initial guard and before the check, e.g. `mock.patch.object(merge_cleanup, "_final_eligibility_veto", side_effect=lambda live: (edit(), None)[1])`. Add one assertion that no `["pr","edit"]` call was recorded on the refusal path, so the ordering is pinned.
- Falsifier: show that `_protect_stacked_dependents` cannot issue `gh pr edit` when it runs before a refusal in the execute loop. Alternatively, show that the operator contract accepts retarget-then-refuse. Neither is in the plan or SKILL.md.

**Checked and holding (no change requested):**
- Display and identity: `closure_confirmation_refusal` (`merge_cleanup.py:1523-1538`) logs `Landing will close:` with the sorted, canonical, unfiltered set before comparing. Bare numbers become `<slug>#N`. The comparison is exact set equality, so missing, extra or different identities all refuse. `none,12`, the empty string and malformed items are refused by the regex.
- Fail closed: `pr_closing_refs` (`merge_cleanup.py:1457-1490`) refuses on GraphQL `errors`, a slug that changes between pages, `hasNextPage` without `endCursor`, a non-int or non-positive number, and a final `pending` page. The function now returns unfiltered links. Its only two callers, `closing_keyword_refusal:1567` and `run_check_closers:1620`, each filter to the same repository before commit authorization. The old "foreign same-number cannot authorize" behavior holds, and `test_a_same_number_issue_in_another_repo_cannot_authorize` is retained.
- Strategy split: `scan_commits=strategy == "merge"` at `merge_cleanup.py:2724` and `3065`. Confirmation runs for every strategy, and the commit scan stays merge-only. When a commit closer is not authorized, its message still wins over the confirmation message (`merge_cleanup.py:1578-1583`), so confirmation cannot authorize a forbidden commit.
- Boundaries: preview and initial execute (`2720`), final direct check (`3062`; see F1 for placement), local rung after the `checkout -B` and immediately before `_net_git push` (`1412`; this moved later than base, which is an improvement), group decision with the member union (`3575-3577`), and final `--check-closers` (`1622`, `1638-1640`). Each one re-reads through `pr_closing_refs`, and nothing is cached by head SHA.
- Tests drive real entry points: `run_main` → `main()` for preview, execute, group and `--check-closers`, and a direct `land_via_local_merge` call with `_net_git` asserted not called. Old rejection assertions are kept; success fixtures only gained `closes=`.
- Red proof is real: `TESTS-RESULTS/2026-12-05+GH-1858/base-red.txt:113-119` FAIL is an `AssertionError: 'closure confirmation required' not found` on the first subcase (`confirmed=None`, no flag, so no argparse error). verification.md correctly excludes the 5 argparse ERRORs.
- #1809 smokes: smoke-refusal.txt prints `hiqs-labs/xyz-forge#12,hiqs-labs/xyz-forge#1340` with the confirmation diagnostic and exit 2 while the commit scan is `none`. smoke-confirmed.txt exits 0 with the same set.
- SKILL.md (all 3 hunks reviewed, independently attested here): the wording matches the CLI. It says consent comes from the operator, not from GitHub output. It names every re-read point, says a body edit can change the set without changing the head, says group callers run the final check immediately before publication, and discloses the non-atomic window. The `--check-closers` example carries `--closes`, and the exit-2 row names the new refusal. One accuracy note: once F1 is fixed, "immediately before direct … publication" will also be literally true with respect to the dependent retarget. No other SKILL.md change is needed.
- Scope: no new suite, file, registry, schema or Markdown parser. The change extends `merge_cleanup.py` and the existing gh534 file only.

**Whole-issue coverage (#1858):** Graded against the plan's acceptance (`PROJECT/2-WORKING/GH-1858-CONFIRM-CLOSERS.md:51-63`), which restates the issue. Once F1 is fixed, this PR covers the WHOLE of #1858 as scoped there, and a `Closes #1858` closer would be warranted under Step 9. I could not re-read the live issue body: `gh issue view 1858` failed with `tls: failed to verify certificate: x509: OSStatus -26276` (sandbox), so the issue text itself is [Unverified — needs live read]. The Producer should confirm the issue body adds no requirement beyond the plan before Step 9.

**Not executed (by design):** ci-local.sh --fast, the push hook and the focused suite rerun after the F1 fix all belong in the disposable clone. Approval in a later round needs the gh534 file re-run green at the fixed revision.

## Host round 1 disposition and round 2 request

F1 accepted and fixed in fbb07cc30: confirmation block precedes _protect_stacked_dependents again. Test edits body at _final_eligibility_veto; refusal asserts retarget not called and no pr edit. Full gh534 file green: 72 tests, 574.407s (focused-final-pass.txt). New assertion on old-order guard fails twice at retarget.assert_not_called (order-red.txt). Byte copy restored; identity stable. Reviewer's TLS failure handled through REST: full issue body and sweep additions retained in live-requirements.md; no additional requirement beyond plan.

Re-review F1 disposition, directly induced regressions, and complete issue coverage; preserve original findings. All SKILL.md edits remain in scope for attested independent approval. If satisfied, explicitly state whole #1858 is delivered and Verdict Approved, STATUS Approved / NEXT Host. Exact-revision ci-local fast and installed push-hook gate follow your approval. Append ONLY at physical EOF BELOW automation marker and all existing text; do not move it. Handback target codex-host.

### Round 2 · Reviewer · Claude

Verdict: Approved

Reviewer: Claude Opus 5.5 (claude-opus-5-5). Read-only review of `git diff 570b7ab06 HEAD` (HEAD 2b028dd7f) plus the new receipts. I ran no tests, no validate.sh and no git writes. Round 1 findings are preserved above.

**F1 disposition: fixed.**
- Source: at `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3061-3068` the `closing_keyword_refusal(...)` block now runs before `_protect_stacked_dependents(...)` at `:3068`. It still runs after the head-pin, OPEN/base and GH-1656 CONFLICTING refusals (`:3037-3058`). This restores base 1236155ed's rule that a final-eligibility refusal leaves GitHub untouched, and squash/rebase share the same pre-write slot. The commit is a pure 1-line move (`git show fbb07cc30`: +1/-1 in merge_cleanup.py).
- Test: `test/gh534_phase_b_tests.py:530-545` now injects the body edit inside `_final_eligibility_veto` (called at `merge_cleanup.py:3022`). That runs after the initial guard and before the final re-read, so the final check sees `12,1340`. The live dict fetched before the edit still says `Closes #12`, which proves the check re-reads rather than trusting cached state. `retarget.assert_not_called()` pins the ordering. `run_main` (`:299-319`) builds a fresh stderr buffer per call, so the `closure confirmation required` assertion belongs to the refusal run, not the earlier preview. The later `pr edit` calls-log assertion is redundant while retarget is mocked, but harmless.
- Red proof is specific: `order-red.txt` shows both subcases failing at `retarget.assert_not_called` with "Called 1 times" under the 570b7ab06 guard. They fail at that assertion, not on the rc==2 check, so the old order really did refuse after the write. Green: `focused-final-pass.txt` ends `Ran 72 tests in 574.407s OK`. Provenance binds it to `input_commit: fbb07cc30`, and `git diff fbb07cc30 HEAD -- skills/ test/` is empty, so the green run covers HEAD's code.

**Directly induced regressions: none found.** Only the order of the direct path changed. The local rung (`land_via_local_merge`, which re-checks immediately before `_net_git push`), the group decision and the final `--check-closers` paths are untouched since round 1. Every successful landing still retargets dependents, exactly as before.

**SKILL.md (independently attested):** unchanged since round 1 (`git diff --stat 570b7ab06 HEAD` lists only merge_cleanup.py and the test file). My round 1 attestation of all 3 hunks stands. With F1 fixed, "re-read immediately before direct publication" is now literally true relative to the dependent retarget write as well.

**Whole-issue coverage (#1858):** `TESTS-RESULTS/2026-12-05+GH-1858/live-requirements.md` holds the issue body (fetched over REST) and the Codex Sol sweep's added criteria. I checked each against the code:
- Display the full will-close set in preview and `--execute`, and refuse until `--closes` matches: `closure_confirmation_refusal` `:1523-1538`, preview/execute `:2720`, direct final check `:3061`.
- Regression test in the existing gh534 file using the #1809 body shape: `:498` onward.
- Canonical repository-qualified identities, body/manual links surfaced even when the commit scan is empty, fail closed on lookup failure: round 1 items, unchanged.
- Every publication boundary (preview, execute, local rung, group final check): round 1 items, now with correct direct-path ordering.
- Re-read before publication, catching body-only edits that leave the head unchanged: the test above plus the group body-edit test at `:548`.

Nothing in the issue goes beyond the plan. **If merged, this PR delivers the WHOLE of issue #1858**, and a `Closes #1858` closer is warranted under Step 9. Caveat: I read the issue text from the committed REST capture; my own live `gh` read still fails on sandbox TLS.

**Not executed here (by design):** `ci-local.sh --fast` and the installed full push hook on the exact approved revision. They belong in the disposable push clone after this approval. This approval does not assume they have passed. Publication must stop if either goes red.

STATUS: Approved · NEXT: Host

### Attestation · relay-drive — 2026-12-06T07:23:39Z
task: RELAY-gh1858-final-qa-r2
reviewer: claude-reviewer
status: Approved
reviewed-head: 2b028dd7fd4679507be747962a2a1e3ec46cde39
added-range: 11338+4128
added-sha256: 6bc0ca5156850dfb979557ed5a6e45b3b3faafc540b79fe9a5c6d2dc24a2c2ac
gate-run: undeclared
