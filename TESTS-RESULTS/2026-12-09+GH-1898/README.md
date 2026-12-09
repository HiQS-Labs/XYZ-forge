# Verification Evidence · GH-1898 (`merge-cleanup` Slow Path AI Recipe Mode)

- **Tracking issue:** `HiQS-Labs/XYZ-forge#1898`
- **Branch:** `feat/XYZ-forge-gh1898-merge-cleanup-slow-path-ai-2026-12-09`
- **Implementation commit verified:** `7104aeb9d6f7c2656110947507e9f08d4efb5ac1` (Round 1 Final QA fix over `94d76f16879801ed58e960914ff50eda3567358d`)
- **Base commit:** `origin/development@76d07bbd1cedd92ce2bbff0966c16934e579a562`
- **Plan QA receipt:** `relay-system/2026-12-09/gh1898-plan.codex.md` — **Attested `STATUS: Approved`** by `codex` (Round 4 restricted final verification, allowance 1/1, record `.git/relay-attest/RELAY-GH1898-PLAN.json`)
- **Changelog write mode (`CHANGELOG_WRITES`):** `.pdda-mode` has no `CHANGELOG_WRITES` entry and env `CHANGELOG_WRITES` is unset (effective `off` per `PROJECT/PDDA.md:1064–1068`) — **zero** PR-branch edits to `CHANGELOG.md`.
- **No new tests (GH-831):** Zero new test files, runners, or `validate.sh` registry entries added.

## 1. Pre/Post Clone Identity Checks (GH-564)

All automated suites ran in the separate disposable full clone `/Users/noelsaw/Documents/GitHub/XYZ-forge-gh1898-merge-cleanup-slow-path-ai-2026-12-09-gate` (canonical `origin` `https://github.com/HiQS-Labs/XYZ-forge.git`), leaving the task clone and primary checkout untouched.

| Checkout | Pre-run HEAD | Post-run HEAD | `core.bare` | `origin` | `user.email` |
|---|---|---|---|---|---|
| Task clone (`...-2026-12-09`) | `94d76f16879801ed58e960914ff50eda3567358d` | `94d76f16879801ed58e960914ff50eda3567358d` | `false` | `https://github.com/HiQS-Labs/XYZ-forge.git` | `56978803+noelsaw1@users.noreply.github.com` |
| Gate clone (`...-2026-12-09-gate`) | `94d76f16879801ed58e960914ff50eda3567358d` | `94d76f16879801ed58e960914ff50eda3567358d` | `false` | `https://github.com/HiQS-Labs/XYZ-forge.git` | `56978803+noelsaw1@users.noreply.github.com` |

## 2. Automated Verification Runs (Disposable `-gate` Clone at `94d76f168`)

| Check | Outcome | Details |
|---|---|---|
| `bash test/gh436-merge-cleanup.sh` | **PASS (`rc=0`)** | **278 / 278 tests passed** in 499.9s — proves `TestParityGuard` (all required capability rows, owners, tests, CLI options line at `SKILL.md:789`, AST calls) and `TestGh623DriveLoopDocContract` (load-bearing drive-loop phrases) remain intact. |
| `bash utils/pdda/pdda.sh frontmatter` | **PASS (`rc=0`)** | `errors=0 warns=0 info=0`. |
| `bash utils/pdda/pdda.sh roadmap-coverage` | **PASS (`rc=0`)** | `errors=0 warns=0 info=153`. |
| `python3 utils/py/releases_app.py check` | **PASS (`rc=0`)** | `clean (0 failures, 11 pre-existing warnings)`, generation trio `3495` consistent, receipt chain intact (3860 receipts). |
| `bash validate.sh --tier 1` | **PASS (`rc=0`)** | Full PDDA docs gate: `no errors` (123 pre-existing warnings). |
| `bash validate.sh --subsystem small --burst` + 4 sequential suites (GH-831 docs/ledger/skill qualifying set) | **PASS (72 / 72)** | 67/68 pooled suites passed inside the combined run; the 1 failure (`gh306-registry-bidirectional.sh`) was caused by 3 orphan scratch files (`_gh15-swallower-35706.sh`, `_gh15-victim-35706.sh`, `_gh528-probe-35706.sh`) left in `-gate` when an earlier `validate.sh --burst` hit the harness's 600s per-command kill timeout before its `trap` ran. After removing those 3 orphan files, `gh306-registry-bidirectional.sh` passed **10 pass, 0 fail (`rc=0`)**, and the remaining sequential suites all passed standalone: `gh549-work-events.sh` (125/125), `pdda-install-startup-docs.sh` (40/40), `pdda-repo-contract.sh` (`rc=0`). |
| `bash test/gh660-skill-drift.sh` | **PASS (`rc=0`)** | Canonical vs vendored skill-drift guard passed. |
| `bash test/synthetic/gh94-script-serialization.sh` | **PASS (`rc=0`)** | Failed once (`rc=1`) under 8-wide `--burst` contention during the timed-out full run; passed cleanly standalone (`PASS: gh94-script-serialization`). |
| `git merge-tree --write-tree origin/development HEAD` | **PASS (`rc=0`)** | Live read-only mergeability probe emitted clean tree OID `c31ad5b159859a9ead86f984bb52619d631aa85b`. |

### Honest Failed / Timed-Out Local Attempts (Retained per `AGENTS.md:140–141`)
1. `validate.sh --parallel 4` (first attempt without venv): `rc=3` (`ENVIRONMENT FAULT` on system Python 3.9.6).
2. `validate.sh --parallel 4` (second attempt with `~/.cache/xyz-forge-test-venv` before installing `ruff==0.17.6`): `rc=3` (`missing modules: ruff`), then `rc=2` (`gate-attempt: REFUSED` until `gate_receipt.py attempt-start` reserved slot `e601b2359ecf4aa7b15cc447f4619269`).
3. `validate.sh --parallel 4` (third attempt with venv + attempt slot): canceled by user `"Status?"` prompt after ~115/405 suites (all `rc=0`).
4. `validate.sh --burst` (full 405-suite registry): hit the Antigravity harness's hard 600s per-command ceiling after ~320/405 suites (1 burst-contention failure `synthetic/gh94-script-serialization.sh`, which subsequently passed standalone). Hosted GitHub Actions CI runs the complete unbounded PR matrix on push.

## 3. Baseline Observation & Frontmatter Bounds Check (`LESSONS-LEARNED.md:307–310`, GH-1690)

- **Pre-edit baseline:** `grep -in 'slow-path' skills/2-daily/merge-cleanup/SKILL.md` returned `MATCHES=0` (exit 1).
- **Post-edit presence:**
  - Frontmatter `description` (`skills/2-daily/merge-cleanup/SKILL.md:3`, double-quoted YAML scalar): parsed cleanly by both `ruby -ryaml` (`YAML.safe_load`) and `PyYAML` (`yaml.safe_load`) as `str` — **658 characters** (limit `<= 1,024`) and **91 words** (limit `<= 150`) — **PASS** (fixes Final QA Round 1 `F1`).
  - Opt-in trigger (`SKILL.md:39`): explicitly requires operator invocation; never auto-entered from `"Run merge-cleanup"`.
  - New caller-owned section (`SKILL.md:59–92`): placed immediately after `### Two modes` and outside `## Drive loop` → `## Caller decision ladder`.
  - Capability table row (`SKILL.md:787`): `| slow-path-ai-recipe | 4-5 | caller | — |` (existing rows and CLI options line `:789` untouched).
  - Provenance row (`SKILL.md:937`): `| Slow Path AI recipe mode — caller-owned pre-landing review & hold clearing | GH-1898 |`; **0** inline `GH-1898` / `#1898` tags anywhere outside `## Provenance` (GH-1690 **PASS**).

## 4. Manual Decision-Gate Controls (Red / Green Walkthroughs against `SKILL.md:59–92`)

### Negative (Red) Controls — Every Case Must STOP and Retain/Restore `hold: slow-path`

1. **Forge-overlay fail-closed boundary, pre-hold conflict & standalone stale-head boundary (`F1`/`F5`):**
   - *(1a) Forge-overlay repo (`PROJECT/` + `utils/py/wave_reconcile.py` present, `--standalone` refused):* Input = eligible AI-routed PR `#42` at `H1` with complete receipt. Rule `SKILL.md:85` fires → **posts receipt at `H1`, leaves `hold: slow-path` intact, refuses `--execute`, and hands off to human landing** (eliminates in-process B1 `H1 -> H2` unreviewed landing). **PASS.**
   - *(1b) Held PR fails pre-hold read-only readiness or `--closes` confirmation:* Input = held PR at `H1` where `gh pr view` returns `headRefOid == H2 != H1` or `mergeable == CONFLICTING`, `git merge-tree --write-tree origin/<base> H1` exits non-zero, or explicit operator `--closes <confirmed-set|none>` confirmation is missing/mismatched. Rules `SKILL.md:79–84` fire → **STOPS before hold removal with `hold: slow-path` intact**, requiring resolution / renewed verification + fresh receipt at `H2`. **PASS.**
   - *(1c) Standalone post-hold dry-run failure or `--execute` handoff / external push (`H1 -> H2`):* Input = standalone dry run `merge_cleanup.py --standalone --primary "$PRIMARY" --prs N@H1` fails to emit `[DRY RUN] Would merge PR #N`, or `--execute` exits 3 / hands off / head moves to `H2`. Rules `SKILL.md:88,90` fire → **immediately restores `hold: slow-path`, suspends ordinary drive-loop re-pin/continuation, and requires renewed Stage 3 (or Stage 1+2) + CI + lint delta + fresh receipt at `H2`**. **PASS.**
2. **Colliding model families:**
   - Input = PR authored by Gemini and Stage 2 tries default Gemini + Kimi without substitution; or both Stage 1 primary families (Claude & OpenAI/GPT) edited the PR.
   - Rules `SKILL.md:70–71` fire → rejects colliding seat and requires substituting the unused Stage 1 primary family only if all 4 seats stay distinct; if both primary families edited the PR or 4 distinct families cannot be formed, **STOPS with `hold: slow-path` intact and escalates to human**. **PASS.**
3. **Incomplete panel (seat timeout / unavailability):**
   - Input = Stage 2 Model B (Blind) times out or is unavailable.
   - Rules `SKILL.md:71,76` fire → classifies panel **incomplete**, **STOPS with `hold: slow-path` intact, and escalates to human**. **PASS.**
4. **Skipped or erroring required check / lint delta:**
   - Input = required CI job (`pytest db full`) returns `conclusion: skipped` (not `success`), or merge-base Ruff delta exits `>= 2` / outputs invalid JSON.
   - Rules `SKILL.md:68,76` fire → fails closed, **STOPS with `hold: slow-path` intact, refuses receipt and landing, and escalates**. **PASS.**
5. **Human-Mandatory Floor & missing repo policy:**
   - Input A = PR touches `.github/` or `SOP.md` or carries standing human `CHANGES_REQUESTED`. Rule `SKILL.md:65,91` fires → prep only if requested; **never clears `hold: slow-path`, never lands without required human approval(s)**.
   - Input B = target repository has no Slow Path AI Panel policy in `SOP.md` / governance docs. Rule `SKILL.md:63` fires → **STOPS fail-closed and reports absence** without inventing rules. **PASS.**

### Positive (Green) Control

6. **Eligible matched-head `PR# % 3 == 0` L2 PR on a `--standalone` repo (with Stage 2 substitution):**
   - Input = L2 Slow Path PR `#1524` (`1524 % 3 == 0`) on a `--standalone` repo (no Forge overlay files, repo `SOP.md` + `docs/qa/slow-path-panel-models.md` active), authored by Gemini (`H1`), outside Human-Mandatory Floor, `Critical:` + `hold: slow-path`, `pytest db full` `conclusion: success` at `H1`, clean merge-base Ruff `F`-rule delta (`rc=0`).
   - Walkthrough against `SKILL.md:63–90`:
     1. Policy loaded (`:63`), routed to Eligible AI Panel (`:67`), baseline CI + merge-base lint delta verified at `H1` (`:68`).
     2. Stage 1 Clean-Room Primary (Claude) approves with re-verified eligibility, executed probes, and Focus List (`:70`).
     3. Stage 2 substitutes unused Primary family (OpenAI/GPT) for conflicted Gemini seat → Model A (OpenAI/GPT, Focused, Primary verdict withheld) + Model B (Kimi, Blind) — 4 distinct families `{Gemini, Claude, OpenAI/GPT, Kimi}` (`:71–74`).
     4. SHA-Bound Receipt posted at `H1` (`:78`).
     5. While `hold: slow-path` is intact, read-only `gh pr view` confirms `headRefOid == H1`, `mergeable == MERGEABLE`, `isDraft == false`, no other hold; `git merge-tree --write-tree origin/<base> H1` exits `0` with nonempty tree OID (`:80–84`; verified live on `origin/development..HEAD` → `c31ad5b159859a9ead86f984bb52619d631aa85b`); and explicit operator `--closes <confirmed-set|none>` confirmation matches live `closingIssuesReferences` (never inferred from PR links).
     6. Standalone mode confirmed (`:87`), clears `hold: slow-path` recording receipt URL (`:88`), runs single-PR `merge_cleanup.py --standalone --primary "$PRIMARY" --prs 1524@H1 --closes <confirmed-set|none>` verifying nonempty `[DRY RUN] Would merge PR #1524` (`:89`), and hands off to single-PR `merge_cleanup.py --standalone --primary "$PRIMARY" --prs 1524@H1 --closes <confirmed-set|none> --execute` (`:90`). **PASS.**

## 5. Post-Final-QA-Round-1 Fix Verification (`7104aeb9d6f7`, Disposable `-gate` Clone)

- **YAML Frontmatter (`F1`):**
  - `ruby -ryaml -e 's=File.read(ARGV[0]).split("---",3)[1]; d=YAML.safe_load(s); ...'` → `valid YAML (ruby): chars=658 words=91` (`rc=0`).
  - `$HOME/.cache/xyz-forge-test-venv/bin/python3 -c 'import yaml; ...'` → `valid YAML (PyYAML): chars=658 words=91` (`rc=0`).
- **Contract & Governance Regression Re-Check on `7104aeb9d6f7` (`-gate` clone):**
  - `python3 -m unittest -v test.gh534_phase_c_tests.TestParityGuard test.gh534_phase_c_tests.TestGh623DriveLoopDocContract` → **11 / 11 OK** in 13.19s (`rc=0`).
  - `bash utils/pdda/pdda.sh frontmatter` → `errors=0 warns=0 info=0` (`rc=0`).
  - `bash utils/pdda/pdda.sh roadmap-coverage` → `errors=0 warns=0 info=153` (`rc=0`).
  - `python3 utils/py/releases_app.py check` → `clean (0 failures, 11 warnings)` (`rc=0`).
  - `bash test/gh660-skill-drift.sh` → **7 pass, 0 fail** (`rc=0`).
  - GH-1690 inline tag check → **PASS** (zero `GH-1898`/`#1898` tags outside `## Provenance`).
