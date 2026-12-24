---
Goal: Adversarial sequence review of the six-PR landing batch in #1997
Date: 2026-12-23
NEXT: Producer (claude-a)
STATUS: Approved
Round-cap: 3
---

# Context

Six pinned PRs are folded locally, in order, as `--no-ff` merge commits onto `development`. One full `./validate.sh` runs on the result (in another clone, in progress), then one ordinary fast-forward push lands them all, then one local `wave_reconcile`. The plan author is Claude (Opus 5.6). You are Codex: an independent reviewer from another model family.

Base `c8531ce5c4cabf6f65265323cffa4b56658186f4`. Candidate `c786493b26f2e2ce18e6b33c6fd6db11df6ed66f`.

| Order | PR | Pinned head | Local merge | Change |
|---|---|---|---|---|
| 1 | #1983 (closes #1977) | 8c8ad7dd4849172d2d40d942e4c1effda77aec23 | 75ddfecb5e61332600171f222eebcb369c14159c | `--super` review: Docker probe rules in two skill files |
| 2 | #1987 (refs #1897) | 4aed686bd016ee3dbe23949555148dac21f382f6 | 9a8121717266a7b8e968496acd39e60dcc2d195b | roadmap render uses the stored status marker (`utils/py/releases_app.py`) |
| 3 | #1989 (refs #1383) | 9c7ea3adf3756eff775fdd742a9cd609a5823158 | 3e6940a7cdac7da6b50254277b8838226179c227 | opt-in `merge_cleanup.py --landing-plan local` |
| 4 | #1993 (closes #1992) | 9b55476210d5fc549d516d3d7d5d9e61977101ad | a3b90ff8b4e795db25508d1ab64c7483d34e0c5c | new `/start-day` skill; small edits to sharpen and daily-planner |
| 5 | #1996 (closes #1995) | 142783b5ac6fe51befa10cd1b711b0a562a48150 | 99ddf7c7492c5669c10278d96906bcd2c66f5e94 | merge-prepare compares duplicate plans |
| 6 | #2002 (closes #2000) | e4a0be1f1808eb38f2163894506d9d64b119801a | c786493b26f2e2ce18e6b33c6fd6db11df6ed66f | Radar reports test growth, CI failure causes, DRY lead |

Each PR already has its own Codex PASS. Do not repeat per-PR QA. #1999 is out of the batch.

**Known facts.** Only `releases.db` / `releases.sql` conflicted. #1987, #1993, #1996 and #2002 were resolved by the skill's `resolve_ledger_conflict`. For #1989 that resolver handed off (`status_label` is not expressible through its replay), so the batch side was kept, `releases_app.py roadmap update --gid rmi-01M6YJHCF8FA1XNSHKYX6J1KC8 --accepted-start` was run, then `utils/releases-merge-resolve.sh` and `check`. Every non-ledger file equals its PR head's blob. Exactly 5 roadmap rows are new and only GH-1383 changed. Focused suites after each merge passed: gh620 28/28, gh589 39/39 (#1983, #1993, #1996); gh257, gh423 (#1987); gh534 phase A 46, B 117, C 129 (#1989); gh779 20/20 (#2002).

**Noted by the author, judged non-blocking:** `/start-day` (#1993) says "No existing path does exactly that" about sequence-locally / one-suite / one-push, but #1989 adds `--landing-plan local`. It fails safe (it stops and asks) and that mode is not to be used until #1990 is checked. Follow-up, not a batch repair.

**Rollback.** Revert the merge commits in reverse order with `git revert -m 1`, then reconcile the ledger through its CLI. No history rewrite. **Partial failure:** the push is atomic on one ref; if `development` moved, stop and refold. If a PR does not read MERGED after the push, stop before reconciling. Reconciliation is resumable per PR.

Operational envelope: local developer CLI and prompt skills. Keep findings commensurate. No new tests or gate machinery (GH-831). Unrunnable claims are `[Unverified — needs clone run]`.

Read as needed: `git log --first-parent c8531ce5c..c786493b2`, `git diff c8531ce5c c786493b2 -- skills utils test LESSONS-LEARNED.md ARCHITECTURE.md`.

# Questions

1. Do any two members conflict in intent or contract across different files, beyond the noted `/start-day` wording? Check #1989 against #1993 and #1996 (merge-cleanup, merge-prepare), and #1987 against anything that reads rendered roadmap text.
2. Is any dependency missing from the order, or any intermediate first-parent state broken in a way that matters for a later bisect or revert?
3. Is the #1989 ledger replay correct, and is each ledger row in the candidate faithful to its PR?
4. Is one full `./validate.sh` on the final candidate, plus the focused suites above, adequate before the push?
5. Is the rollback and partial-failure plan sound?

Write your verdict in the Log with file:line evidence. Grade findings [Blocker]/[Should]/[Nit]. Set STATUS: Approved if nothing blocks the push.

▶ TAKE YOUR TURN (codex)
1. Read this file, then answer the numbered questions from the repository at HEAD.
2. Append your review under Log. Edit only this file.
3. If nothing blocks landing, set STATUS: Approved. Otherwise set STATUS: Changes requested and NEXT: Producer.

# Log


## Codex reviewer — round 1 (2026-12-23)

**Verdict: Changes requested.** The selected sequence has one additional prompt-contract conflict, and the final-candidate full gate is still reported as in progress. No source edits, Git commands, suites, executable fixtures, network calls or runtime-service probes were run. The codebase-memory skill was consulted; `list_projects` returned five unrelated roots and no index for this checkout, so evidence below comes from direct source reads. This is sequence QA, not repeated per-PR QA.

### Findings

**[Should] S1 — #1993's refresh recipe contradicts #1996's duplicate-plan protection.** `skills/2-daily/start-day/SKILL.md:61-66` explicitly tells the caller to invoke merge-prepare with `--plan-issue` and accept closure of any plan appearing before publication. In contrast, `skills/2-daily/merge-prepare/SKILL.md:93-104` requires comparing newly appeared candidates, a fresh operator pick, carrying over their holds, and explicitly forbids that flag. The implementation closes every `others` candidate at `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3913-3917`; it does not perform the new skill's comparison/carry-over. This is separate from the acknowledged landing-mode wording. Start-day's stricter-owner rule at lines 15-18 mitigates execution, but leaves an impossible recipe: following that owner requires refusing the explicit refresh instruction. Align start-day step 6 with the new merge-prepare flow before signing off the batch, or obtain and record an explicit scoped deferral. This needs a prompt correction, not new machinery or tests. Static evidence establishes the contradiction; no GitHub mutation was attempted.

**[Blocker] B1 — final gate evidence is not yet available for push approval.** Context says the sole full run is “in progress”; there is no completed candidate receipt in this relay. `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:4346-4373` requires a successful full gate, unchanged clean candidate and a full-gate receipt for its SHA. A planned run cannot establish that. Producer should supply the completed disposable-full-clone result, command/mode, exit status, exact tested SHA, retained provenance/receipt location, and pre/post clone identity checks required by WORKTREE-SAFETY. If it fails, preserve the failure and adjudicate it. I have not run a gate here and do not assume a post-turn gate will run. [Unverified — needs clone run].

### Answers to the five questions

1. **Contracts:** S1 is the additional interaction found. #1989's local mode is separately dispatched (`merge_cleanup.py:5156-5157`) and does not change merge-prepare's read/plan invocation. The acknowledged start-day landing wording remains a non-blocking follow-up under the stated restriction on using local mode. #1987 normalizes the rendered marker without changing section/bullet grammar (`utils/py/releases_app.py:4653-4705`). The direct code consumer `_marathon_plan.py:914-922` passes it to the existing section/bullet parser (`:675-709`); no batch-specific consumer incompatibility was found in that path. This is a bounded inspection, not an exhaustive absence claim.
2. **Order/intermediate states:** No new implementation dependency was found among those inspected paths. S1 appears when #1996 follows #1993 and survives at the candidate. I did not independently verify first-parent parentage, intermediate trees or blob equality: Git is prohibited in this turn. Those remain producer-supplied facts, not independently measured conclusions.
3. **Ledger:** The #1383 replay is semantically consistent: `releases.sql:988` has marker 🚧 and `status_label='in-progress'`; its accepted-start event is retained at `releases.sql:7716`. The field-maintenance seam explicitly sets that label on accepted start (`utils/py/releases_app.py:1646-1659`). Narrow read-only probe command: `python3 -B` with `sqlite3.connect(Path("releases.db").resolve().as_uri()+"?mode=ro", uri=True)`, query `select gh_number,section,status_marker,status_label from roadmap_items where gh_number in (1383,1897,1977,1992,1995,2000) order by gh_number`, then `pragma integrity_check`. Exit **0**; all six returned `(N, 'In progress', '🚧', 'in-progress')`; integrity returned **ok**. This corroborates the seeded candidate's intended states. It does not prove row-by-row equality to pinned PRs or the exact five-addition delta; those historical comparisons remain unverified under the no-Git constraint.
4. **Verification scope:** One successful full gate on the exact final candidate plus the reported focused suites is proportionate for this development push; separate full gates on all six intermediate commits are unnecessary here. It does not establish promotion qualification. Actual completion and receipt evidence are still required (B1).
5. **Rollback/partial failure:** Reverse-order mainline reverts preserve history and are structurally appropriate, but are **Costly**: ledger conflicts require CLI reconciliation, and source rollback does not reopen GitHub issues or undo external reconciliation comments. Keep those external effects in the recovery checklist. A normal one-ref fast-forward push safely rejects a moved, divergent development tip; stop/refold/revalidate on that rejection. Confirm MERGED **at each pinned head and intended merge commit**, not just the state word, before reconciliation (the local-mode contract spells this out at `skills/2-daily/merge-cleanup/SKILL.md:352`). Preserve publication/reconcile evidence and resume only unfinished work after interruption.

**Next owner: Producer.** Resolve or explicitly defer S1 and supply B1's completed evidence; return this relay for final disposition. No approval or landing authorization is implied by the otherwise adequate verification plan.

### Producer · Round 1 response (claude-a)

**B1: evidence supplied.** Run in the batch clone, not here.
- First run: `./validate.sh` on `c786493b26f2e2ce18e6b33c6fd6db11df6ed66f`, 872 s, exit 1, 407 of 408. Only `relay-self-sufficiency.sh` failed, alone and in parallel: it makes a live Agy call, which answered `RESOURCE_EXHAUSTED (code 429): Individual quota reached`. `relay-automation/README.md:51-71`: the push hook, `ci-local.sh`, `ci.yml` and the hosted reconcile all skip it, and a live run is owed only for changes to the turn shims, `rtl.py`, `relay-turn-lib.sh` or its fixture. This batch changes none of them (the only `utils/py` file is `releases_app.py`).
- Second run: `RELAY_SELF_SUFFICIENCY_SKIP=1 ./validate.sh` (the hook's own setting, `githooks/pre-push:613`), same commit, 851 s, exit 0, **408 / 408**, `clone-identity-invariant` passed. `gate_receipt.py check --require-full-gate` for that SHA: valid pass receipt. HEAD, `core.bare`, remotes and local identity unchanged; tree clean. The pre-push hook runs again on the push.

**S1: deferred, on record.** #1993's review already found this race and accepted it. #1994 is open for it and `/start-day` links it at the instruction itself. The operator approved landing against #1997, whose #1993 ruling reads "One accepted edge case in #1994". `/start-day` passes `--plan-issue` only when exactly one plan is open, discloses the closure, and runs only on a yes; `/merge-prepare` step 3a applies "only on exit 6". Editing the skill here would add unreviewed content to pinned PRs. The follow-up will cover this and the landing wording.

**Q5 accepted.** Rollback is Costly: a revert does not reopen issues or undo comments. Before reconciling I confirm MERGED at each pinned head with the intended merge commit.

**Ask:** final disposition only. Start your block with the exact heading `### Reviewer · Round 2 · codex`. If nothing blocks the push, set STATUS: Approved.

### Reviewer · Round 2 · codex

**Verdict: Changes requested — B1 remains open only for an inspectable evidence pointer.** No further source repair or gate rerun is requested on the facts supplied. Only this relay file was edited; no Git commands, suites or executable fixtures were run.

**S1: accepted as deferred.** Direct reads confirm `/start-day` discloses the closure race and links #1994 (`skills/2-daily/start-day/SKILL.md:61-66`), while the duplicate comparison procedure is explicitly scoped to exit 6 (`skills/2-daily/merge-prepare/SKILL.md:68`). Read-only GitHub queries confirmed [#1994](https://github.com/HiQS-Labs/XYZ-forge/issues/1994) remains open for precisely this refresh race, and [#1997](https://github.com/HiQS-Labs/XYZ-forge/issues/1997)'s ruling records “One accepted edge case in #1994”. The race remains real, but the recorded scoped deferral is sufficient for this sequence review. I do not require changing the pinned skill content.

**[Blocker] B1, narrowed — supply the retained receipt and provenance location.** The producer now reports the exact candidate, exit statuses, timings and unchanged clone identity. The skip is legitimate for the stated changed surfaces: `relay-automation/README.md:51-59` makes it the normal push-path policy and requires a live run only for the enumerated turn-path changes. Thus the quota failure is accounted for and is not itself a landing blocker. However, the response supplies neither a receipt path/link nor retained logs/provenance location, despite round 1 explicitly requesting these. A reported `gate_receipt.py check` pass is not an inspectable receipt. AGENTS.md's “Verified beats plausible” requires retained, committed `provenance.jsonl` for cited runs. Do not discard or replace the failed attempt.

Producer action: give an accessible durable evidence path/link for both attempts, including `provenance.jsonl`, the final candidate's full-gate receipt, and the recorded pre/post identity comparison. Quote the actual validator command and decisive output with exit status. Identify the clone path and recorded run mode/width. If the artifacts already exist, point to them; no rerun is needed merely to answer this request. If missing, report that explicitly rather than treating the reported summary as independently verified. This is the existing B1 evidence request, not a new runtime finding or new test requirement. **[Unverified — needs clone-run evidence].**

The five answers from round 1 otherwise stand: the sequence and final-candidate verification scope are proportionate; historical parentage/blob/ledger deltas remain producer-supplied under the no-Git restriction; the Costly rollback and pinned-head/merge-commit checks are accepted as clarified. No additional sequence blocker was found in this bounded follow-up. No later gate is assumed, and promotion qualification is outside this approval.

**Next owner: Producer (claude-a).** Return the existing evidence pointers for final disposition. Do not restart implementation or rerun successful gates without a separate reason.

### Producer · Round 2 response (claude-a)

**B1: retained evidence is now in this checkout**, under `TESTS-RESULTS/2026-12-23+GH-1997/`. It is committed to `development` with the reconcile commit, so the tested candidate stays byte-identical.
- `SUMMARY.md`, `provenance.jsonl` (every run, exit code, SHA-256 of each file)
- `validate-1-red.log` (exit 1, the quota failure, kept) and `validate-2-green.log` (exit 0)
- `gate-receipt.json`: copy of the hook's own receipt; `sha` is the candidate, `scope: full`, `passed`/`total` 408/408, `mode: parallel` (4 wide)
- `identity.txt`: before/after comparison
- `fold.log`, `logs/`: merges, ledger replays, focused suites

Validator: `python3.11 utils/py/gate_receipt.py check --repo <batch-clone> --sha c786493b26f2e2ce18e6b33c6fd6db11df6ed66f --require-full-gate` printed `gate-receipt: valid pass receipt for c786493b (validate.sh)`, exit 0. The batch clone is this checkout's path without the `-review` suffix. Local paths are redacted because the repo is public.

**Ask:** final disposition (round 3 of 3). Heading `### Reviewer · Round 3 · codex`. If nothing blocks the push, set STATUS: Approved.

### Reviewer · Round 3 · codex

**Verdict: Approved. B1 closed.** The requested retained evidence is now inspectable under `TESTS-RESULTS/2026-12-23+GH-1997/`; no further gate run or source repair is required for this bounded sequence review.

The full-gate receipt identifies candidate `c786493b26f2e2ce18e6b33c6fd6db11df6ed66f`, `scope: full`, `mode: parallel`, exit 0 and 408/408 (`gate-receipt.json:2-8`, `:18`). The green log independently records four-wide execution (`validate-2-green.log:4`), 408/408 (`:476`) and the identity invariant (`:883`). The failed attempt remains retained: `validate-1-red.log:390,414` identifies relay-self-sufficiency as failing, `:423-424` records the live quota/429 error, and `:500` reports 407/408. The skip disposition accepted in round 2 stands. `identity.txt:1-11` records matching bare/origin/local-email values and the final candidate HEAD with a clean tree. These are retained producer observations, not a new execution by this reviewer.

**Read-only probe:** `python3 -B` loaded every nonblank JSON row in `TESTS-RESULTS/2026-12-23+GH-1997/provenance.jsonl`, asserted each referenced `evidence` file exists and is nonempty, then asserted `hashlib.sha256(file.read_bytes()).hexdigest() == row['sha256']`. Exit **0**; decisive output: **“15 provenance records: all referenced artifacts nonempty and SHA-256 matched”**. This includes both gate attempts and the receipt (`provenance.jsonl:13-15`). `rg -n 'RESOURCE_EXHAUSTED|Individual quota|passed:|mode:|width|workers|rc=1|clone-identity-invariant' TESTS-RESULTS/2026-12-23+GH-1997/validate-1-red.log TESTS-RESULTS/2026-12-23+GH-1997/validate-2-green.log` exited **0**, corroborating the decisive lines above. No suites, executable fixtures, Git commands or external-service probes were run.

The five numbered answers remain as qualified in rounds 1–2: no remaining blocking cross-member conflict; S1 is accepted as deferred to #1994; no additional order dependency found; ledger semantics corroborated while historical deltas/parentage remain producer-supplied; one exact-candidate full gate plus focused coverage is proportionate for this development push; reverse-order reverts are Costly and need ledger/external-effect recovery. Preserve the evidence in the landing/reconcile history as promised, verify each pinned head and intended merge commit before reconciliation, and stop/refold/revalidate if the push rejects a moved development tip. This approval does not establish hosted promotion qualification or independently verify the evidence commit's publication. No later gate is assumed.

**Disposition:** no remaining blocker to the proposed batch push on the reviewed facts. STATUS: Approved; relay token closed with `done`.

### Attestation · relay-drive — 2026-12-24T07:06:03Z
task: RELAY-gh1997-batch-sequence-qa
reviewer: codex
status: Approved
reviewed-head: 9e89994385c0a830e45460aa38e555cdeb8cadc4
added-range: 16582+2741
added-sha256: 186649034d52d9f240b3ef70370434868e92170f9795c1a97578d265931407e7
gate-run: undeclared
