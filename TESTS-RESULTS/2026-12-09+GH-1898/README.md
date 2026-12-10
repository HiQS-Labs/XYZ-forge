# Verification Evidence — GH-1898 (`merge-cleanup`: Slow Path AI Recipe Mode)

- **Issue:** `HiQS-Labs/XYZ-forge#1898`
- **Plan:** `PROJECT/2-WORKING/GH-1898-MERGE-CLEANUP-SLOW-PATH-AI.md`
- **Branch:** `feat/XYZ-forge-gh1898-merge-cleanup-slow-path-ai-2026-12-09`
- **Primary Target:** `skills/2-daily/merge-cleanup/SKILL.md` (caller-owned doc addition; zero changes to `scripts/merge_cleanup.py`)
- **Latest Verified Commits (Option A — Universal Fail-Closed Human Handoff):**
  - `a70badebb1fabf9c0286a3142d809000c90a42a1` (`skills/2-daily/merge-cleanup/SKILL.md` Option A refactor — verified by full Tier-3 `validate.sh --burst` **408 / 408 PASS**)
  - `939d7e8bea8e4257ff63bf418e870f1df59f20e9` (`PROJECT/2-WORKING/GH-1898-MERGE-CLEANUP-SLOW-PATH-AI.md` Option A alignment — verified by Tier-1 doc gate GREEN, PDDA, RELEASES, parity/drive-loop, drift, and live `hold_label()` probes)
- **Disposable Gate Clone:** `/Users/noelsaw/Documents/GitHub/XYZ-forge-gh1898-merge-cleanup-slow-path-ai-2026-12-09-gate` (retired after verification)
- **Machine-Readable Log:** `TESTS-RESULTS/2026-12-09+GH-1898/provenance.jsonl`

## 1. Pre / Post Clone Identity Check (`AGENTS.md`, GH-564)

Verified identical before and after test execution across both the task clone and the disposable `-gate` clone:
- `HEAD` (full burst run): `a70badebb1fabf9c0286a3142d809000c90a42a1`; post-sync plan-doc verification: `939d7e8bea8e4257ff63bf418e870f1df59f20e9`
- `core.bare`: `false`
- `remote -v`: `origin https://github.com/HiQS-Labs/XYZ-forge.git` (fetch + push)
- `user.email`: `56978803+noelsaw1@users.noreply.github.com`

## 2. Automated Verification Matrix — Option A (`a70badebb1fa` & `939d7e8bea8e`, Disposable `-gate` Clone)

| Command / Suite | Commit | Result | Details |
|---|---|---|---|
| `bash validate.sh --burst` (full Tier-3 registry) | `a70badebb1fa` | **PASS (`rc=0`)** | **408 / 408 passed** in `7:50.59` (389 pooled suites + 16 sequential driver-lock suites + `python:test_python_layer.py` 22/22 including `test_ruff_lint` + `clone-identity-invariant` + `gamma-poison-staleness-probe`; includes `gh436-merge-cleanup.sh`, 0 skips, 0 failures). *Note:* `validate.sh --burst` itself states it is not sequential `ci-local.sh` promotion evidence (GH-509). |
| `bash validate.sh --tier 1` | `939d7e8bea8e` | **PASS (`rc=0`)** | `tier 1: documentation gate GREEN` (0 errors). |
| `python3 -m unittest -v test.gh534_phase_c_tests.TestParityGuard test.gh534_phase_c_tests.TestGh623DriveLoopDocContract` | `939d7e8bea8e` | **PASS (`rc=0`)** | **11 / 11 OK** in `1.705s`. *(Note: `slow-path-ai-recipe` is a `caller` row not added to `TestParityGuard` `REQUIRED_CAPABILITIES` per GH-831 no-new-tests doc scope.)* |
| `bash utils/pdda/pdda.sh frontmatter` | `939d7e8bea8e` | **PASS (`rc=0`)** | `errors=0 warns=0 info=0`. |
| `bash utils/pdda/pdda.sh roadmap-coverage` | `939d7e8bea8e` | **PASS (`rc=0`)** | `errors=0 warns=0 info=153`. |
| `python3 utils/py/releases_app.py check` | `939d7e8bea8e` | **PASS (`rc=0`)** | `clean (0 failures, 11 pre-existing warnings)`, generation trio `3496` consistent, receipt chain intact (3861 receipts). |
| `bash test/gh660-skill-drift.sh` | `939d7e8bea8e` | **PASS (`rc=0`)** | **7 pass, 0 fail**. |
| `ruby -ryaml` + `PyYAML` frontmatter parse | `a70badebb1fa` | **PASS (`rc=0`)** | Double-quoted `description` string: **658 chars (`<= 1,024`)**, **91 words (`<= 150`)**; GH-1690 **0** inline tags outside `## Provenance`. |
| Observed Step-1 fail-closed policy probe | `a70badebb1fa` | **PASS (`rc=0`)** | Searching `XYZ-forge` governance docs (`AGENTS.md`, `SOP.md`, `PROJECT/PDDA.md`) for a Slow Path AI Panel policy returned **0 matches** (`OBSERVED_STEP1_FAIL_CLOSED`), confirming Step 1 stops fail-closed on repos without a policy. |
| Observed `merge_cleanup.hold_label()` live probe | `939d7e8bea8e` | **PASS (`rc=0`)** | Confirmed `HOLD_LABEL_TOKENS = ('hold', 'do not merge', 'do-not-merge', 'blocked', 'wip')` and `hold_label()` detects `hold: slow-path` as well as title hold tokens (`[WIP]`, `DNM:`, `HOLD:`, `Blocked:`), returning `None` for normal PRs. |
| `git merge-tree --write-tree origin/development HEAD` | `939d7e8bea8e` | **PASS (`rc=0`)** | Clean tree OID `4baaf1ea58d1c9380e84421fc2fd14eff47675b9`. |

### Honest Disclosures (`AGENTS.md:140–141`)

- **Hosted CI behavior on this PR (`.github/workflows/ci.yml:98–103, 152, 248–252`):** Pushing to a PR branch targeting `development` runs `vendored-smoke` only. `canary-ubuntu` runs on `push` to `development` or manual `workflow_dispatch`; `boundary-macos` runs on `push` to `main`. Full local Tier-3 coverage was executed directly in the disposable `-gate` clone (`validate.sh --burst`, **408 / 408 PASS**).
- **Historical relay artifacts:**
  - `relay-system/2026-12-09/gh1898-plan.codex.md` (Codex Plan QA, originally attested `Approved` at `6598049b72ce` / `35b44d117`): its attested byte digest was invalidated when line 256 was redacted in `6213b6174` to remove a private consumer repository name. Retained strictly as historical record.
  - `relay-system/2026-12-09/gh1898-final.codex.md` (Codex Final QA Rounds 1–2 at `2700743b3`, seeded-artifact transcript): superseded by the fresh, isolated, non-seeded Option A Final QA (`relay-system/2026-12-09/gh1898-final-option-a.codex.md`, `RELAY-GH1898-FINAL-OPTION-A`) executed immediately after this `TESTS-RESULTS` commit.
- **Historical failed/timed-out attempts at `94d76f168798` (retained in `provenance.jsonl`):**
  1. `validate.sh --parallel 4` (system Python 3.9.6): `rc=3` (`ENV_FAULT`).
  2. `validate.sh --parallel 4` (venv before `ruff==0.17.6` install): `rc=3` (`ENV_FAULT`), then `rc=2` (`gate-attempt: REFUSED` before `attempt-start`).
  3. `validate.sh --parallel 4` (with attempt slot): canceled by operator status prompt after ~115/405 suites.
  4. Earlier `validate.sh --burst` at `94d76f168798`: `rc=124` (`TIMEOUT_600S` after ~320/405 suites; 1 burst-contention failure `synthetic/gh94-script-serialization.sh`, which passed standalone and passed in the `408 / 408` Option A burst).
  5. Combined `validate.sh --tier 1 && validate.sh --subsystem small --burst` at `94d76f168798`: Tier-1 passed (`rc=0`), `--subsystem small --burst` timed out (`rc=124`) after 68 pooled suites (later passed 75/75 at `6213b6174420` and 408/408 at `a70badebb1fa`).

## 3. Baseline Observation & Frontmatter Bounds Check (`LESSONS-LEARNED.md:307–310`, GH-1690)

- **Pre-edit baseline:** `grep -in 'slow-path' skills/2-daily/merge-cleanup/SKILL.md` returned `MATCHES=0` (`rc=1`).
- **Post-edit presence at `a70badebb1fa`:**
  - Frontmatter `description` (`SKILL.md:3`, double-quoted YAML scalar): parsed cleanly by both `ruby -ryaml` and `PyYAML` as `str` — **658 characters (`<= 1,024`)** and **91 words (`<= 150`)** — **PASS**.
  - Opt-in trigger (`SKILL.md:39`): explicitly requires operator invocation; never auto-entered from `"Run merge-cleanup"`.
  - Caller-owned section (`SKILL.md:59–86`): placed immediately after `### Two modes` and outside `## Drive loop` → `## Caller decision ladder`.
  - Capability table row (`SKILL.md:781`): `| slow-path-ai-recipe | 4-5 | caller | — |` (existing rows and CLI options line `:783` untouched).
  - Provenance row (`SKILL.md:931`): `| Slow Path AI recipe mode — caller-owned pre-landing review & receipt handoff | GH-1898 |`; **0** inline `GH-1898` / `#1898` tags anywhere outside `## Provenance` (GH-1690 **PASS**).

## 4. Decision-Gate Controls (Option A — `SKILL.md:59–86`)

### Negative (Red) Controls — Every Case Stops with `hold: slow-path` Intact and Zero `--execute` Call

1. **Stale head / conflicting tree / title hold / `CHANGES_REQUESTED`:** `gh pr view` (`:81`) or `git merge-tree --write-tree` (`:82`) detects `headRefOid != H`, `CONFLICTING`, standing `CHANGES_REQUESTED`, or another active hold label / title token (`hold`, `wip`, `blocked`, `dnm`) → stops with `hold: slow-path` intact. (Observed live `merge_cleanup.hold_label()` probe confirmed label + title token matching.) **PASS.**
2. **Colliding model families (including Stage 3 fixer collision):** Rules `SKILL.md:70–71,75` reject any colliding seat, enforce four distinct slots (`author/fixer`, `Stage 1 Primary`, `Stage 2 Model A`, `Stage 2 Model B`), and re-verify full author/fixer-vs-reviewer independence after Stage 3 (re-running conflicted seats or escalating to a human with `hold: slow-path` intact). **PASS.**
3. **Incomplete panel (seat timeout / unavailability):** Rules `SKILL.md:71,76` classify panel incomplete, stop with `hold: slow-path` intact, and escalate to human. **PASS.**
4. **Skipped or erroring required check / lint delta:** Rules `SKILL.md:68,76` fail closed on `conclusion: skipped`, Ruff exit `>= 2`, or invalid JSON, keeping `hold: slow-path` intact. **PASS.**
5. **Human-Mandatory Floor & missing repo policy:** Rules `SKILL.md:63,65` keep `hold: slow-path` intact (prep only on Human-Mandatory Floor; immediate fail-closed stop when no repo policy exists — observed `0` matches in `XYZ-forge` governance docs). **PASS.**

### Positive (Green) Control

6. **Eligible matched-head `PR# % 3 == 0` PR (any repository — overlay or standalone):** Complete 4-family independent review + `conclusion: success` CI + clean merge-base lint delta (`:68–75`) → posts standardized SHA-Bound Receipt at `H` (`:78`) → executes zero-write read-only checks (`gh pr view` including `reviewDecision` & `title`, `git merge-tree --write-tree`, live `closingIssuesReferences`, `:80–84`) → **leaves `hold: slow-path` intact, never invokes `--execute`, and hands off to human operator** with the exact expected `--closes <confirmed-set|none>` set (`:85–86`). **PASS.**

## 5. Complete QA & Review Round History

| Round | Reviewer / Model ID | Commit Reviewed | Verdict | Key Findings & Remediation |
|---|---|---|---|---|
| Plan QA R1–R4 | Codex CLI (`relay-drive.sh`, `RELAY-GH1898-PLAN`) | `6598049b72ce` / `35b44d117` | `Approved` *(historical; digest later shifted by `:256` redaction)* | Established caller-owned doc-only boundary, freshness invariant, pre-hold checks, and GH-831 non-test scope. |
| Final QA R1 | Codex CLI (`relay-drive.sh`, `RELAY-GH1898-FINAL`) | `a06b1c10d` | `FAIL_HANDBACK` | `F1` unquoted colon-space in YAML frontmatter `description`; `F2` missing `--closes <confirmed-set|none>`. Fixed in `7104aeb9d6f7`. |
| Final QA R2 | Codex CLI (`relay-drive.sh`, `RELAY-GH1898-FINAL`, seeded artifact) | `2700743b3` | `PASS / Approved` *(superseded)* | Verified F1/F2 fixes; later superseded by Cycle 1–2 remediations and Option A. |
| Automated PR Review | `coderabbitai[bot]` | `35f74c04b` | 7 comments (2 Major, 5 Minor) | Stage 3 fixer-vs-reviewer independence recheck, `--integration-branch`, `releases.sql` `raw_text` `🚧`, `provenance.jsonl` entries, honest CI note, plan `--closes`. Fixed in `6213b6174` + `4908010a1`. |
| Slow Path Self-Lens Cycle 1 — Stage 1 Primary | `claude-opus-5-5` (`claudeAgent`) | `35f74c04b` | `REQUEST_CHANGES` | `H1` `STANDALONE_OVERLAY_MARKERS` mismatch, `H2` false hosted-CI claim, `M1` dry-run `Pinned for --execute`, `M2` `--integration-branch`, `M3` private consumer repo name. Fixed in `6213b6174` + `4908010a1` + `#1898` body edit. |
| Slow Path Self-Lens Cycle 2 — Stage 1 Primary | `claude-opus-5-5` (`claudeAgent`) | `4908010a1` | `APPROVE` | Verified all 6 Cycle 1 findings fixed; noted non-blocking `N1` Plan QA digest disclosure & `N2` Issue `#1898` comment CI claim. |
| Slow Path Self-Lens Cycle 2 — Stage 2 Model A (Focused) | `gpt-6.2-sol` (`codex`) | `4908010a1` | `BLOCKING_FINDINGS` | Late human `CHANGES_REQUESTED` reaches `gh pr merge` (`merge_cleanup.py:697–698,2472–2477` omits `reviewDecision`), PR-introduced overlay marker bypass, stale QA attestations, historical commit ref disclosure. Escalated → Operator chose Option A. |
| Slow Path Self-Lens Cycle 2 — Stage 2 Model B (Blind) | `kimi-code/k3.1-pro` (`acpRegistry_kimi_code`) | `4908010a1` | `BLOCKING_FINDINGS` | Late human `CHANGES_REQUESTED` veto gap, non-interruption-safe hold removal window, incomplete local Tier-3 gate, stale Final QA, `4908010a1` provenance entry, `:66` vs `:93` override wording, narrative controls, `TestParityGuard` note. Resolved via Option A (`a70badebb` + `939d7e8be` + full `408/408` Tier-3 burst + fresh isolated Final QA). |
| Option A Final QA | Codex CLI (`relay-drive.sh`, `RELAY-GH1898-FINAL-OPTION-A`, isolated non-seeded) | *executed immediately after this `TESTS-RESULTS` commit* | *recorded in `relay-system/2026-12-09/gh1898-final-option-a.codex.md` & PR #1900* | Fresh isolated non-seeded review of complete Option A tree. |
