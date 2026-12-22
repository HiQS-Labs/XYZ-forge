---
title: Script the development → main promotion and auto-record the deferred sweep verdict
status: Implemented; PR #1968 open (final QA Approved; two operator-authorized delta reviews for the CodeRabbit rounds)
created: 2026-12-19
updated: 2026-12-21
owner: Noel Saw
gh_issue: 1325
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1325
doc_type: feature
effort: 3
complexity: 4
risk: 3
phases: 8
branch: feat/XYZ-forge-gh1325-promotion-flow-2026-12-19
goal: Replace the hand-run promotion checks with one verified command that stops before the merge, and let merge-cleanup record the policy-driven deferred sweep verdict itself, without adding any per-merge hosted run.
related:
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1131
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1160
non_goals:
  - Any per-merge or per-batch hosted dispatch from merge-cleanup (decision #1131).
  - Edits to wave-reconcile.yml triggers, ci.yml or branch protection.
  - Merging the promotion PR (the command stops at "ready to merge").
  - New suites, test files, registry entries or assertions (AGENTS.md "No new tests", GH-831).
---

# GH-1325 — Promotion flow script and auto-recorded deferred verdict

## Status

| What was just completed | What's next |
|---|---|
| Plan QA Approved (round 2, `aae7f08ea`). Final QA Approved on the fourth restricted review (thread `relay-system/2026-12-19/gh1325-final-qa.md`, attestation `8abc34b75`, reviewed head `ce917a238`, candidate `267372be9`). Part A witnesses 43/43, Part B 18/18, deliberate breaks 6/6 (at the reviewed head). CodeRabbit round on PR #1968 (2026-12-19): 12 items triaged, witnesses re-run on the new code (Part A 60/60, Part B 21/21, breaks 22/22), see "CodeRabbit fix round" below. CodeRabbit round 2 (same day): its 3 new findings fixed (Part A 63/63, Part B 22/22, breaks 25/25), see "CodeRabbit fix round 2" below. | Delta review 2 Approved in round 1, then `ci-local.sh --fast`, one full `./validate.sh` on the final commit in a disposable clone, and a push to PR #1968. |

## Provenance: ported work, not a resume

An earlier clone, `XYZ-forge-gh1325-promotion-flow-2026-11-03`, built this on a base 4,882 commits behind today's. Its 27 commits exist on no remote. This task is a fresh clone cut from today's `origin/development`; the old clone was read, never changed. Its approvals (Codex plan QA round 2, final QA, amendment QA) were for that base and are **stale**; nothing here relies on them.

- **Source heads:** old branch tip `e0e97ab1ab55847996f84d8e082ca4ebd6b83039`; plan `6429f8a9e283`/`ea637709f716`; Part B code `ddf0e946709a`; script `73b3394728b5`; run-selection fix `e77b7b17e5e8`; fold into `wave_reconcile.py` `a58ee09cabbc` (GH-777 ratchet); amendment QA `8c190201a5e3`.
- **Verified backups (zips):** `_backups/XYZ-forge/2026-12-15_114958/zips/XYZ-forge-gh1325-promotion-flow-2026-11-03.zip` and `_backups/XYZ-forge/2026-11-30_091434/zips/XYZ-forge-gh1325-promotion-flow-2026-11-03.zip` (the `-gate` helper holds a subset).
- **What was taken:** the design, the check list and the witness fixtures, recomposed by hand. No cherry-pick, so every commit here is new. **Not replayed:** its `releases.db/sql` rows, ledger receipts, relay threads, `CHANGELOG` entry. These are regenerated through the current writers.

## Problem (observed)

- **A. Promotion is hand-run checking.** `AGENTS.md` "Promotion" (GH-1127) is five steps. Steps 2–4 are deterministic (dispatch, find the run id, pick the receipt whose `run_url` ends in it, gate/result/log/ancestry/bot-only checks, re-check against the PR head), and the mistake they guard against (qualifying `main` with the wrong run) moves `main`. The last two promotions (#1571, #1913) each re-did them by hand and pasted the evidence into the PR body.
- **B. Every promotion-policy batch ends in exit 4** until a `deferred` verdict is written by hand. 23 `merge-batch` issues were opened in the 28 days to 2026-12-18 against 15 in the 28 days before (`gh issue list --label merge-batch`; a count of batches, not of verdicts: the body text containing "deferred" is an upper bound). The policy reason, dispatch command, merged range, shared files and conflict sites are already in the batch record.
- Promotion cadence: five `development → main` PRs since 2026-10-12 (#1036, #1152, #1164, #1571, #1913), about one per three weeks lately. Trend: unknown beyond that.

## Recon (base `1927cb730`)

- **Receipts.** `wave_reconcile.py`: `QUALIFICATION_SCHEMA` `:514`, `QUALIFICATION_PATH`/`QUALIFICATION_GATE` `:515-516` (`validate.sh --parallel 4`), `run_url` set only under `GITHUB_ACTIONS` `:817`, `BOT_AUTHOR_EMAIL` `:1585`. The one committed-receipt reader is `committed_qualifications(repo_root)` `:655`, hard-wired to `HEAD`. Extend it with an optional `ref`; do not add a second reader.
- **Bot allowlist.** `hosted_lane_publish.declared_paths(paths)` (`:80`) raises `SystemExit` on any undeclared path.
- **Hosted run.** `.github/workflows/wave-reconcile.yml` is `workflow_dispatch`-only; the job checks out the branch name when it *starts* (`ref: development`), so a queued run can test a commit newer than the one dispatched. `gh run view <id> --json headSha` records the ref at dispatch.
- **Where the code lives.** The GH-777 inventory ratchet (`utils/pdda/check_inventory_ratchet.py`, baseline `utils/pdda/inventory_ratchet_baseline.json`) forbids a new script under `utils/`, so the promotion modes go in `wave_reconcile.py`, beside the receipt writer, reader and constants. The old clone learned this from a red full gate; it is known up front now.
- **Deferred log line.** The hosted run logs `wave-reconcile: deferred PR #N — no committed qualification receipt…` (`wave_reconcile.py` ~`:2912`); step 3 requires no such line.
- **B seam, moved since November.** `merge_cleanup.record_sweep(primary, integration, verdict_file, batch_id)` (`:5161`) now **requires `--batch ID`** and refuses a batch that is not QA pending (GH-1780); it ends in `batch_record.record_verdict(batch, text)`. `batch["sweep_inputs"]` (`finalize_sweep_inputs`, `batch_record.py:524`) holds `full_suite`, `deferred`, `command`, `range`, `shared_files`, `conflict_sites`, `gate`, `gate_reason`. `deferred` is true only when the policy is `promotion` and the classifier did not pick the Small gate.
- **Guards that name `--record-sweep`** (`merge_cleanup.py` `main`): `--propose-groups`, `--plan`, `--build`, `--check-closers`, the published-retirement refusal, `--batch`, the Jog-pin check. A modifier on `--record-sweep` inherits every one.
- **Parity guard.** `test/gh534_phase_c_tests.py::parity_failures`: options documented in `SKILL.md` must exist in argparse; its control mutates the text `` `--landing-reason`. ``, so the options line must keep ending with it.
- **Prior art checked** (`prior_art_recon.py`): #1792 (post-merge review) and #1674 (`--standalone`) were flagged; neither scripts promotion or composes a verdict. #1131/#1127 set the cadence; #1084/#1073 are batch-record bugs on neighbouring functions (not touched). #1160's stale `AGENTS.md` paragraph is a separate docs fix.
- **Real witness data.** Promotion #1913: run `49030559739`, receipt `TESTS-RESULTS/2026-12-12+GH-591/wave-a5371d7ffbb1755020bb390262d53c5fbb8ea60a/provenance.jsonl`, bot commit `cd6d0df3d` as PR head. Merged with a merge commit (`gh pr merge --merge`).
- **Untraced:** whether `gh workflow run` prints the run URL on every supported gh version (2.101.0's help says "will be returned if available"; no live dispatch was run, so the refusal path is the fallback); a live queued-run mismatch has never been observed.

## Triangulate card (Step 4)

```
SUBJECT: promotion verifier/dispatcher modes in wave_reconcile.py + --defer-to-promotion on --record-sweep
CELL:    reversible x crossing  ->  floor: recon-lite + falsify
GROUND:  recon above; shared reader has 4 callers (default-unchanged witness); utils/ is vendored wholesale
FALSIFY: belief "run.headSha == receipt tested_commit, so the dispatch boundary is checkable" — SURVIVED:
         6 of 6 successful workflow_dispatch runs (49030559739, 49019848654, 48643135462, 47010424600,
         46347349476, 46074422792) match their committed receipt's tested_commit (read 2026-12-19)
SMALLEST:one existing file extended, no new script, no new flag pair — skipped: a local dispatch record,
         an in-flight-batch check; add when a queued-run mismatch is observed live
UNKNOWNS:live queued-run mismatch never observed; live dispatch/PR creation not exercised (stated in the PR)
```

## Preflight bet check

- **Outcome sought:** the operator stops hand-running the promotion checks and stops hand-writing a boilerplate verdict per batch, without the repeated hosted run #1131 retired.
- **Smallest viable bet:** three modes of the existing receipt owner `wave_reconcile.py` (`--dispatch-promotion`, `--verify-promotion RUN_ID [--promotion-pr N]`, `--open-promotion-pr RUN_ID`); an optional `ref` on `committed_qualifications`; one modifier `--defer-to-promotion` on the existing `--record-sweep FILE --batch ID`, with a composer in `batch_record.py`; one pointer sentence plus one added check in `AGENTS.md`; `SKILL.md` updates. **Not built:** per-batch dispatch, a second receipt reader or writer, a scheduler, auto-merge, workflow edits, new tests.
- **Alternatives rejected:** (1) dispatch from merge-cleanup: reverses #1131 and blocks the next landing while the run is active (exit 8). (2) A new `promote.py`: the GH-777 ratchet refuses it, and baselining it waives the ratchet, an operator call. (3) A script under `skills/`: the ratchet does not scan there, which dodges the guard. (4) Two new merge-cleanup flags (the old `--defer-to-promotion --sweep-evidence`): a single modifier on `--record-sweep` reuses its `--batch` refusal and all eight guards that already name it. (5) Leave B by hand: the evidence line is the part worth a human, so only the boilerplate is automated.
- **Rollback / containment:** revert the PR. Nothing is scheduled or hooked; `--record-sweep FILE` and the five manual steps keep working unchanged. Authority class **Costly** until bounded: the command never merges and never pushes; it starts a hosted run or opens a PR only when invoked, and `--dry-run` prints the exact `gh` commands.

## Requirements → implementation (issue checklist map)

| Issue item | Disposition |
|---|---|
| A: one command for steps 2–3 | `--dispatch-promotion` (dispatch, run id, watch, verify) and `--verify-promotion N` (read-only verify). |
| A: receipt by run id, gate, result, no `deferred` line, ancestry, bot-only commits with declared paths | `promotion_verify`: receipt entries whose `run_url` ends `/<id>`; each `gate == QUALIFICATION_GATE`, `result == "pass"`, `rc == 0`, no `tier`; `tested_commit` an ancestor of the snapshot; every commit in `tested..snapshot` authored by `BOT_AUTHOR_EMAIL`; every touched path accepted by `declared_paths`; no deferred line in the run log. Also requires run `conclusion == success`. Each failure names its check, exit 1. |
| A: quiet window: record `origin/development` at dispatch, refuse if it moved | Two predicates cover both sides without a local record, because GitHub holds the dispatch SHA. Before the run: `tested_commit == run.headSha`. After the run: every later commit is bot-authored with declared paths, so any human merge refuses. **Deliberate substitution (QA r1):** the issue says "records `origin/development` at dispatch and refuses if it moved"; this is not implemented literally. GitHub already holds the dispatch SHA, and `tested_commit == run.headSha` plus bot-only-after is a stricter test than comparing two reads of the tip, so no local record is kept; the PR states this. **Readiness is point-in-time:** the final line names the verified SHA and says the quiet window is operator-held until the merge, since no command can freeze a remote PR. **Open question answered:** an in-flight merge-cleanup batch is not checked separately; an unmerged batch changes nothing, and a landed one is a human commit that fails the second predicate. |
| A: step 4, open PR, re-verify against the PR head, redispatch on change | `--open-promotion-pr N` verifies, opens `development → main` if none is open (body = the evidence format of #1913), then re-verifies with the snapshot set to the PR's live `headRefOid`. `--verify-promotion N --promotion-pr P` is the just-before-merge recheck. A failed check prints "redispatch". |
| A: stops at "ready to merge" | Prints `gh pr merge <n> --merge` as text; never runs it. A failed fetch or check never prints it. |
| A: `AGENTS.md` "Promotion" points at the command | One pointer sentence; the five steps stay as the written contract. Step 3 gains the dispatch-head requirement so the contract matches the check. |
| B: write `deferred` from policy + known facts; caller appends focused results | `merge_cleanup.py --record-sweep EVIDENCE --batch ID --defer-to-promotion`: `EVIDENCE` holds only the focused-check results. Composer `batch_record.deferred_verdict_text`. |
| B: exit-4 honesty; distinct status? | **Decision:** no new exit code. Refuses (exit 2, stores nothing) unless `sweep_inputs.full_suite == "promotion"` and `deferred` is true, **and** the evidence has non-whitespace content, **and** it does not itself start with `verdict:`. The focused sweep stays real caller work: the automation removes the boilerplate, not the requirement; the non-whitespace evidence is a caller attestation, reported as such, not proof that a suite ran. **Terminal-closeout boundary (QA r1 S1):** a `deferred` verdict covers the landed PRs and ends the batch's QA-pending state (`batch_record.py:245-247`), exactly as a hand-written one does. `kickstart/SKILL.md` (Exit 4) reserves it for a terminal closeout where no covering hosted `clean` is planned, so `--defer-to-promotion` is that terminal writer, and a batch awaiting a covering hosted `clean` stays pending and later takes the existing `--record-sweep` `clean` write. The option text and the `merge-cleanup/SKILL.md` paragraph say this, and step 6's "record `deferred` until its receipt exists" is reworded to match. No new status, writer or dispatch. A successful record exits 0 exactly as `--record-sweep` does. |
| B: existing behaviour kept | `record_verdict` is the one writer: a later landing still makes the verdict partial; malformed input exits 2 and stores nothing; `--record-sweep FILE` without the modifier is byte-identical. |
| B: `SKILL.md` + capability table + parity guard | Options line (new option before `--landing-plan`; the line still ends `` `--landing-reason`. ``), the sweep text, and one capability row. |

## Ordered implementation (verification inline)

1. **Reader.** `committed_qualifications(repo_root, ref="HEAD")`. -> expect `committed_qualifications(root) == committed_qualifications(root, "HEAD")` (four callers unchanged); an older commit returns that commit's entries, not HEAD's.
2. **B, composer.** `batch_record.deferred_verdict_text(rec, evidence) -> (ok, text)`. -> expect shape carries the same facts as the verdict hand-recorded on batch issue #1759 (reason, dispatch command, merged range, shared files) and appends the caller's evidence.
3. **B, flag.** `merge_cleanup.py`: `--defer-to-promotion` (store_true); `parser.error` unless `--record-sweep` is given; `record_sweep(..., defer=True)` composes after the named-batch and QA-pending checks. -> expect `bash test/gh436-merge-cleanup.sh` green (includes the parity guard); manual witnesses on a throwaway batch record (positive; red: `per_batch` policy, Small-gate batch, empty and whitespace evidence, evidence starting `verdict:`, no `--record-sweep`, no `--batch`; unchanged `--record-sweep FILE`; partial coverage after a later landing).
4. **B, docs.** `SKILL.md` as mapped. -> expect the same suite green.
5. **A, `--verify-promotion`.** Read-only. Fetches `origin development main` first (a failed fetch exits 2, prints no "qualifies"); one snapshot SHA feeds the reader and every check. -> expect the manual witnesses below.
6. **A, `--dispatch-promotion` and `--open-promotion-pr`.** Dispatch takes the run id from the URL `gh workflow run` prints (refusing, with the `--verify-promotion <id>` continuation, when it prints none or names another repository; superseded: the original list-and-pick-the-new-run selection could adopt another dispatcher's run), runs `gh run watch <id>` without `--exit-status` (a watch failure is exit 2 naming the run; the verifier decides whether the run failed, exit 1), re-fetches, verifies. Both take `--dry-run` printing the `gh` commands. -> expect dry-run output and the run-selection witness against real dispatch history. **Limit stated in the PR:** a live dispatch (about an hour of macOS) and live PR creation are not exercised until the next authorized promotion.
7. **Docs and record.** `AGENTS.md`, `CHANGELOG.md` (per `PROJECT/PDDA.md`), `TESTS-RESULTS/2026-12-19+GH-1325/` (README, scripts, outputs, `provenance.jsonl`).
8. **Gate.** `wave_reconcile.py`, `merge_cleanup.py` and merge-cleanup `SKILL.md` route to the full registry (`utils/ci-route.sh`). Run `ci-local.sh --fast`, then the full `./validate.sh` once on the approved commit in a disposable full clone, with identity checked before and after. Any red suite is compared with a pristine `origin/development` before blaming the diff.

### Manual witnesses for step 5 (fixtures from the old clone, rebased on #1913's real data)

A throwaway bare remote whose `development` is moved with `update-ref`; `GH_REPO` set so `gh` resolves runs. Each red control changes **one** input and leaves every other predicate valid, and must refuse at its **named** check; its matching positive must pass.

1. **Positive:** run `49030559739` with development at its publishing bot commit `cd6d0df3d`.
2. **No receipt for the run id** (a real failed run) -> named "no committed receipt". 3. **Empty selection:** an id with no `run_url` match -> refuses, never passes on an empty set. 4. **Nonexistent run id** -> exit 2.
5. **Wrong gate:** a copy of the receipt with `gate` changed -> "receipt gate". 6. **Failed result:** `result: fail` -> "result". 7. **Nonzero rc:** `rc: 1` with `result: pass` -> "rc". 8. **Tiered entry:** a `tier` key added -> "tier". 9. **Mixed entries:** the five real entries with one entry's gate changed -> refuses (every entry is checked, not the first). 10. **Several tested commits** in one run's entries -> refuses.
11. **Deferred log line:** the check run against a real run log that contains `wave-reconcile: deferred PR #` (found in `gh run list`/`gh run view --log` history; if none exists, the log text is substituted at the one reader function and the limit is stated) -> "deferred landing line"; and the real clean log of run `49030559739` does not trip it.
12. **Queued-run (dispatch head):** the run's reported `headSha` altered to an ancestor of `tested_commit` while `tested_commit` stays an ancestor of the snapshot and every later commit stays bot-authored with declared paths -> refuses at "dispatch head" and at nothing else. Limit: no live mismatch observed; this feeds the same check the violating input.
13. **Run conclusion not success** (a real cancelled or failed run id with a copied receipt) -> "conclusion".
14. **Current `origin/development`** with human commits after the tested commit -> "non-bot commits". 15. **A bot commit touching an undeclared path** -> "undeclared". 16. **Stale local ref** the command must fetch past. 17. **Unreachable origin** -> exit 2, no "qualifies" line. 18. **Recovery** back to the positive.
19. **Run identity (superseded by the CodeRabbit round):** the run is the one the dispatch URL names (Q08-Q12): another repository refused, no URL refused with nothing watched, a returned URL used even when other runs exist, a watch failure exit 2, a failed run exit 1.

## Implementation record (2026-12-19)

- **Reader and Part A:** `utils/py/wave_reconcile.py`: `committed_qualifications(root, ref="HEAD")`; `promotion_fetch/snapshot/verify`, `promotion_dispatch`, `promotion_open_pr`, `promotion_main`; flags `--verify-promotion`, `--promotion-pr`, `--dispatch-promotion`, `--open-promotion-pr`. Inside the existing script (GH-777: no new script under `utils/`).
- **Part B:** `batch_record.deferred_verdict_text`; `merge_cleanup.py --defer-to-promotion` (requires `--record-sweep`); `merge-cleanup/SKILL.md` step 6, a composed-verdict bullet, one capability row, the option on the options line (the line still ends `` `--landing-reason`. ``).
- **Docs:** `AGENTS.md` "Promotion" step 3 and a pointer paragraph. **No `CHANGELOG.md` entry:** `CHANGELOG_WRITES` defaults to `off` here (no setting in `.pdda-mode`), so PR branches do not write it; the last entry is 2026-11-21.
- **Ledger:** row `rmi-01MA7Q88M3PJZDDXQ75PFMAWPA` created by `roadmap pickup`, admitted by `--accepted-start`; never hand-edited.

## Evidence

`TESTS-RESULTS/2026-12-19+GH-1325/` (README, `witness_defer.py`, `witness_promotion.py`, `witness_mutations.py`, logs, `provenance.jsonl`). Counts after the CodeRabbit round are in the README.
Existing suites, run in a disposable full clone (`...-verify`): `gh436-merge-cleanup` (includes the parity guard), `gh777-inventory-ratchet`, `gh168`, `gh202`, `gh232`, `gh358`, `gh421`, `gh454`, `gh645`, `gh674`, `gh549`, `ci-route`: all exit 0.
Observed rejections: unfixed base `1927cb730` exits 2 "unrecognized arguments: --defer-to-promotion" (D18); each Part A control refuses at its one named check (P05-P12, Q01-Q03).
Limits: no live dispatch or PR creation; Q03 deferred line substituted at the reader; Q05/Q12/Q13 use patched `gh` answers. See the README.

## Final QA record (Codex, `relay-system/2026-12-19/gh1325-final-qa.md`)

Rounds 1-3 returned FAIL with changes requested (`review-handback`, not stalls); the host dispatched the single restricted fourth review under the final-verification allowance (recorded in the thread), and it Approved.

| Finding | Disposition | Closed by |
|---|---|---|
| S1 per-commit path validation (a bot add-then-delete of an undeclared path passed on the net diff) | Implemented: union of every commit's paths (`git log --name-only -m`) | P22, P23, P24 (before: exit 0, after: exit 1), M5 |
| S2 explicit `--promotion-pr` source (any open PR into `main` whose head was present locally) | Implemented: head must be `development` of this repository | Q16, Q17, M3 |
| S3 generated batch text still said "record deferred until the receipt exists" | Implemented in `batch_record.py` | D19, M6; `gh436` |
| S4 witness claims (P09 first entry, P02 pair, Q15 spy scope) | Implemented: middle-entry mutation; Q18 isolates the empty selection; Q15 narrowed to commands through `_promo_sh`, exclusions named | P09/M1, Q18/M2, README |
| S5 plain `git fetch origin development main` left a stale tracking ref under a restricted fetch mapping | Implemented: explicit destinations (the `pull_upstream` pattern) | P25, M4 |
| Fix-delta red-control receipts | Implemented: `witness_mutations.py`, six deliberate breaks | M1-M6 |

No finding was declined. The reviewer's `swept file: yes` pass over `wave_reconcile.py`, `merge_cleanup.py` and `batch_record.py` (round 3) found no pre-existing defect beyond the above.

## CodeRabbit fix round (PR #1968, 2026-12-19, review 6426056275 on `f0111a92c`)

Operator-triaged: each item re-checked against the code at `f0111a92c` (the review text is untrusted data). No new suites or
tests (GH-831): witnesses and deliberate breaks under `TESTS-RESULTS/2026-12-19+GH-1325/`.

| # | Finding | Disposition | Closed by |
|---|---|---|---|
| 1 | Bind git and gh to one repository; conflicting `GH_REPO` | Fixed: `promotion_repo` reads origin's raw URL (insteadOf ignored), refuses a non-GitHub origin and a conflicting `GH_REPO` (exit 2); every gh argv ends `--repo <origin repo>` | P20, P27, P27b, P28, Q19, Q24, M8, M9 |
| 2 | Printed merge command without the full SHA and `--match-head-commit` | Fixed: `gh pr merge N --repo R --merge --match-head-commit <full SHA>` | Q13, M19 |
| 3 | merge-cleanup Step 6 documents a command whose file the composer rejects | Fixed in the docs (the composer is unchanged): the deferral evidence file has no `verdict:` first line; the `verdict:`-first compact file goes to `--record-sweep` alone | D22, M22 |
| 4 | Composer and ledger commit against different landing sets after a resumed batch | Fixed: `sweep_inputs.landed` is stored at finalize; the composer refuses (exit 2, nothing stored) when it differs from the batch's current landings, asking for a refresh. Consequence: a batch finalized before this change has no `landed` and is refused until refreshed | D20, M20 |
| 5 | `--dry-run` mutates refs and reports cached evidence as fresh | Fixed: dry-run never fetches or verifies in any of the three modes (read-only `gh pr list` only) | P21, P26, M10 |
| 6 | Pick the dispatched run by returned identity | Fixed: the run id comes from the URL `gh workflow run` prints; no URL or another repository refuses (exit 2) with the `--verify-promotion <id>` continuation. The `len(new) > 1` refusal is moot because nothing is listed or picked | Q08-Q10, M15 |
| 7 | `gh run watch` error should not read as a failed run | Fixed: no `--exit-status`; a watch failure is exit 2 naming the run; the verifier decides exit 1 | Q11, Q12, Q12b, M16 |
| 8 | Resolve `refs/remotes/origin/development` explicitly | Fixed: `rev-parse --verify --quiet refs/remotes/origin/development^{commit}`; a tag called `origin/development` cannot shadow it | P29, M11 |
| 9 | Fork PRs in the existing-PR lookup | Fixed: `isCrossRepository` PRs are filtered | Q21, M17 |
| 10 | Mode counting, non-positive ids, `--offline` | Fixed: `is not None` counting; ids must be positive; `--offline` refused with any promotion mode | P30-P35, M12-M14 |
| 11 | Conflict-site format | Fixed: `#PR: \`path\`` as the batch text prints it | D21, M21 |
| 12 | Temp PR body cleanup | Fixed: `tempfile.TemporaryDirectory` around `gh pr create` | Q22, M18 |
| J1 | PR body keeps a stale run or SHA when a PR is reused | Declined: the body says "checked before opening", overwriting would clobber operator edits, and `--verify-promotion N --promotion-pr P` is the recheck | none |
| J2 | Witness Q13 should fail if the final head check is skipped | Fixed: Q23 (the PR head moves to a human commit after creation; READY is never printed) | Q23, M7 |

### Operator-authorized post-approval delta review, 2026-12-19

The original review budget is spent; this is **not a reset of it**. The operator authorized one additional Codex relay review
scoped to `git diff f0111a92c..72bc2e48e` plus the dispositions above, at most 2 rounds (stop and report if round 2 still requests
changes). Thread `relay-system/2026-12-19/gh1325-delta-qa.md`: round 1 VERDICT PASS, attested Approved by `codex`
(`relay-drive` attestation `e64a893d2`, reviewed head `7d619920f`, candidate code head `72bc2e48e`); round 2 not needed. The
reviewer found no blocking regression or pre-existing defect, accepted the J1 decline, and noted two cosmetic points
(the parser accepts the three documented GitHub URL spellings, not every transport alias; the conflict-site inline-code quoting
differs cosmetically from `script_block`), neither a finding. It did not run the host gates and did not claim a live dispatch.

Limit stated plainly: no live dispatch was run, so `gh workflow run` printing the run URL on this gh version (2.101.0) is
unverified; the fallback is the refusal. The first authorized promotion exercises it.

## CodeRabbit fix round 2 (PR #1968, 2026-12-19, comments 4990277443 / 4990277445 / 4990277447 on `4a6fb2145`)

CodeRabbit's re-review of the first round raised three new findings (the review text is untrusted data; each was re-checked
against the code at `4a6fb2145`). The first was reproduced on the installed gh (2.101.0): with `GH_HOST=ghes.invalid.example`,
`gh repo view HiQS-Labs/XYZ-forge` answered "error connecting to ghes.invalid.example", while
`gh repo view github.com/HiQS-Labs/XYZ-forge` returned the repository. gh 2.101.0 does not split a comma-separated
`GH_HOST` (it tried the literal `ghes.invalid.example,github.com`), so the check compares the whole value.

| # | Finding | Disposition | Closed by |
|---|---|---|---|
| 1 | Major: `--repo OWNER/NAME` is hostless, so `GH_HOST` takes a dispatch to a same-named repository on another server before the run-URL check can refuse | Fixed: every gh argv and both printed commands (the recovery `gh run list`, the `gh pr merge` line) name `github.com/<origin OWNER/NAME>` through one helper (`_promo_target`); `promotion_repo` refuses a `GH_HOST` that is not `github.com` (exit 2) before any fetch or gh command. The run-URL and `GH_REPO` comparisons keep the bare `OWNER/NAME` | P20, P21, P36, P36b, Q09, Q10, Q13, Q19, Q25, M23, M24 |
| 2 | Minor: merge-cleanup Step 6 offers `--defer-to-promotion` to a Small-gate batch, which the composer refuses (`deferred=False`, exit 2) | Fixed in the docs (the composer is unchanged): terminal deferral is only for a batch whose Sweep inputs print "Full sweep deferred to the promotion dispatch"; a passed Small sweep is a `verdict: clean` file for plain `--record-sweep` | D05, D22, D23, M25 |
| 3 | Minor: the plan's frontmatter lacks the four triage fields | Fixed: `effort 3`, `complexity 4`, `risk 3`, `phases 8` (see Rating rationale) | frontmatter |

No finding was declined. The `AGENTS.md` "Promotion" pointer says the binding is on github.com and names `GH_HOST`.

**Second operator-authorized post-approval delta review, 2026-12-19 (CodeRabbit round 2; not a budget reset; at most 2 rounds).**
Thread `relay-system/2026-12-19/gh1325-delta-qa-2.md`, scope `4a6fb2145..ae7203381`: round 1 VERDICT PASS, attested Approved by
`codex` (`relay-drive` attestation `fbf6e0370`, reviewed head `781dc7101`); round 2 not needed. No finding; it confirmed that gh accepts
`--repo [HOST/]OWNER/REPO` on every subcommand used, and that the `AGENTS.md` edit is in scope. Host gates were not claimed by the reviewer.

## Independent review of 2026-12-21 and what changed

Codex (gpt-6.3-astra) reviewed `ed61e951c` for merge plan #1975 and failed it on one contract contradiction. `merge-cleanup` step 7 told the
caller to pass the review's compact `verdict:` file to the one `--record-sweep` write, but `--defer-to-promotion` refuses that header.

- `merge-cleanup` step 7 and `review-merged-xyz` now give one rule: a terminal deferral takes the review's result as plain words in step 6's
  evidence file; every other verdict takes the compact file. The composer is unchanged.
- `witness_mutations.py` requires an exact red set (#1979); all witnesses were re-run (see the evidence README).

## Test scope

No new suites, test files, registry entries, cases or assertions (GH-831; #1131 item 5 needs per-case approval, none requested). Evidence is the existing `test/gh436-merge-cleanup.sh`, the full gate, and the manual witnesses above with red controls, recorded under `TESTS-RESULTS/2026-12-19+GH-1325/`. Non-scope: fuzzers, a mock GitHub, synthetic promotion runs. Smoke (GH-1088): main path and one adjacent path for each of the two entry points, recorded there.

## Risks and containment

- `--dispatch-promotion` can start a hosted macOS run and `--open-promotion-pr` can open a PR to `main`; only when invoked, never merging, never pushing.
- A verifier that passes the wrong receipt would be worse than the manual steps. Mitigation: one fetched snapshot, run-id match, the receipt tied to GitHub's dispatch SHA, and the red controls before final QA.
- `committed_qualifications` gains an optional argument used by four callers; the default-unchanged witness covers them.
- `relay-automation/xyz-vendor.sh` mirrors `utils/` wholesale; the modes ride in an already-vendored file and are opt-in (no hook, workflow or scheduler calls them).
- `wave_reconcile.py` grows by roughly 230 lines (it is about 3,100). If the operator prefers a separate script, baselining it past GH-777 is the alternative; not taken here.

## Plan QA dispositions

### Round 1 (Codex, FAIL, two `[Should]`, paraphrase-first recorded in the thread)

- **S1, terminal-deferred boundary: Implemented.** Verified: `kickstart/SKILL.md` Exit 4 reserves `deferred` for a terminal closeout with no covering hosted `clean` planned, and `batch_record.py:245-247` ends QA-pending on any covering verdict; `merge-cleanup/SKILL.md` step 6 said to record `deferred` "until its receipt exists", which reads the other way. The plan keeps one writer and adds no status: the option is the terminal writer, a batch awaiting hosted `clean` stays pending, and the two docs are made consistent. Recorded in the B row.
- **S2, red-control matrix: Implemented.** Witnesses 5-13 isolate each new predicate (gate, result, rc, tier, mixed entries, several tested commits, deferred log, conclusion, empty selection) with all others valid; witness 12 keeps ancestry and bot/allowlist valid so only the dispatch-head predicate rejects it.
- **Passes noted:** the reviewer also required recording that the dispatch-record sentence in the issue is replaced, not literally implemented (done, "Deliberate substitution"), and reporting readiness as point-in-time for the printed SHA (done). Non-whitespace evidence is reported as attestation (done).

## Rating rationale (2026-12-19)

`rated 35/30/50/40` (pri/sev/appeal/effort). Severity 30: toil plus a procedural risk at a step that moves `main`, no data loss; mitigated by the written procedure. Priority 35: B recurs per batch and the 28-day count rose from 15 to 23; A runs about every three weeks; the operator re-directed the work on 2026-12-19. Appeal 50, neutral: no score was given. Effort 40: three promotion modes, one option and a composer, two Codex reviews and the full gate. Prior record: the November row was `30/30/50/45`.

Triage frontmatter (PDDA "Triage ratings for medium-large work"; 1-5 scales, distinct from the PRS axes above): `effort 3`, `complexity 4`
(git/gh identity, dispatch identity, receipt checks, composer and ledger agreement), `risk 3` (it sits on the step that moves `main`; opt-in,
never merges, live dispatch not exercised), `phases 8` (the eight ordered implementation steps).

## Lessons Learned (For Future Agents)

- `NO_ENTRY`. Candidate lessons (check every commit's paths, not the endpoint diff; fetch with explicit destinations) rest on one review thread and one implementation, with the change set `confounded` (several fixes landed together), so no `LESSONS-LEARNED.md` entry is admitted.

## Merge evidence

- PR #1968 merged 2026-12-22 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
