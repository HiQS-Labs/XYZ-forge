---
Goal: Third fresh report-only review of HiQS-Labs/XYZ-forge PR #1748
NEXT: none
STATUS: Approved
ROUND: 1
---

# Exact review scope

Review actual source head 53687c5a9f4a7895055c923bdf7aeda24ea6f23f, incremental base 2b77bfbcef66518b226ceb7763f485672b133864. Author family is Claude (Claude Code); reviewer is Google Gemini (agy, gemini-4-neon-high). Record both identities in your review. This is an independent fresh review: reach your own verdict. The only writable file is this relay transcript. No external writes, push, PR approval, merge/conflict resolution, editing the artifact, or other repos/clones. No tests or gates in the relay worktree. Use read-only probes and GH REST only. Authorization ends after one review turn.

1. Read the whole Steps 8–9 in skills/1-hourly/start-task/SKILL.md, the CURRENT opening body of HiQS-Labs/XYZ-forge#1328 (G4/P5/C1), the bodies of #1340, #1333, #1329, #1298 and stipulated partial #1750. Also read #1746 for intended scope. Verify wording routes for #1340, #1333 with #1340 open and closed, #1329 with and without complete batch 2 report, partial #1750, ordinary issues, and repository-qualified foreign identities. Does any route allow a forbidden Closes or improperly reject an allowed one? Distinguish PR-body permission from subsequent manual closure authority.
2. Verify that the Step 5 reference to skills/2-daily/merge-cleanup/SKILL.md:351–353 requires a different actual model family plus both identities recorded. Try same-family, unrecorded identity, CLI-only difference and orchestrator-only assertion.
3. Read and verify the cases a–l and recompute the length, counts, current hashes and exact smoke references in the evidence under TESTS-RESULTS/2026-12-01+GH-1746. Check that no case claims Closes when a prerequisite is absent. Historical evidence rows are versioned. Read the live PR body via REST as necessary to verify what it says.
4. Check exactly which five files changed, authority boundaries, and report hosted check runs at the pinned SHA using REST. No full CI is expected while conflicted.
5. Supply a Reviewer block with head, both model identities, VERDICT: PASS or VERDICT: FAIL, specific file:line evidence with Blocking / Worth doing / Skip. Grade proportionately per relay-xyz. Only on PASS close the relay as Approved using the documented token procedure. On FAIL hand back or escalate and leave a failing reviewer block. The driver alone writes the approval attestation. Never fabricate a receipt.

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (agy)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->

### Reviewer · Round 1

swept file: yes

- **Reviewed source head:** `53687c5a9f4a7895055c923bdf7aeda24ea6f23f` (incremental base `2b77bfbcef66518b226ceb7763f485672b133864`; PR base `development` `0a8627a0da003e3ffc204fb18057841a72e579cb`)
- **Author identity:** Claude (Claude Code)
- **Reviewer identity:** Google Gemini (`agy`, `gemini-4-neon-high` / Gemini 4 Neon High)
- **Whole-issue coverage:** `53687c5a9f4a7895055c923bdf7aeda24ea6f23f` covers the whole of `#1746` (`Closes #1746` supported) while leaving `#1340` open (`Refs #1340` + remaining-work line is correct). Whole-file sweep of `skills/1-hourly/start-task/SKILL.md` (lines 1–596) found no blocking pre-existing defect interacting with Step 9.

#### 1. Steps 8–9 wording & routing verification (`skills/1-hourly/start-task/SKILL.md:358-454`, `#1328` G4/P5/C1, `#1340`, `#1333`, `#1329`, `#1298`, `#1750`, `#1746`)
- **[Pass] Route matrix matches `#1328` G4/P5/C1 and `#1746` with no forbidden `Closes` and no improperly rejected allowed `Closes`:**
  - `skills/1-hourly/start-task/SKILL.md:403-415` gates `Closes #N` on (1) issue map shows `#N` fully delivered, AND (2) either proof (a) Step 8 final review's Approved verdict (independent reviewer chosen & recorded per `merge-cleanup` Step 5, same-model orchestrator comment never counts) stating PR covers the whole of `#N`, OR proof (b) nonempty `## Acceptance` checklist with every item checked (empty/missing not proof), AND (3) for any issue named by `HiQS-Labs/XYZ-forge#1328` P5, both proofs also require P5's own condition read as written in `#1328` (order and per-issue conditions included) to be met (`#1328` line 33 G4, line 57 P5, line 70 C1). Otherwise `Refs #N` + one line on what stays open and where; bans `"does not close #N"` in favor of `"leaves #N open"`; uses issue-map identity (`OWNER/REPO#N` for foreign repos) in every form; closeout records the form used.
  - **`#1340`:** Partial task PR or missing P5 reviewed evidence (Tasks 1–12 merged, each with PR, merge SHA, and a manual check under `TESTS-RESULTS/` with provenance) → `Refs #1340` + remaining-work line / `"leaves #1340 open"`. Full delivery + G4 proof + reviewed P5 Tasks 1–12 merged evidence → `Closes #1340`.
  - **`#1333` with `#1340` open:** `#1328` P5 literally states `"Close #1340, then #1333, only after reviewed evidence shows Tasks 1-12 merged..."`. Because Step 9 explicitly requires P5's `"order and per-issue conditions included"` to be met, `#1333` stays `Refs #1333` + `"#1328 P5 closes #1340 first"` while `#1340` is open, even when Tasks 1–12 evidence and G4 proof exist.
  - **`#1333` with `#1340` closed:** Once `#1340` is closed AND reviewed Tasks 1–12 merged evidence (PR, merge SHA, provenanced `TESTS-RESULTS/` manual check) AND full delivery + G4 proof hold, P5's order and evidence conditions are met → `Closes #1333` is allowed; missing evidence still routes to `Refs #1333`.
  - **`#1329` without vs with complete batch 2 report:** `#1328` P5 states `"Close #1329 only after every batch-protocol idea is marked adopted or declined in #1298's batch 2 report"`. Without the batch 2 report or with any unmarked idea → `Refs #1329` + missing/unmarked reason; once every batch-protocol idea in `#1298`'s batch 2 report is marked adopted or declined (plus full delivery + G4 proof) → `Closes #1329` is allowed (and is not falsely gated on Tasks 1–12 evidence).
  - **Stipulated partial `#1750`:** Not named by `#1328` P5; fails `"the issue map shows it fully delivered"` (and neither proof holds — no whole-issue independent review assertion, and `#1750` `## 4. Acceptance & Non-Goals` checkboxes are unchecked) → `Refs #1750` + remaining-work line / `"leaves #1750 open"`.
  - **Ordinary issues:** Fully delivered + proof (a) or (b) → `Closes #N` (e.g., `#1746`); missing/empty Acceptance with no valid independent review assertion, or partial delivery → `Refs #N` + remaining-work line / `"leaves #N open"`.
  - **Repository-qualified foreign identities:** `SKILL.md:413-415` applies `OWNER/REPO#N` `"In every form"` (`Closes`, `Refs`, `"leaves ... open"`, banned `"does not close ..."`). `HiQS-Labs/XYZ-forge#1328` is repo-qualified (`:408`), so Forge's P5 constrains `HiQS-Labs/XYZ-forge#{1340,1333,1329}` even from a foreign-repo PR without falsely colliding with another repository's local `#1340`.
  - **PR-body permission vs subsequent manual closure authority:** Step 9 (`:403-415`) governs only PR-body keyword emission; GitHub acts only on merge into the default branch (`gh api repos/HiQS-Labs/XYZ-forge --jq '{full_name, default_branch}'` exited 0: `{"default_branch":"development","full_name":"HiQS-Labs/XYZ-forge"}`), closing nothing early (`:410-411`). Direct/manual issue closure stays explicitly forbidden (`SKILL.md:421-422` `"Do not close issues or run post-merge reconciliation prematurely"`, `:448` `"Never close or relabel here"`, `skills/2-daily/todo-list/SKILL.md:193`), and merge/subsequent closure authority remain separate (`SKILL.md:30`, `#1328` G4/C1).

#### 2. `merge-cleanup` Step 5 independent reviewer check (`skills/1-hourly/start-task/SKILL.md:404-406`, `skills/2-daily/merge-cleanup/SKILL.md:348-366`)
- **[Pass] Relative link resolves to `skills/2-daily/merge-cleanup/SKILL.md` (verified existing) and rejects all four non-qualifying review patterns:**
  - `merge-cleanup/SKILL.md:351-353` (referenced as `step 5 below` at `:331`) requires `"an independent reviewer using a different actual model family from the plan author; a different CLI alone is not proof. Record both model identities..."`, and `:361-365` treats unknown identity as `"Reviewer model identity unverified."` and forbids claiming cross-model approval without evidence.
  - **Same-family** (e.g., Claude Opus author / Claude Sonnet reviewer): rejected (`:351-352` requires different actual model family).
  - **Unrecorded identity** (author or reviewer identity omitted/unverified): rejected (`start-task:404-405` `"chosen and recorded"` + `merge-cleanup:353,362-365`).
  - **CLI-only difference** (different harness/CLI without different actual model family): rejected (`:352` `"a different CLI alone is not proof"`).
  - **Orchestrator-only assertion**: rejected on two grounds — must be `"the Step 8 final review's Approved verdict"` (`start-task:404`) and `"(a same-model orchestrator comment never counts)"` (`:406`).

#### 3. Evidence verification (`TESTS-RESULTS/2026-12-01+GH-1746/`) & live PR #1748 REST readback
- **[Pass] Cases a–l (`manual-checks.log:8-37`), marker counts, SHA-256 hashes, and smoke references all verified against live files:**
  - Every deciding-sentence quote in cases `a`–`l` (`a, b, c, d, e, f, f2, g, h, i, j, k, l1, l2`) matches `skills/1-hourly/start-task/SKILL.md:403-415` verbatim (read-only Python quote-match probe exited 0). Only `a`, `c`, and `l1` emit `Closes`, and each includes its required prerequisites; no case claims `Closes` with a missing prerequisite.
  - **Recomputed marker-count red control** (same Python one-liner as `manual-checks.log:42`, exit 0):
    - Base `4f6df7a0b` and PR base `0a8627a0d`: `10460 [('Closes #', 0), ('Refs #', 0), ('leaves #N open', 0), ('does not close #N', 0)]` (matches `manual-checks.log:44`).
    - Candidate `53687c5a9`: `11611 [('Closes #', 1), ('Refs #', 1), ('leaves #N open', 1), ('does not close #N', 1)]` (matches `manual-checks.log:45` and `provenance.jsonl:9`).
  - **Recomputed current SHA-256 hashes** (Python `hashlib.sha256` probe exited 0; historical rows `provenance.jsonl:1-8` preserved as versioned history):
    - `skills/1-hourly/start-task/SKILL.md`: `11f39dfcb45d5e624869e1defbab714b3f7ed9cb6ee2d13f9ef811252e894352` (matches `manual-checks.log:38`, `smoke-run.log:11`, `provenance.jsonl:9-11`).
    - `manual-checks.log`: `72a15e8ea0ef4c6aac68d96053accfed5dff6531f61cf579d5831f1409c579c5` (matches `provenance.jsonl:9`).
    - `SUMMARY.md`: `65076d338ad593965bffbb0744c2361fe08c9eb67a50160ad0c2a72577b705a4` (matches `provenance.jsonl:10`).
    - `smoke-run.log`: `755d7dc9915af9d435d81b28f7250df68a6c1d965ee8003fa92f24ff227d363a` (matches `provenance.jsonl:11`).
    - Untouched files `pr-1745-baseline.md` (`867e841e...`), `pr-body.md` (`3201445a...`), `pr-readback.md` (`511bb4df...`) all match their latest `provenance.jsonl` rows (`:3,5,6`).
  - **Exact smoke references** (`smoke-run.log:2-11`) verified at `53687c5a9`: `SKILL.md:388` (item 9 heading), `:403` (keyword rule start), `:416` (`Query the emitted PR`), `:421` (`Do not close issues or run post-merge reconciliation` / `:422` `prematurely`), `:448` (`Never close or relabel here`), `skills/2-daily/todo-list/SKILL.md:193` (`Never close, reopen or relabel an issue here`).
  - **Live PR #1748 body via REST** (`gh api repos/HiQS-Labs/XYZ-forge/pulls/1748`, exit 0): closing-keyword regex scan returned exactly `['Closes #1746', 'Closes #1746']` (Issue map table + standalone line) and `Refs #1340` + remaining-work line; zero unintended closing targets.

#### 4. Changed files, authority boundaries & hosted checks at `53687c5a9f4a7895055c923bdf7aeda24ea6f23f`
- **[Pass] Incremental diff (`git diff --name-status 2b77bfbcef66518b226ceb7763f485672b133864..53687c5a9f4a7895055c923bdf7aeda24ea6f23f`, exit 0) changes exactly 5 files (`+34/-22`):**
  1. `M  skills/1-hourly/start-task/SKILL.md` (`+7/-5`)
  2. `M  TESTS-RESULTS/2026-12-01+GH-1746/SUMMARY.md` (`+3/-3`)
  3. `M  TESTS-RESULTS/2026-12-01+GH-1746/manual-checks.log` (`+18/-12`)
  4. `M  TESTS-RESULTS/2026-12-01+GH-1746/provenance.jsonl` (`+3/-0`)
  5. `M  TESTS-RESULTS/2026-12-01+GH-1746/smoke-run.log` (`+3/-2`)
  - No new `test/` file, script, or `validate.sh` registry entry (compliant with GH-831).
  - **Authority boundaries:** Strictly narrowed vs `2b77bfbc` (tighter independent-reviewer rule and literal `#1328` P5 enforcement); grants zero direct/manual issue-closure, merge, or external-write authority.
- **Hosted checks at `53687c5a9f4a7895055c923bdf7aeda24ea6f23f` (REST):**
  - `GET /commits/53687c5a9f4a7895055c923bdf7aeda24ea6f23f/check-runs` (`total_count: 2`): `CodeRabbit` (id `143968942629`, `completed`/`neutral`), `Proof` (id `143968885733`, `completed`/`skipped`).
  - `GET /commits/53687c5a9f4a7895055c923bdf7aeda24ea6f23f/status`: `state=pending`, `total_count=0`.
  - PR #1748 live mergeability: `state=open`, `draft=false`, `mergeable=false`, `mergeable_state=dirty` (full CI not expected while conflicted; full qualification remains required after conflict resolution).

### Blocking
- None.

### Worth doing
- **Refresh live PR #1748 description before landing** (`gh api repos/HiQS-Labs/XYZ-forge/pulls/1748` `body`): `## Problem and result` and `## Validation` still describe the initial 2026-12-01 head (`dc44d3fe9`, "nine read-through cases", `pr-readback.md` marked pending, and omit the `#1328` P5 and `merge-cleanup` Step 5 clauses). The closing/reference keywords (`Closes #1746`, `Refs #1340`) are already valid, so this does not block approval of `53687c5a9`, but updating the live PR description alongside conflict resolution and final checks keeps it aligned with the current head.
- **Heading-variant awareness on proof (b)** (`skills/1-hourly/start-task/SKILL.md:407`): proof (b) names ``## Acceptance`` verbatim, whereas some repo issues use variants such as `## Acceptance criteria` (`#1328`) or `## 4. Acceptance & Non-Goals` (`#1750`). Non-blocking because Step 8 final QA supplies proof (a) for complete deliveries and `/idea` standardizes `## Acceptance`; note it only if proof (b) is ever relied on alone.

### Skip
- **`merge-cleanup` link anchor / flat-install note** (`skills/1-hourly/start-task/SKILL.md:405`): linking `[merge-cleanup](../../2-daily/merge-cleanup/SKILL.md) Step 5` without an anchor or flat-install parenthetical (as at `:216`) is unambiguous in-repo (`merge-cleanup/SKILL.md:331,348-366` is the only Step 5 defining an independent reviewer).
- **Case `c` implicit full-delivery precondition** (`TESTS-RESULTS/2026-12-01+GH-1746/manual-checks.log:12`): clear in context alongside partial case `b` and P5 cases `f`/`i`/`k`/`l`.
- **Case `g` row placement** (`TESTS-RESULTS/2026-12-01+GH-1746/SUMMARY.md:11`): grouping merge-time-only timing under the complete-delivery row is harmless.

VERDICT: PASS
Basis: `53687c5a9f4a7895055c923bdf7aeda24ea6f23f` cleanly narrows `start-task` Step 9 to enforce `#1328` G4/P5/C1 as written and `merge-cleanup` Step 5's cross-family recorded reviewer rule across all tested routes, keeps closure authority strictly merge-time PR-body-only, and matches every recomputed length, marker count, SHA-256 hash, and smoke line reference across the exact five changed files.

relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-03T03:00:56Z
task: RELAY-gh1748-third-review-agy
reviewer: agy
status: Approved
reviewed-head: 53687c5a9f4a7895055c923bdf7aeda24ea6f23f
added-range: 2624+12732
added-sha256: 7b5fce7030f147c6782537b16cc4a2a2ff8b7d980d629d368c62da78b05a1ce7
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
