---
Goal: GH-1858 plan QA authorized retry
Date: 2026-12-05
NEXT: Host
STATUS: Approved
---

# Independent plan review, fresh authorized retry

Review PROJECT/2-WORKING/GH-1858-CONFIRM-CLOSERS.md, plan only first. Append What this proposes and How the existing system works per this document (2–5 sentences each), and What it is not, before source-backed assessment. Do not reuse earlier review approval. Then read skills/2-daily/merge-cleanup/scripts/merge_cleanup.py, test/gh534_phase_b_tests.py and skills/2-daily/merge-cleanup/SKILL.md.
Operational envelope: local landing CLI, explicit confirmation, no Markdown parsing, no new suite. Verify full #1858 scope, canonical identities, batch union, empty commits, fail-closed lookups, every boundary, fresh body reads immediately before publication, preserving existing commit restrictions. Does each acceptance detect unchanged base? Is this the smallest adequate extension? Grade actual requirements, not speculative machinery. No tests in reviewer worktree. Only this relay file may change.

CRITICAL PLACEMENT: append your ENTIRE review at the physical END OF FILE, AFTER the complete automation marker block below, including its closing triangle comment. Do NOT insert before the marker or between marker lines. Preserve every byte of the existing body and marker. Only header STATUS/NEXT may change. Do not move the marker to the bottom after appending. Use heading ### Round 1 · Reviewer · Claude followed by substantive review. Verdict: Approved or Changes requested. Approved sets STATUS: Approved; NEXT: Host. A prior review inserted before the marker and was correctly refused; do not repeat it.

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (claude-reviewer)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->

### Round 1 · Reviewer · Claude

Verdict: Changes requested.

#### What this proposes (plan only, before source)

The plan adds a new required flag, `--closes N,M|none` (it also accepts `owner/repo#N`), to the merge-cleanup landing CLI. The tool would refuse to land unless the confirmed set exactly matches the issues GitHub links the PR(s) for closure. Before refusing or passing, it prints the full canonical linked set, including foreign, manual and body links. For a multi-PR invocation the confirmation is the union of the members' links. Links are re-read at every boundary (preview, execute direct/B1, local rung, group decision, final `--check-closers`), never cached by head SHA, and any failed lookup or malformed input fails closed. The existing refusal of commit-message closers that the PR does not link stays as it is. Coverage goes into the existing gh534 suite and the SKILL.md wording is updated.

#### How the existing system works, per this document

`pr_closing_refs` reads GitHub's paginated closingIssuesReferences, lowercases repository names and drops foreign links. `commit_message_closers` scans raw `base..head` commit text, and `closing_keyword_refusal` refuses only commit closers the PR does not link. So an empty commit scan passes silently even when the PR body links issues the operator never meant to close (the #1809 failure). Five boundary consumers call this guard. Direct publication runs `gh pr merge`, the local rung runs `git push`, and group publication belongs to the caller, gated by a read-only `--check-closers` run.

#### What it is not

It does not parse Markdown or classify intent, it adds no new suite, runner or schema, and it does not try to make GitHub reads and publication atomic. Confirmation does not authorize a commit closer the guard would otherwise forbid.

#### Source-backed assessment

The recon matches source: `pr_closing_refs` at `merge_cleanup.py:1457-1477` filters to `slug + "#"` (line 1477); the guard is at 1510-1529, and `run_check_closers` is at 1532 with a fresh `refresh_pr` and `pr_closing_refs` read per pin (1553-1566). Every boundary re-reads with no cache today: 1404 (local rung, before the push at 1415), 2662 (preview/execute), 2993 (final eligibility, using `live`) and 3509 (group decision, after a fresh fetch at 3506). `--closes` is not in the `--check-closers` exclusion list at 3318-3321, so it can be threaded through. The union semantics, the same-repository commit authorization and the fail-closed design all fit the existing structure, and the extension is small. Two issues block approval.

**F1 — Blocking (scope gap: squash and rebase landings bypass the confirmation).** Every landing-path call to the guard sits inside `if strategy == "merge":`, at `merge_cleanup.py:2660` (preview/execute) and `:2992` (final eligibility). The local rung (1404) is reached only for merge (`:3000` refuses conflicting non-merge). `--strategy` accepts `squash|rebase` (`:3282`), and SKILL.md:78/85 keeps explicit squash/rebase as a supported operator choice. On `gh pr merge --squash`, GitHub still closes every body/manual-linked issue, which is exactly the #1858/#1809 failure class. If the plan threads `--closes` only through `closing_keyword_refusal`, a squash landing of a #1809-shaped PR publishes with no confirmation. The goal line says "Refuse landing until the operator confirms GitHub-linked closures", and the plan never addresses the strategy gate.
Observed input: `--strategy squash --closes none` on a PR whose body links #12 → the 2662/2993 guards never run → `gh pr merge` closes #12.
Fix: say that the linked-set confirmation (read, print, exact compare) runs for every strategy at preview/execute and at final eligibility immediately before `gh pr merge`. The commit-closer scan can stay merge-only, as it is today. Add one gh534 acceptance: a squash landing with a body link refuses for `none` or missing confirmation and passes for the exact set.
Falsifier: show a non-merge landing path that already calls the guard or `pr_closing_refs` before `gh pr merge`. I found none in the call-site sweep (`rg -n "closing_keyword_refusal\(|pr_closing_refs\(" merge_cleanup.py` → only 1404, 1513, 1561, 2662, 2993, 3509).

**F2 — Blocking (some acceptances do not detect the unchanged base).** At the base revision, `--closes` is an unknown argument, so argparse exits 2. SKILL.md:585 documents exit 2 as "stopped (includes a closing-keyword refusal)". Step 3's "refuse for none" and Step 4's smoke "`--check-closers` … none refuses" would therefore show as refusals on the unchanged base, which proves nothing. The "missing confirmation refuses" case is fine: base passes it, so it goes red. The plan's "replay against base → expect red" covers only the new regression in aggregate.
Fix: require each refusal acceptance and the #1809 smoke to assert the guard's specific refusal text and the printed canonical linked set (e.g. `hiqs-labs/xyz-forge#12`), not just exit status. The existing tests already assert stderr text (`test/gh534_phase_b_tests.py:660`). Record in the base-replay receipt that the refusal cases fail on the missing guard text, not only on an argparse error.

**Optional (not blocking).** O1: say explicitly that `pr_closing_refs` (1477) must return the unfiltered set for confirmation and printing, while commit authorization uses its same-repository subset. Step 3's "foreign same-number" case implies this, but Step 2 does not state it. O2: the printed group next-step command (`:3532`) and SKILL.md:411 must carry `--closes`, or operators will copy a command that now always fails.

Not graded as defects: the TOCTOU window after the last read (the plan already declares it) and the review-budget and closeout ceremony.

Required for re-review: amend the plan for F1 and F2 (and preferably O1 and O2), then re-run independent plan QA.

## Host round 1 dispositions / round 2 request

F1, F2, O1 and O2 accepted and incorporated in plan. Re-read plan and validate these changes against source. Preserve your original findings and paraphrase. Append round 2 ONLY at physical EOF, below the automation block and this host section. Do not move or insert above the marker. Review commensurate scope, then Verdict: Approved if no remaining required changes; set STATUS Approved / NEXT Host. Handback target codex-host; no need to mutate tick manually.

### Round 2 · Reviewer · Claude

Verdict: Approved.

#### What changed, per the amended plan (paraphrase)

The plan now runs the linked-set confirmation (read, print the canonical set, compare exactly) for every strategy, squash and rebase included, outside the merge-only commit-scan gates. The commit scan itself stays merge-only. `pr_closing_refs` returns the unfiltered set for printing and confirmation, and commit authorization is restricted separately to same-repository links. Every refusal acceptance and the #1809 smoke must assert the guard's specific diagnostic and the printed canonical set, and the base replay must fail on those assertions, not on an argparse exit 2. Printed group next-step commands and SKILL.md examples carry `--closes`. My round 1 findings (F1, F2, O1, O2) are preserved above, unchanged.

#### Validation against source

- F1 resolved. The only guard calls on the landing path are still `merge_cleanup.py:2662` and `:2993`, both inside `if strategy == "merge":` (`:2660`, `:2992`). Final eligibility at `:2988-2995` runs immediately before the non-merge `gh pr merge` branch (`:2997` onward), so it is the right place for the strategy-independent confirmation. Smooth-path note, not a defect: the confirmation has to be lifted out of `closing_keyword_refusal` (or called beside it), because that helper is what the merge gate wraps. Plan line 54 says exactly "outside the existing merge-only commit scan gates", and Step 3 adds the squash/rebase acceptance. Probe: `rg -n 'closing_keyword_refusal\(|pr_closing_refs\(|if strategy == "merge"' merge_cleanup.py` → rc 0, call sites 1404, 1513, 1561, 2662, 2993, 3509; merge gates 2660, 2938, 2992.
- F2 resolved. Step 2 requires a "specific confirmation diagnostic and printed canonical set (not just exit code)". Step 3 requires every refusal acceptance and smoke to assert both, and says base replay "must fail these assertions, never merely count argparse exit 2". That makes each refusal case go red against the unchanged base.
- O1 resolved, and it matters at two sites. Today `pr_closing_refs` filters to `slug + "#"` at `:1477`. Both `closing_keyword_refusal` (`:1513`, `allowed`) and `run_check_closers` (`:1561-1566`, `allowed |= linked`) consume that return as the commit-authorization set. Unfiltering without the separate same-repository restriction would let a foreign link authorize a foreign-qualified commit closer. Plan line 54 requires that restriction, so the change is safe as long as both consumers apply it. The implementer should cover `run_check_closers` as well as `closing_keyword_refusal`.
- O2 resolved. The group next-step text at `:3532` and SKILL.md:411 are the two copyable `--check-closers` commands. Plan line 54 says both carry `--closes`.

#### Remaining scope check

The extension stays one flag on the existing guard, adds no Markdown parsing, suite, schema or runner, and keeps the declared post-read TOCTOU window as an explicit non-goal. Batch union, canonical identities, fail-closed lookups, re-reading at every boundary (preview, execute direct/B1, local rung `:1404`, group decision `:3509`, final `--check-closers`) and preservation of the commit-closer refusal are each stated with an acceptance. That is the smallest adequate extension for #1858.

Optional (not blocking): for multi-PR runs, the exact comparison should be against the union of all selected PRs, re-read at each boundary, and not a per-member subset test. Otherwise over-confirmation such as `--closes 12,99`, where nothing links #99, would pass silently. Plan line 54 ("confirmation is the union … re-read selected PR links at each boundary") already reads this way; one acceptance asserting that an extra confirmed issue refuses would pin it down.

No required changes remain. Approved for production edits under Step 2.

### Attestation · relay-drive — 2026-12-06T06:42:23Z
task: RELAY-gh1858-plan-retry-r2
reviewer: claude-reviewer
status: Approved
reviewed-head: 5f9bb6e37911643dc84f2cf4d7fb3084b28bd766
added-range: 8190+3827
added-sha256: 4d3d9bec98f68cf459c1bcd2587e587a708b161c46639ac818543079d1d06c06
gate-run: undeclared
