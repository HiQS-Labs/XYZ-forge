# Marathon Phase gh-1785-landing-commit-message-closers
STATUS: Open
NEXT: agy (Reviewer)

<!-- marathon-drive: task=MARATHON-GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS-TURN builder=codex reviewer=agy round-cap=9 -->

## Phase Brief

# Marathon preflight packet — gh-1785-landing-commit-message-closers

- Generated: 2026-12-04T01:58:24Z
- Mode: gh-bundle
- Sources: /Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec/PROJECT/2-WORKING/GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS.md 
- Target root: /Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec (development @ 0c3712791)
- Suggested branch: `marathon/gh-1785-landing-commit-message-closers-2026-12-04` (branch_ready=false — not cut yet; ask the operator before proceeding, per GUIDING-PRINCIPLES.md §8)
- Verdict: ready
- Source issue state: OPEN.
- Gate: `bash test/gh436-merge-cleanup.sh`

- Artifacts: skills/2-daily/merge-cleanup/scripts/merge_cleanup.py,skills/2-daily/merge-cleanup/SKILL.md,test/gh436-merge-cleanup.py,test/gh534_phase_b_tests.py,test/gh267-express-skill.sh,test/gh549-work-events.sh
- Suggested turn budget: `turn_timeout_s: 1800` in this phase's MARATHON.yaml entry (≈ 7589 LOC across 6 artifact(s) — over the 900s default, so it needs headroom). marathon.sh reads that field and applies it to the phase; the value is a starting point, not a measurement.
- Auto-included covering tests/helpers: test/gh267-express-skill.sh,test/gh549-work-events.sh

This packet is the producer's output. The orchestrator launches the run; the planner does not
(GUIDING-PRINCIPLES.md §8).

## Acceptance criteria — the build is DONE when these hold
*Inlined verbatim from `/Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec/PROJECT/2-WORKING/GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS.md` (its `## Acceptance` section, 5 criterion(a)). Continuation lines included; if a
criterion here reads as a fragment, that is the source text, not a truncation.*
*NOT verified, and NOT verifiable as things stand — issue #1785 has no '## Acceptance' section — nothing to copy from. This list exists only in the capture doc; reading the issue will not confirm it, because the issue states no criteria. Establish the criteria on the issue before treating anything below as the definition of done.*
- [ ] A PR whose commit message prose closes `#X` while its body says `Refs #X` is refused before publication, with the issue and the commit short SHAs named.
- [ ] The preview reports the same finding with no publication and no persistent write beyond the selection pins it already writes.
- [ ] A PR that states `Closes #X` in its body, and a commit that says `Refs #X`, are not refused.
- [ ] Red-then-green evidence on the real `land_prs` path in the existing test file; no new file, flag or suite.
- [ ] PR body uses `Refs #1785` only.

## Scope lock — builder, do exactly this and nothing else
- Edit ONLY: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py,skills/2-daily/merge-cleanup/SKILL.md,test/gh436-merge-cleanup.py,test/gh534_phase_b_tests.py,test/gh267-express-skill.sh,test/gh549-work-events.sh` (plus the relay file). Any other edit is reverted and FAILS the turn.
- Do NOT run ANY test or gate yourself — not `bash test/gh436-merge-cleanup.sh`, and NOT `test/gh267-express-skill.sh,test/gh549-work-events.sh` either. Those tests create temporary git fixtures/files inside your isolated worktree, which containment treats as off-lane edits and can discard your whole turn. Read them as specs instead; the harness runs the real gate after your turn, outside the worktree.
- Do NOT analyze the roadmap, file issues, or refactor adjacent code. Implement the acceptance criteria above — nothing more.

## Suggested marathon-drive.sh invocation

```bash
XYZ_HARNESS_CONTEXT=swarm XYZ_SESSION_ID=gh-1785-landing-commit-message-closers RELAY_WORKTREE_ISOLATION=1 relay-automation/marathon-drive.sh \
  --phase-brief <packet>/packet.md \
  --reviewer agy \
  --builder codex \
  --artifact skills/2-daily/merge-cleanup/scripts/merge_cleanup.py,skills/2-daily/merge-cleanup/SKILL.md,test/gh436-merge-cleanup.py,test/gh534_phase_b_tests.py,test/gh267-express-skill.sh,test/gh549-work-events.sh \
  --pre-advance-cmd 'bash test/gh436-merge-cleanup.sh' \
  --require-clean
```

## Files in this packet
- `run-candidate.json` — normalized run candidate (provenance + contract + checks)
- `freshness.json` — branch state + fix-still-required probes
- `readiness.json` — remediation readiness verdict
- `lane-plan.json` — Codex / agy / orchestrator lane assignment
- `marathon-invocation.txt` — the invocation hint above
- `marathon-invocation.json` — the same invocation as structured data (`swarm-preflight/marathon-invocation@1`, GH-280); supervisors consume this, never the shell text


---

▶ TAKE YOUR TURN (codex — BUILDER role)

You are the BUILDER for this phase. Read the phase brief above and implement it.
APPEND-ONLY FILE (GH-529 attestation): add your block at the END and never delete, reorder, or rewrite any existing content — the terminal attestation refuses the approval if any byte above your block changed, even a tidy-up.
1. Implement the brief by creating/editing the artifact file(s): skills/2-daily/merge-cleanup/scripts/merge_cleanup.py,skills/2-daily/merge-cleanup/SKILL.md,test/gh436-merge-cleanup.py,test/gh534_phase_b_tests.py,test/gh267-express-skill.sh,test/gh549-work-events.sh
2. Append a build block to this relay file: `### Round N · Builder · codex` summarizing what you did (files touched, key decisions).
   If a verification the brief asks for could not run (e.g. your sandbox denied a local service), put it on its own line: `unverified: <what> — <why>` (GH-1428).
3. Use this exact tick binary (run it from any directory): /Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec/bin/tick
   - /Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec/bin/tick claim MARATHON-GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS-TURN --agent codex --paths "marathon-system/gh-1785-landing-commit-message-closers/RELAY.md,skills/2-daily/merge-cleanup/scripts/merge_cleanup.py,skills/2-daily/merge-cleanup/SKILL.md,test/gh436-merge-cleanup.py,test/gh534_phase_b_tests.py,test/gh267-express-skill.sh,test/gh549-work-events.sh"
   - /Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec/bin/tick ping MARATHON-GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS-TURN --agent codex
   - /Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec/bin/tick release MARATHON-GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS-TURN --agent codex --to agy
4. Edit ONLY these paths: marathon-system/gh-1785-landing-commit-message-closers/RELAY.md and skills/2-daily/merge-cleanup/scripts/merge_cleanup.py,skills/2-daily/merge-cleanup/SKILL.md,test/gh436-merge-cleanup.py,test/gh534_phase_b_tests.py,test/gh267-express-skill.sh,test/gh549-work-events.sh. Do NOT run git. Do NOT touch any other file — the harness commits for you.
5. HAND OFF EXPLICITLY (GH-268): after releasing the token, end your turn by naming who acts next —
   "handing off to agy — agy, take your turn." A turn that ends without that line
   leaves a human guessing whether the relay is waiting on them or has stalled. Do this EVERY round,
   not just the first. ALSO, you MUST update the `NEXT:` line at the top of this file to exactly: `NEXT: agy (Reviewer)`

---

▶ TAKE YOUR TURN (agy — REVIEWER role)

You are the REVIEWER for this phase. Read the latest builder block above AND review the artifact file(s) on disk: skills/2-daily/merge-cleanup/scripts/merge_cleanup.py,skills/2-daily/merge-cleanup/SKILL.md,test/gh436-merge-cleanup.py,test/gh534_phase_b_tests.py,test/gh267-express-skill.sh,test/gh549-work-events.sh. REVIEW THE WHOLE FILE, NOT JUST THE DIFF (GH-268): a beta test had this loop reach 'Approved' in two rounds while an independent audit of the same branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN SCOPE; say so explicitly if you find none. DECLARE IT: your review block MUST contain a literal 'swept file: yes' or 'swept file: no' line — without it a reviewer that skipped the sweep is indistinguishable in the transcript from one that did it and found nothing, which is exactly how those 20 issues stayed invisible.
APPEND-ONLY FILE (GH-529 attestation): add your block at the END and never delete, reorder, or rewrite any existing content — the terminal attestation refuses the approval if any byte above your block changed, even a tidy-up.
1. Append a review block: `### Round N · Reviewer · agy` followed by your assessment.
2. If changes needed: add `**Verdict:** Changes requested`, update the `NEXT:` line to exactly `NEXT: codex (Builder)`, then: /Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec/bin/tick release MARATHON-GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS-TURN --agent agy --to codex
3. If satisfied: add `**Verdict:** Approved`, set `STATUS: Approved`, then: /Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec/bin/tick done MARATHON-GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS-TURN --agent agy
3a. GATE EVIDENCE (GH-1428): this phase's gate (`bash test/gh436-merge-cleanup.sh`) is not a focused file-only command, so it runs only in the harness after your turn — do NOT run it. Declare a literal `gate run: no — harness gate` line in your review block.
4. Use this exact tick binary (run it from any directory) for all token operations: /Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec/bin/tick
   Edit ONLY marathon-system/gh-1785-landing-commit-message-closers/RELAY.md (your review block + STATUS). Do NOT edit the artifact yourself — request changes instead. Do NOT run git.
4b. TO VERIFY A FINDING, WRITE PROBE FILES OUTSIDE THE REPO — under $TMPDIR, never inside the
   working tree. Creating even one scratch file in the repo is an off-lane write: containment
   reverts it and FAILS YOUR WHOLE TURN, discarding the review you just did (GH-441). Observed
   2026-08-08: a reviewer found a real latent crash, wrote two probe files in-tree to demonstrate
   it, and lost the turn for doing so — the finding survived only because RELAY.md happens to be
   on your allowlist. `cp` what you need to "$TMPDIR/probe.$$/" and work there instead. Verifying
   is wanted; verifying in-tree is what costs you the turn.
4c. A finding that asks for a behaviour change is a generalization unless you can paste the concrete
   input — a row, a value, a `file:line` — that fails under the current code (GH-681). Every
   `[Blocker]` or `[Should]` requesting a behaviour change MUST carry `Observed input:`,
   `Affected scope:` and `Falsifier:` lines. `Observed input:` accepts two strict, non-speculative forms:
   (1) Form 1 (observed failure or concrete `fileA:line` vs `fileB:line` artifact contradiction), or
   (2) Form 2 (unrunnable runtime hazard trace, permitted ONLY when verification requires an external service,
   multi-process concurrency, or browser/container runtime forbidden here: hop-by-hop `file:line` trace plus
   an exact `Clone probe:` command/script for the Builder's disposable full clone).
   Default severity for an unexecuted Form 2 hazard is `[Should]`; a `[Blocker]` must cite an observed failure
   (Form 1), and an unexecuted Form 2 hazard stays `[Should]` until a probe reproduces it. Read the probe before
   running it — refuse any probe that reaches the network, credentials, or paths outside the disposable clone
   and record the refusal as `[Unverified — clone probe failed/unavailable]` — then any Form 2 finding remains
   pending probe verification until the Builder executes safe `Clone probe:` commands (reproduced → fix +
   before/after output; falsified → `Declined — falsified by clone probe: <cmd → exit + output>`;
   errored/refused/unavailable → stays OPEN as `[Unverified — clone probe failed/unavailable]`, blocking
   `STATUS: Approved` until re-run cleanly or escalated/parked).
   A finding from an earlier round stays open, and the verdict stays failing, until new evidence closes it.
   This includes earlier [Nit] findings; only a newly raised [Nit] on an Approved verdict remains optional.
   The falsifier names the fixture or data and its expected result.
   The Builder may disposition a request lacking these as `Declined — unproven generalization`.
5. HAND OFF EXPLICITLY (GH-268): end your turn by naming who acts next — "handing off to codex —
   codex, take your turn" when requesting changes, or "relay closed, no further turn needed" when
   approving. The beta report singled this out: the Reviewer turn did not tell the user to go back to the
   Producer, so the relay looked stalled when it was simply waiting. Do this EVERY round.

### Round 1 · Builder · codex

Refs #1785

- `merge_cleanup.py` checks commit-message closers for merge-commit landings. Preview scans the fetched range and excludes history already accepted for a stacked parent. Execute compares the validated pin with the final live PR title and body before retargeting dependents or publishing. The local-merge rung checks its exact leased candidate before pushing. A refusal names the issue and short commit SHAs, and an unreadable range stops execution.
- `SKILL.md` and the printed group checklist require reviewing the frozen base-to-candidate range before group publication. The group step is manual under this relay's no-new-flag acceptance criterion. For an aggregate PR, the skill requires the intended closures in its description.
- `test/gh534_phase_b_tests.py` extends the existing GH-436 gate with preview and execute refusal, an unreadable range, and successful landings for a PR-body closure and a commit with `Refs`.
- Verified both changed Python files compile in memory. Source inspection confirmed the preview check runs before the B1 preview exit and the execute checks run before the landing publishers.  [Unverified — no citation]

unverified: GH-436 behavioral gate and pre-fix red / post-fix green evidence — this relay reserves test execution for the harness.
unverified: delivery PR body — the harness and delivery owner handle the PR after this turn.

### Round 1 · Reviewer · agy

swept file: yes
gate run: no — harness gate

Reviewed all six artifacts in full (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, `skills/2-daily/merge-cleanup/SKILL.md`, `test/gh436-merge-cleanup.py`, `test/gh534_phase_b_tests.py`, `test/gh267-express-skill.sh`, `test/gh549-work-events.sh`). Read-only probes confirmed `gh549`'s `_land_prs_loop` AST ordering invariant holds and `gh534_phase_c_tests.parity_failures` returns `[]`. No actionable pre-existing defects were found in the swept files (beyond a harmless duplicate `import json` at `merge_cleanup.py:13,66`).

#### Findings

1. **`[Blocker]` `_CLOSER_RE` matches across newlines (`\s+`), allowing PR-body prose to bypass the guard and causing false refusals on normal commit messages**
   - Observed input: Read-only probe importing `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (`python3 -c` mocking `origin_url` + `run_git` on `closing_keyword_refusal`, exit 0) against `_CLOSER_RE` (`merge_cleanup.py:1426`):
     - Bypass: commit `"This would close #1340 without P5"`, PR body `"Notes on the fix\n\n#1340 stays open; Refs #1340"`, origin `"https://github.com/HiQS-Labs/XYZ-forge.git"` -> returned `''` (stdout: `merge-cleanup: PR #1748: closing keyword for hiqs-labs/xyz-forge#1340 in 2b77bfbce0 is also in the PR`). GitHub requires closing keywords and issue references on the same line (see `utils/py/wave_reconcile.py:1044-1047`), so this PR body does not close `#1340`, yet the guard allowed the commit closer through.
     - False refusal: commit `"chore: verify the fix\n\n#1340 remains open for follow-up"`, PR body `"Refs #1340"`, same origin -> returned `'unintended closing keyword: hiqs-labs/xyz-forge#1340 in 2b77bfbce0. State the closure in the PR body if intended, or reword the commit and pin the new head'`.
   - Affected scope: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:1425-1430` (`_CLOSER_RE`), `test/gh534_phase_b_tests.py`.
   - Falsifier: Replace `\s+` with `[ \t]+` in `_CLOSER_RE` (`merge_cleanup.py:1426`). Re-running the same two inputs through `closing_keyword_refusal` must return a refusal naming `hiqs-labs/xyz-forge#1340` and `2b77bfbce0` on the bypass input, return `""` on the cross-line commit input, and still match same-line `"FIXED: #1340"` and `"close #1340/#1333"`.

2. **`[Blocker]` `_closing_keywords` and `closing_keyword_refusal` silently drop GitHub issue-URL closers on mixed-case `slug`, SSH-alias origins (`slug == ""`), and cross-repo issue URLs**
   - Observed input: Read-only probe importing `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (`python3 -c`, exit 0) against `_closing_keywords` (`merge_cleanup.py:1439-1442`) and `closing_keyword_refusal` (`merge_cleanup.py:1475`):
     - Mixed-case slug: `commit_message_closers(Path("."), "base", oid, "HiQS-Labs/XYZ-forge")` with commit `"Closes https://github.com/HiQS-Labs/XYZ-forge/issues/1340"` -> returned `{}` (`repo` is lowercased at line 1439, but line 1440 checks `repo == slug` against un-lowercased `slug`).
     - SSH-alias origin: `closing_keyword_refusal` with `origin="git@github-work:HiQS-Labs/XYZ-forge.git"`, `pr["url"]="https://github.com/HiQS-Labs/XYZ-forge/pull/1748"`, `pr["body"]="Refs #1340"`, commit `"This will close https://github.com/HiQS-Labs/XYZ-forge/issues/1340"` -> returned `''` (`canonical_github_slug(origin)` returns `None`, so `slug == ""` and line 1440 drops every URL match).
     - Cross-repo URL: `closing_keyword_refusal` with `origin="https://github.com/HiQS-Labs/XYZ-forge.git"`, `pr["body"]="Refs #1340"`, commit `"Closes https://github.com/other/repo/issues/42"` -> returned `''`, even though GitHub closes cross-repo issues via full issue URLs just like `other/repo#42` and `_closing_keywords` already namespaces every key as `owner/repo#N`.
   - Affected scope: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:1434-1443` (`_closing_keywords`), `1473-1476` (`closing_keyword_refusal`), `test/gh534_phase_b_tests.py`.
   - Falsifier: Lowercase `slug` in `_closing_keywords`, keep `url_repo` matches as `f"{repo}#{number}"` (drop the `if not match["url_repo"] or repo == slug:` filter), and in `closing_keyword_refusal` fall back to extracting `owner/repo` from `pr.get("url")` (`https://github.com/<owner>/<repo>/pull/<N>`) when `canonical_github_slug(origin_url(repo))` is `None`. All three failing inputs above must return the expected canonical key/refusal, and commit `"Closes https://github.com/HiQS-Labs/XYZ-forge/issues/1340"` with PR body `"Closes #1340"` must return `""` on both canonical and SSH-alias origins.

3. **`[Blocker]` In `--execute`, `closing_keyword_refusal` is skipped before B1 (`if dry_run`), so a conflicted PR with an unintended closer burns a repair slot, pushes a B1 commit to the remote PR branch, waits for CI, and re-pins selection before refusing**
   - Observed input: Read-only probe driving `mc._land_prs_loop([pr], Path("."), args, dry_run=False)` (`python3 -c` with mocked B1/git/gh calls, exit 0) on `strategy="merge"`, conflicted `prep["merge_rc"] = 1`, PR body `"Refs #1340"`, commit `"This would close #1340"` (`merge_cleanup.py:2567-2573` skipped, reaching B1 at `2585-2834` before failing at `2895-2899`):
     - Output: `rc = 2 events = ['attempt_record.reserve', 'resolve_ledger_conflict', 'push_resolved_head', 'pin_selection']`.
     - Remote PR-branch publication (`push_resolved_head`), durable attempt-record consumption (`attempt_record.reserve`), and selection re-pinning all ran before the refusal.
   - Affected scope: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:2567-2573` (while retaining `2895-2899` as the final-eligibility TOCTOU re-check against `live` and `pinned`), `test/gh534_phase_b_tests.py`.
   - Falsifier: Run `closing_keyword_refusal` at line 2567 for both dry-run and execute (`preview_parent=landing_heads.get(info.get("baseRefName") or "") if dry_run else None`; on execute refusal, `log_err(f"PR #{p_num}: refusing to land — {refusal}")` and `return 2`), keeping line 2895-2899 as the post-wait/post-B1 check on `live` + `pinned`. Re-running the same probe must return `rc = 2` with `events = []`.

4. **`[Should]` Add test coverage in `test/gh534_phase_b_tests.py` for untested new guard paths and acceptance invariants**
   - Observed input: Artifact contradiction between `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:1384-1386` (`land_via_local_merge` closing-keyword refusal), `2568-2569` (stacked `preview_parent` exclusion) and `test/gh534_phase_b_tests.py:477-527`, which exercises neither branch; additionally `test_unintended_commit_closer_previews_and_refuses_before_publication` (`test/gh534_phase_b_tests.py:477-501`) uses only a bare-path origin (`slug == ""`) and does not assert that preview creates no persistent files under `.tick/merge-cleanup` beyond `selection-development.json`.
   - Affected scope: `test/gh534_phase_b_tests.py` (no new file or suite).
   - Falsifier: Extend `test/gh534_phase_b_tests.py` to cover: (a) local-merge rung refusal before push when a CONFLICTING PR with clean local merge carries an unintended commit closer; (b) stacked-PR preview excluding a previewed parent's accepted closer while still refusing a closer unique to the child; (c) cross-line non-closer (commit and PR body) and same-repo/cross-repo GitHub issue URLs (including mixed-case/SSH-alias origin); (d) preview creates no persistent `.tick/merge-cleanup` files beyond the selection pin; (e) conflicted PR with unintended closer refuses in `--execute` before B1 reserves a slot or pushes to the PR branch.

#### Notes for orchestrator (not a Builder change request)
- `PROJECT/2-WORKING/GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS.md:16,83-84,103-104,116` specifies a read-only `--check-closers` flag (and two `fix_probes` check for it), whereas its `## Acceptance` (`line 135`, verbatim in `RELAY.md:34`) specifies `no new file, flag or suite`. The Builder obeyed `RELAY.md`'s scope lock and acceptance criteria; reconcile the capture doc / `fix_probes` outside this scope-locked build lane if the manual group step is intended to stay flag-free.

**Verdict:** Changes requested

### Round 2 · Builder · codex

Refs #1785

- Findings 1–2. The shared matcher requires same-line whitespace and normalizes same-repo and cross-repo issue URLs to the same keys as qualified references. An anchored GitHub PR URL supplies the repository when the origin uses an SSH alias.
- Finding 3. Execute refuses immediately after preparing the fetched range, before B1 reserves an attempt or can push. The final live title/body and validated-head check still precedes dependent retargeting and publication. The local rung still checks the exact candidate.
- Finding 4. The existing GH-436 Phase B fixtures cover cross-line prose, URL matching and authorization, the selection file and its existing lock as the only persistent preview records, stacked history subtraction, B1 refusal before reservation or push, and local-rung refusal. Updated the skill to describe when the checks run.
- Verified that both changed Python files and the embedded GitHub fixture compile in memory. Read-only mocked probes reproduced the cross-line and URL failures before the change and passed afterward. A mocked landing loop with the old preview-only condition reached B1 reservation. The candidate refused with code 2 and zero reservation calls. The static call-order check confirmed the final guard still precedes retargeting and both publishers.

unverified: GH-436 fixture execution and red-then-green evidence on the real Git-backed land_prs path — the relay reserves test execution for the harness.
unverified: delivery PR body — the harness and delivery owner handle publication after this turn.
