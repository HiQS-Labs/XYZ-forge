# Verification Evidence — GH-1898 (`merge-cleanup`: Slow Path AI Recipe Mode)

- **Issue:** `HiQS-Labs/XYZ-forge#1898`
- **Plan:** `PROJECT/2-WORKING/GH-1898-MERGE-CLEANUP-SLOW-PATH-AI.md`
- **Branch:** `feat/XYZ-forge-gh1898-merge-cleanup-slow-path-ai-2026-12-09`
- **Primary Target:** `skills/2-daily/merge-cleanup/SKILL.md` (caller-owned doc addition; zero changes to `scripts/merge_cleanup.py`)
- **Latest Verified Code/Doc Commit:** `6213b6174420b3126d90c145eadea2a917479720` (remediating Stage 1 self-lens + CodeRabbit findings)
- **Disposable Gate Clone:** `/Users/noelsaw/Documents/GitHub/XYZ-forge-gh1898-merge-cleanup-slow-path-ai-2026-12-09-gate`
- **Machine-Readable Log:** `TESTS-RESULTS/2026-12-09+GH-1898/provenance.jsonl`

## 1. Pre / Post Clone Identity Check (`AGENTS.md`, GH-564)

Verified identical before and after test execution at `6213b6174420b3126d90c145eadea2a917479720` on both the task clone and the fresh disposable `-gate` clone:
- `HEAD`: `6213b6174420b3126d90c145eadea2a917479720`
- `core.bare`: `false`
- `remote -v`: `origin https://github.com/HiQS-Labs/XYZ-forge.git` (fetch + push)
- `user.email`: `56978803+noelsaw1@users.noreply.github.com`

## 2. Automated Verification Matrix at `6213b6174420` (Disposable `-gate` Clone)

| Command / Suite | Result | Details |
|---|---|---|
| `bash test/gh436-merge-cleanup.sh` | **PASS (`rc=0`)** | **278 / 278 tests OK** in `314.286s`, including `TestParityGuard` and `TestGh623DriveLoopDocContract`. |
| `python3 -m unittest -v test.gh534_phase_c_tests.TestParityGuard test.gh534_phase_c_tests.TestGh623DriveLoopDocContract` | **PASS (`rc=0`)** | **11 / 11 OK** in `1.651s`. |
| `bash validate.sh --tier 1` | **PASS (`rc=0`)** | `tier 1: documentation gate GREEN` (0 errors). |
| `bash validate.sh --subsystem small --burst` | **PASS (`rc=0`)** | **75 / 75 passed** uninterrupted (72 `small` suites + `tier2:pdda` + `pytest test/test_python_layer.py` 22/22 including `test_ruff_lint` + `clone-identity-invariant` clean; 0 reruns). |
| `bash test/gh660-skill-drift.sh` | **PASS (`rc=0`)** | **7 pass, 0 fail** (canonical vs vendored skill-drift guard). |
| `bash utils/pdda/pdda.sh frontmatter` | **PASS (`rc=0`)** | `errors=0 warns=0 info=0`. |
| `bash utils/pdda/pdda.sh roadmap-coverage` | **PASS (`rc=0`)** | `errors=0 warns=0 info=153`. |
| `python3 utils/py/releases_app.py check` | **PASS (`rc=0`)** | `clean (0 failures, 11 pre-existing warnings)`, generation trio `3496` consistent, receipt chain intact (3861 receipts), `GH-1898` `raw_text` marker `🚧` matches `status_marker`. |
| Live Python probes against `merge_cleanup.py` | **PASS (`rc=0`)** | Verified exact 6-tuple `STANDALONE_OVERLAY_MARKERS`, `standalone_overlay_found()` returning `['releases.sql', '.xyz/utils/py/releases_app.py']` on an overlay consumer layout (and `[]` on an empty standalone layout), and `pin_selection()` warning + returning `True` while `verify_selection()` refuses (`None`) on a stale inline pin. |
| `ruby -ryaml` + `PyYAML` frontmatter parse | **PASS (`rc=0`)** | Double-quoted `description` string: **658 chars (`<= 1,024`)**, **91 words (`<= 150`)**. |
| `git merge-tree --write-tree origin/development HEAD` | **PASS (`rc=0`)** | Clean tree OID `03afc4b6b434061b0746d5c85e4fa3818dffc755`. |

### Honest Disclosure — Incomplete Full Local Tier-3 Gate & Historical Failed/Timed-Out Attempts (`AGENTS.md:140–141`)

- **Full local Tier-3 gate (`validate.sh` 405 suites) remains incomplete locally:** `utils/ci-route.sh` classifies `skills/2-daily/merge-cleanup/SKILL.md` as `tier=3` (`kernel/gate surface`), and the full 405-suite local `validate.sh --burst` run hit the harness's hard 600s per-command ceiling after ~320/405 suites (`rc=124`).
- **Hosted CI behavior on this PR (`.github/workflows/ci.yml:98–103, 152, 248–252`):** Pushing to a PR branch targeting `development` runs `vendored-smoke` only — **not** the full 405-suite registry. `boundary-macos` runs only on `push` to `main`, and `canary-ubuntu` (advisory Linux portability, skipping 2 suites) runs only on `push` to `development` or manual `workflow_dispatch`. Pushing this PR does **not** complete the missing local Tier-3 run; post-merge `development` push / `workflow_dispatch` / `main` promotion checks are separate.
- **Historical failed/timed-out attempts at `94d76f168798` (retained in `provenance.jsonl`):**
  1. `validate.sh --parallel 4` (system Python 3.9.6): `rc=3` (`ENV_FAULT`).
  2. `validate.sh --parallel 4` (venv before `ruff==0.17.6` install): `rc=3` (`ENV_FAULT`), then `rc=2` (`gate-attempt: REFUSED` before `attempt-start`).
  3. `validate.sh --parallel 4` (with attempt slot): canceled by operator status prompt after ~115/405 suites.
  4. `validate.sh --burst` (full 405-suite registry): `rc=124` (`TIMEOUT_600S` after ~320/405 suites; 1 burst-contention failure `synthetic/gh94-script-serialization.sh`, which subsequently passed standalone).
  5. Combined `validate.sh --tier 1 && validate.sh --subsystem small --burst`: Tier-1 passed (`rc=0`), then `--subsystem small --burst` timed out (`rc=124`) after 68 pooled suites (with 1 failure `gh306-registry-bidirectional.sh` from 3 orphan scratch files left by the killed full burst). Both were subsequently re-run cleanly and passed uninterrupted at `6213b6174420` (**Tier 1 GREEN** and **75 / 75 PASS**).

## 3. Baseline Observation & Frontmatter Bounds Check (`LESSONS-LEARNED.md:307–310`, GH-1690)

- **Pre-edit baseline:** `grep -in 'slow-path' skills/2-daily/merge-cleanup/SKILL.md` returned `MATCHES=0` (`rc=1`).
- **Post-edit presence at `6213b6174420`:**
  - Frontmatter `description` (`skills/2-daily/merge-cleanup/SKILL.md:3`, double-quoted YAML scalar): parsed cleanly by both `ruby -ryaml` and `PyYAML` as `str` — **658 characters (`<= 1,024`)** and **91 words (`<= 150`)** — **PASS**.
  - Opt-in trigger (`SKILL.md:39`): explicitly requires operator invocation; never auto-entered from `"Run merge-cleanup"`.
  - Caller-owned section (`SKILL.md:59–94`): placed immediately after `### Two modes` and outside `## Drive loop` → `## Caller decision ladder`.
  - Capability table row (`SKILL.md:789`): `| slow-path-ai-recipe | 4-5 | caller | — |` (existing rows and CLI options line `:791` untouched).
  - Provenance row (`SKILL.md:939`): `| Slow Path AI recipe mode — caller-owned pre-landing review & hold clearing | GH-1898 |`; **0** inline `GH-1898` / `#1898` tags anywhere outside `## Provenance` (GH-1690 **PASS**).

## 4. Manual Decision-Gate Controls (Red / Green Walkthroughs at `6213b6174420` against `SKILL.md:59–94`)

### Negative (Red) Controls — Every Case Must STOP and Retain/Restore `hold: slow-path`

1. **Overlay fail-closed boundary, pre-hold readiness / `--closes` gate, & standalone stale-head boundary (`F1`/`F5`):**
   - *(1a) Forge-overlay / ledger-overlay repo (any 1+ of `STANDALONE_OVERLAY_MARKERS` present, e.g., `releases.sql` + `.xyz/utils/py/releases_app.py` with no root `utils/py/wave_reconcile.py`):* Input = eligible AI-routed PR `#42` at `H1` with complete receipt. Rules `SKILL.md:84,87` classify the repo as overlay **before** touching `hold: slow-path` → **posts receipt at `H1`, leaves `hold: slow-path` intact, refuses `--execute`, and hands off to human landing**. **PASS.**
   - *(1b) Held PR fails pre-hold readiness, `--closes`, or `--standalone` probe:* Input = held PR at `H1` where `gh pr view` returns `headRefOid == H2 != H1` or `mergeable == CONFLICTING`, `git merge-tree --write-tree origin/<base> H1` exits non-zero, explicit operator `--closes <confirmed-set|none>` confirmation is missing/mismatched, or the pre-hold `--standalone` dry-run probe emits `REFUSING --standalone` / exits non-zero. Rules `SKILL.md:79–85` fire → **STOPS before hold removal with `hold: slow-path` intact**. **PASS.**
   - *(1c) Standalone post-hold dry-run failure / stale inline pin or `--execute` non-merge return (`H1 -> H2`):* Input = standalone dry run `merge_cleanup.py --standalone --primary "$PRIMARY" --integration-branch <base> --prs N@H1 --closes <confirmed-set|none>` emits `inline pin(s) no longer match`, prints `Pinned for --execute: --prs N@H2` (`H2 != H1`), fails to emit `[DRY RUN] Would merge PR #N`, or exits non-zero; OR `--execute` returns without merging (exit 2, exit 3, conflict handoff, or external push `H2`). Rules `SKILL.md:90,92` fire → **immediately restores `hold: slow-path` (while open), suspends ordinary drive-loop re-pin/continuation, and requires renewed Stage 3 (or Stage 1+2) + CI + lint delta + fresh receipt at `H2`** (and never re-lands if local-merge rung reports unknown/published-mismatch state). **PASS.**
2. **Colliding model families (including Stage 3 fixer collision):**
   - Input A = PR authored by Gemini and Stage 2 tries default Gemini + Kimi without substitution (or both Stage 1 primary families edited the PR).
   - Input B = Stage 2 consult reviewer family later acts as Stage 3 fixer on a named finding.
   - Rules `SKILL.md:70–71,75` fire → rejects colliding seat, requires four distinct slots (`author/fixer`, `Stage 1 Primary`, `Stage 2 Model A`, `Stage 2 Model B`), and re-verifies full author/fixer-vs-reviewer independence after Stage 3 (re-running conflicted seats or escalating to a human with `hold: slow-path` intact if four distinct families cannot be maintained). **PASS.**
3. **Incomplete panel (seat timeout / unavailability):**
   - Input = Stage 2 Model B (Blind) times out or is unavailable.
   - Rules `SKILL.md:71,76` fire → classifies panel **incomplete**, **STOPS with `hold: slow-path` intact, and escalates to human**. **PASS.**
4. **Skipped or erroring required check / lint delta:**
   - Input = required CI job returns `conclusion: skipped` (not `success`), or merge-base Ruff delta exits `>= 2` / outputs invalid JSON.
   - Rules `SKILL.md:68,76` fire → fails closed, **STOPS with `hold: slow-path` intact, refuses receipt and landing, and escalates**. **PASS.**
5. **Human-Mandatory Floor & missing repo policy:**
   - Input A = PR touches `.github/` or `SOP.md` or carries standing human `CHANGES_REQUESTED`. Rules `SKILL.md:65,93` fire → prep only if requested; **never clears `hold: slow-path`, never lands without required human approval(s)**.
   - Input B = target repository has no Slow Path AI Panel policy in `SOP.md` / governance docs. Rule `SKILL.md:63` fires → **STOPS fail-closed and reports absence** without inventing rules. **PASS.**

### Positive (Green) Control

6. **Eligible matched-head `PR# % 3 == 0` L2 PR on a `--standalone` repo (zero overlay markers, with Stage 2 substitution):**
   - Input = L2 Slow Path PR `#102` (`102 % 3 == 0`, targeting `main`) on a `--standalone` repo (zero `STANDALONE_OVERLAY_MARKERS`, repo `SOP.md` + `docs/qa/slow-path-panel-models.md` active), authored by Gemini (`H1`), outside Human-Mandatory Floor, `Critical:` + `hold: slow-path`, required CI `conclusion: success` at `H1`, clean merge-base Ruff `F`-rule delta (`rc=0`).
   - Walkthrough against `SKILL.md:63–92`:
     1. Policy loaded (`:63`), routed to Eligible AI Panel (`:67`), baseline CI + merge-base lint delta verified at `H1` (`:68`).
     2. Stage 1 Clean-Room Primary (Claude) approves with re-verified eligibility, executed probes, and Focus List (`:70`).
     3. Stage 2 substitutes unused Primary family (OpenAI/GPT) for conflicted Gemini seat → Model A (OpenAI/GPT, Focused, Primary verdict withheld) + Model B (Kimi, Blind) — 4 distinct family slots `{Gemini, Claude, OpenAI/GPT, Kimi}` (`:71–74`).
     4. SHA-Bound Receipt posted at `H1` (`:78`).
     5. While `hold: slow-path` is intact: (1) `gh pr view` confirms `headRefOid == H1`, `baseRefName == main`, `mergeable == MERGEABLE`, `isDraft == false`, no other hold; (2) `git merge-tree --write-tree origin/main H1` exits `0` with nonempty tree OID; (3) explicit operator `--closes <confirmed-set|none>` confirmation matches live `closingIssuesReferences`; (4) zero `STANDALONE_OVERLAY_MARKERS` confirmed and held-PR dry-run probe `merge_cleanup.py --standalone --primary "$PRIMARY" --integration-branch main --prs 102@H1 --closes <confirmed-set|none>` exits `0` with zero `REFUSING --standalone`, `Pinned for --execute: --prs 102@<H1>`, and `carries hold label 'hold: slow-path' — skipped (#444)` (`:80–85`).
     6. Standalone mode confirmed (`:88`), clears `hold: slow-path` recording receipt URL (`:89`), runs single-PR `merge_cleanup.py --standalone --primary "$PRIMARY" --integration-branch main --prs 102@H1 --closes <confirmed-set|none>` verifying exit `0`, `Pinned for --execute: --prs 102@<H1>` with zero stale-pin warning, and nonempty `[DRY RUN] Would merge PR #102` (`:90`), and hands off to single-PR `merge_cleanup.py --standalone --primary "$PRIMARY" --integration-branch main --prs 102@H1 --closes <confirmed-set|none> --execute` (`:91`). **PASS.**
