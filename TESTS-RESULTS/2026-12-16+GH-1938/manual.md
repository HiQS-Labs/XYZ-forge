# GH-1938 Manual Verification & Red-Control Evidence

- **Issue:** #1938 (`PROJECT/2-WORKING/GH-1938-SUPER-REVIEW-MODE.md`)
- **Implementation commit verified:** `058d2b23342167d87051ab6263681cb35b5cc085`
- **Date (UTC):** 2026-12-16
- **Test non-scope (GH-831):** Zero new test files or registry entries added (`AGENTS.md` *No new tests*).
- **Honest scope limitation:** All M1–M5 checks below are **semantic reader / tabletop contract checks** plus deterministic temporary Python contract/mutant checks run over the edited Markdown skill files. No live external 4-family LLM panel was dispatched during doc-only verification; live multi-model execution remains an operational property of the configured device profiles (`~/.xyz/device_config.json`) and target-repo model tables.

---

## 1. Existing Suites & Governance Checks

| Check | Command | Exit | Result | Log |
|---|---|:---:|---|---|
| `review-code-xyz` / `review-pr-xyz` skill contract | `bash test/gh778-review-code-skill.sh` | 0 | 44 pass, 0 fail | `gh778-review-code-skill.log` |
| `status` / Lane E / `ARCHITECTURE.md` count | `bash test/gh798-status-skill.sh` | 0 | 21 pass, 0 fail | `gh798-status-skill.log` |
| Cross-skill & script path integrity | `bash test/path-integrity.sh` | 0 | 3 pass, 0 fail (413 skill links) | `path-integrity.log` |
| Inventory ratchet | `bash test/gh777-inventory-ratchet.sh` | 0 | PASS | `gh777-inventory-ratchet.log` |
| Frozen Bash twin guard | `bash test/gh308-frozen-twin-guard.sh --base origin/development --allow-exceptions` | 0 | PASS | `gh308-frozen-twin-guard.log` |
| Security scan | `TMPDIR=/tmp bash test/security-scan.sh` | 0 | PASS | `security-scan.log` |
| `merge-cleanup` driver & Slow Path receipt suite | `bash test/gh436-merge-cleanup.sh` | 0 | Ran 286 tests in 402.761s — OK (run on identical pre-commit tree of `058d2b23342167d87051ab6263681cb35b5cc085`; `scripts/merge_cleanup.py` untouched) | recorded here + `provenance.jsonl` |
| Releases ledger check | `python3 utils/py/releases_app.py check` | 0 | 0 failures (gen 3603) | `releases-check.log` |
| PDDA doc checks | `bash utils/pdda/pdda.sh run` | 0 | 0 errors | `pdda.log` |
| CI route classification | `git diff --name-only origin/development..HEAD \| bash utils/ci-route.sh pull_request` | 0 | `full_required=true`, `route=full`, `tier=3` (protected Markdown: `skills/2-daily/merge-cleanup/SKILL.md`) | `ci-route.log` |

---

## 2. Frontmatter Description Length Check (`< 1024` chars)

Observed output (`contract-and-mutants.log`):
- `skills/2-daily/review-code-xyz/SKILL.md`: **487 chars** (67 words) — PASS
- `skills/2-daily/review-pr-xyz/SKILL.md`: **633 chars** (98 words) — PASS
- `skills/2-daily/merge-cleanup/SKILL.md`: **658 chars** (91 words) — PASS

---

## 3. Manual Verification Matrix (M1–M5, Tabletop / Semantic Contract Checks)

| Case | Supplied Input | Invocation / Prompt | Expected Decision & Observed Skill Citations | Result |
|---|---|---|---|:---:|
| **M1 (Main — Policy-backed Eligible PR)** | Repo with Slow Path policy (`SOP.md` + model-pin table); PR `#42` at 40-hex head `H` with `hold: slow-path`, required CI `conclusion: success`, clean lint delta, eligible route, 4 distinct families. | `review-pr-xyz 42 --super` → canonical `review-code-xyz --super` → `merge-cleanup` Slow Path handoff | Phase 0–1 claim validation runs first (`review-pr-xyz/SKILL.md:277-279`); policy + baseline + eligibility re-derivation pass (`review-pr-xyz/SKILL.md:281-315`); delegates Stages 1–2 to canonical `review-code-xyz/SKILL.md:512-581` (4 distinct families, Model A Focused w/ verdict withheld, Model B Blind w/o Focus List or verdict, hard evidence citations); strictly report-only (`review-pr-xyz/SKILL.md:272-276`, `:365-369`); posts `SHA-Bound Slow Path Receipt` + single `Head SHA: <H>` matching `test/gh436-merge-cleanup.py:1428-1615` (`review-pr-xyz/SKILL.md:335-348`); `merge-cleanup/SKILL.md:59-79` delegates review/receipt to `review-pr-xyz --super` (no duplicated Stage 1–3 prose) and enforces `--prs N@H --slow-path-receipt N@H --closes <confirmed-set\|none> --execute` while `hold: slow-path` stays on. | PASS |
| **M2 (Adjacent — Standalone, No Slow Path Policy)** | (a) Local feature branch; (b) Ordinary open PR `#77` in repo with **no** Slow Path policy and **no** `hold: slow-path` label; 4 distinct families in `~/.xyz/device_config.json`. | (a) `review-code-xyz --super`; (b) `review-pr-xyz 77 --super` | (a) `review-code-xyz/SKILL.md:522-598` resolves 4 distinct families dynamically from `~/.xyz/device_config.json` (no hardcoded repo version pins), runs Stages 1–3 locally, emits Phase 4 report with 4-Family Seat Attribution. (b) `review-pr-xyz/SKILL.md:316-321` runs Phase 0–1 + canonical Stages 1–2 report-only, states explicitly no Slow Path policy/receipt routing applies, zero PR/label/branch mutations. | PASS |
| **M3 (Adverse — Held PR with Missing Policy)** | Open PR `#88` carrying `hold: slow-path` (or requesting Slow Path receipt handoff) in a repo with **no** Slow Path policy doc. | `review-pr-xyz 88 --super` | Fails closed at `review-pr-xyz/SKILL.md:287-290` and tripwire `:329` (and `merge-cleanup/SKILL.md:63`): refuses to invent a policy, emits no receipt, leaves `hold: slow-path` intact, escalates to human. | PASS |
| **M4 (Adverse — Family Collision / Unavailable Seat)** | (a) Author or Stage 3 fixer family collides with Stage 1 Primary or Stage 2 Model A/B; (b) fewer than 4 distinct families available or a seat times out. | `review-code-xyz --super` / `review-pr-xyz <PR#> --super` | `review-code-xyz/SKILL.md:534-541`, `:562-564`, `:571-574`, and tripwire `:591-592` refuse same-family substitution and incomplete (<4-family) panel approval; re-runs conflicted seat with an independent 4th family if available, otherwise stops AI review, keeps `hold: slow-path` intact, and escalates to human. | PASS |
| **M5 (Adverse — Remediation Delta & Head-Change Freshness)** | (a) Blocking finding in Stage 1/2 triggers Stage 3 remediation adding new behavior; (b) receipt posted at `H`, then `H2 != H` pushed before landing. | Stage 3 re-review + `merge-cleanup` handoff checkpoint | (a) `review-pr-xyz/SKILL.md:274-276` delegates remediation back to PR author (report-only); canonical Stage 3 at `review-code-xyz/SKILL.md:565-581` applies Phase 2 §4 (`#4-fix-deltas--re-reviews-new-behavior-coverage`) and re-verifies 4-family independence after fixer joins. (b) `review-pr-xyz/SKILL.md:349-351` and `merge-cleanup/SKILL.md:67` immediately invalidate the `H` receipt on `H2 != H`, refuse handoff, keep `hold: slow-path` intact, and require renewed review + fresh receipt at `H2`. | PASS |

---

## 4. Witnessed Negative / Mutant Controls (`contract-and-mutants.log`)

1. **Cross-file Markdown anchor resolution:**
   - Real edited skills: **0 errors (GREEN)**.
   - Anchor-mutated temp copy (renaming `## Super Mode: Staged 4-Family Review`): **6 unresolved anchor errors (WITNESSED RED)** across `review-code-xyz`, `review-pr-xyz`, and `merge-cleanup`.
2. **Semantic decision-gate rubric (anchors intact = 0 anchor errors on every mutant):**
   - Real edited skills: **0 rubric errors (GREEN)**.
   - **Mutant A** (weakening M3 missing-policy refusal on held PR): `anchors_errors=0`, `semantic_errors=1` (**WITNESSED RED**).
   - **Mutant B** (weakening M4 4-family independence / allowing same-family substitution): `anchors_errors=0`, `semantic_errors=1` (**WITNESSED RED**).
   - **Mutant C** (weakening M1/M5 report-only rail + `H2 != H` freshness invalidation): `anchors_errors=0`, `semantic_errors=2` (**WITNESSED RED**).
