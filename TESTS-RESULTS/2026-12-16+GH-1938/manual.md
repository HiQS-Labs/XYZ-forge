# GH-1938 Manual Verification & Red-Control Evidence

- **Issue:** #1938 (`PROJECT/2-WORKING/GH-1938-SUPER-REVIEW-MODE.md`)
- **Implementation commit verified:** `058d2b23342167d87051ab6263681cb35b5cc085`
- **Checkout isolation:** Dedicated disposable full task clone (`git clone` of `origin`, branched off `origin/development` at `592b0d23e94162a1e3269b8e3d0e2804cb36e9fb`, hooks installed and checked; isolated from the protected primary clone). Final full `./validate.sh` qualification runs in a separate disposable qualification clone on push.
- **Date (UTC):** 2026-12-16
- **Test non-scope (GH-831):** Zero new test files or registry entries added (`AGENTS.md` *No new tests*).
- **Honest scope limitation:** All M1–M5 checks below are **semantic reader / tabletop contract checks** plus a deterministic literal Python contract/mutant checker executed over the real edited Markdown skill files and in-memory mutated copies. No live external 4-family LLM panel was dispatched during doc-only verification; live multi-model execution remains an operational property of the configured device profiles (`~/.xyz/device_config.json`) and target-repo model tables.

---

## 1. Existing Suites, Diff Scope & Governance Checks

| Check | Command | Exit | Result | Log |
|---|---|:---:|---|---|
| Diff scope vs `origin/development` | `git diff --stat origin/development..058d2b233` | 0 | Only 3 `SKILL.md` files + `PROJECT/2-WORKING/GH-1938-SUPER-REVIEW-MODE.md` + `releases.db`/`releases.sql` + `relay-system/` (zero runtime scripts, zero test files, zero `ARCHITECTURE.md`) | `git-diff-scope.log` |
| `review-code-xyz` / `review-pr-xyz` skill contract | `bash test/gh778-review-code-skill.sh` | 0 | 44 pass, 0 fail | `gh778-review-code-skill.log` |
| `status` / Lane E / `ARCHITECTURE.md` count | `bash test/gh798-status-skill.sh` | 0 | 21 pass, 0 fail | `gh798-status-skill.log` |
| Cross-skill & script path integrity | `bash test/path-integrity.sh` | 0 | 3 pass, 0 fail (413 skill links) | `path-integrity.log` |
| Inventory ratchet | `bash test/gh777-inventory-ratchet.sh` | 0 | PASS | `gh777-inventory-ratchet.log` |
| Frozen Bash twin guard | `bash test/gh308-frozen-twin-guard.sh --base origin/development --allow-exceptions` | 0 | PASS | `gh308-frozen-twin-guard.log` |
| Security scan | `TMPDIR=/tmp bash test/security-scan.sh` | 0 | PASS | `security-scan.log` |
| `merge-cleanup` driver & Slow Path receipt suite | `bash test/gh436-merge-cleanup.sh` | 0 | Ran 286 tests in 402.761s — OK (run on identical pre-commit tree of `058d2b233`; `scripts/merge_cleanup.py` untouched) | recorded here + `provenance.jsonl` |
| Releases ledger check | `python3 utils/py/releases_app.py check` | 0 | 0 failures (gen 3603) | `releases-check.log` |
| PDDA doc checks | `bash utils/pdda/pdda.sh run` | 0 | 0 errors | `pdda.log` |
| CI route classification | `git diff --name-only origin/development..HEAD \| bash utils/ci-route.sh pull_request` | 0 | `full_required=true`, `route=full`, `tier=3` (protected Markdown: `skills/2-daily/merge-cleanup/SKILL.md`) | `ci-route.log` |

---

## 2. Frontmatter Description Length Check (`< 1024` chars)

Observed output (`contract-and-mutants.log`, zero external YAML deps):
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

## 4. Reproducible Manual Checker & Witnessed Red Controls

To keep the repository compliant with `AGENTS.md` (*No new tests*, GH-831), the checker lives only as an inline evidence recipe below (no new file under `test/`). Run from the repository root with:

```bash
python3 -c 'import re, subprocess, sys; from pathlib import Path; code = re.search(r"```python\n(# GH1938-CHECKER-START.*?# GH1938-CHECKER-END)\n```", Path("TESTS-RESULTS/2026-12-16+GH-1938/manual.md").read_text(), re.S).group(1); raise SystemExit(subprocess.call([sys.executable, "-c", code]))'
```

### Literal Checker Source & Exact Mutant Transformations

```python
# GH1938-CHECKER-START
import re, sys
from pathlib import Path

root = Path(".")
targets = {
    "review-code-xyz": root / "skills/2-daily/review-code-xyz/SKILL.md",
    "review-pr-xyz": root / "skills/2-daily/review-pr-xyz/SKILL.md",
    "merge-cleanup": root / "skills/2-daily/merge-cleanup/SKILL.md",
}

def extract_description(text: str) -> str:
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    assert m, "missing YAML frontmatter"
    fm = m.group(1)
    dm = re.search(r"^description:\s*>-\n((?:  .*\n)+)", fm, re.M)
    if dm:
        return " ".join(line.strip() for line in dm.group(1).splitlines())
    sm = re.search(r"^description:\s*(.+)$", fm, re.M)
    assert sm, "missing description"
    return sm.group(1).strip().strip('"').strip("'")

def github_slug(heading: str) -> str:
    h = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", heading)
    h = h.replace("`", "").strip().lower()
    h = re.sub(r"[^\w\s-]", "", h)
    return h.replace(" ", "-")

def collect_slugs(text: str) -> set[str]:
    slugs, counts, in_code = set(), {}, False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = re.match(r"^#{1,6}\s+(.*)$", line)
        if m:
            base = github_slug(m.group(1))
            n = counts.get(base, 0)
            counts[base] = n + 1
            slugs.add(base if n == 0 else f"{base}-{n}")
    return slugs

def check_anchors(texts: dict[str, str]) -> list[str]:
    slug_cache = {targets[k].resolve(): collect_slugs(v) for k, v in texts.items()}
    errors = []
    for k, content in texts.items():
        src_path = targets[k]
        for lineno, line in enumerate(content.splitlines(), 1):
            for m in re.finditer(r"\[[^\]]+\]\(([^)\s]+)\)", line):
                href = m.group(1)
                if href.startswith(("http://", "https://", "mailto:")) or "#" not in href:
                    continue
                rel, anchor = href.split("#", 1)
                target = src_path.resolve() if not rel else (src_path.parent / rel).resolve()
                if not target.exists():
                    errors.append(f"{k}:{lineno} target missing: {href}")
                    continue
                if target not in slug_cache:
                    slug_cache[target] = collect_slugs(target.read_text())
                if anchor not in slug_cache[target]:
                    errors.append(f"{k}:{lineno} unresolved anchor #{anchor} in {target.name}")
    return errors

def semantic_rubric(texts: dict[str, str]) -> list[str]:
    errs = []
    code, pr, mc = texts["review-code-xyz"], texts["review-pr-xyz"], texts["merge-cleanup"]
    checks = [
        ("M4/canonical: 4 distinct model-family slots", re.search(r"four distinct model-family slots", code, re.I)),
        ("M4/canonical: refuse same-family substitution", re.search(r"Never\*\*\s+substitute a same-family seat", code)),
        ("M4/canonical: refuse incomplete panel", re.search(r"panel\s+\*\*incomplete\*\*", code, re.I)),
        ("M1/canonical: Model A (Focused) verdict withheld", re.search(r"Model A \(Focused\).*Primary verdict withheld", code, re.S)),
        ("M1/canonical: Model B (Blind) no Focus List/verdict", re.search(r"Model B \(Blind\).*no\*\*\s+Focus List.*no\*\*\s+Primary verdict", code, re.S)),
        ("M5/canonical: Stage 3 Phase 2 §4 fix-delta coverage", re.search(r"Phase 2 §4", code)),
        ("M3/pr: fail-closed missing policy on held PR", re.search(r"Missing policy fails closed.*no\*\*\s+Slow Path policy.*do not emit a `SHA-Bound Slow Path Receipt`.*leave\s+`hold: slow-path` intact", pr, re.S)),
        ("M2/pr: standalone no-policy PR fallback", re.search(r"Standalone `--super` on an ordinary PR.*no Slow Path policy.*state explicitly that no Slow Path policy or receipt\s+routing applies", pr, re.S)),
        ("M1/M5/pr: strict report-only override", re.search(r"Report-only always:.*never\*\*\s+edits, commits to, pushes to.*never\*\*\s+removes `hold: slow-path`", pr, re.S)),
        ("M1/pr: deterministic SHA-Bound Slow Path Receipt contract", re.search(r"exact text `SHA-Bound Slow Path Receipt`.*`Head SHA: <H>`", pr, re.S)),
        ("M5/pr: H2 != H freshness invalidation", re.search(r"immediately invalidates it\s+\(`H2 != H`\)", pr, re.S)),
        ("M5/mc: H2 != H freshness invalidation", re.search(r"immediately invalidates it \(`H2 != H`\).*refuse handoff for `H2`", mc, re.S)),
        ("M1/mc: delegation link to review-pr-xyz --super", "../review-pr-xyz/SKILL.md#super-mode-staged-pr-review-and-slow-path-receipt" in mc),
        ("M1/pr: delegation link to review-code-xyz --super", "../review-code-xyz/SKILL.md#super-mode-staged-4-family-review" in pr),
        ("M1/mc: preserved Slow Path heading anchor", "### Slow Path AI recipe mode — caller-owned pre-landing review & receipt handoff" in mc),
        ("M1/mc: driver-enforced --slow-path-receipt command", "--slow-path-receipt N@H" in mc),
        ("DRY/mc: no duplicated inline Stage 1/2 prose", "**Stage 1 — Clean-Room Primary Review:**" not in mc and "**Model A (Focused):**" not in mc),
    ]
    for name, ok in checks:
        if not ok:
            errs.append(name)
    return errs

def run_case(case_name: str, texts: dict[str, str], expect_rc: int, expect_anchor_errs: int | None = None) -> int:
    a_errs = check_anchors(texts)
    s_errs = semantic_rubric(texts)
    rc = 0 if (not a_errs and not s_errs) else 1
    print(f"CASE {case_name}: exit={rc} (expected={expect_rc}) anchor_errors={len(a_errs)} semantic_errors={len(s_errs)}")
    for e in a_errs:
        print(f"  [anchor] {e}")
    for e in s_errs:
        print(f"  [semantic] {e}")
    assert rc == expect_rc, f"{case_name}: got exit {rc}, expected {expect_rc}"
    if expect_anchor_errs is not None:
        assert len(a_errs) == expect_anchor_errs, f"{case_name}: got {len(a_errs)} anchor errors, expected {expect_anchor_errs}"
    return rc

real = {k: p.read_text() for k, p in targets.items()}

print("=== Frontmatter description length (< 1024 chars) ===")
for k, txt in real.items():
    d = extract_description(txt)
    print(f"  {k}: {len(d)} chars ({len(d.split())} words) -> PASS")
    assert len(d) < 1024

print("\n=== Per-Case Contract & Mutant Execution ===")
run_case("REAL_UNMUTATED", real, expect_rc=0, expect_anchor_errs=0)

mut_anchor = {
    **real,
    "review-code-xyz": real["review-code-xyz"].replace(
        "## Super Mode: Staged 4-Family Review",
        "## Super Mode: Renamed Heading",
        1,
    ),
}
assert mut_anchor["review-code-xyz"] != real["review-code-xyz"], "anchor mutant no-op"
run_case("MUTANT_ANCHOR_RENAME", mut_anchor, expect_rc=1)

mut_a = {
    **real,
    "review-pr-xyz": real["review-pr-xyz"].replace(
        "do not emit a `SHA-Bound Slow Path Receipt`",
        "emit a best-effort receipt anyway",
        1,
    ),
}
assert mut_a["review-pr-xyz"] != real["review-pr-xyz"], "mutant A no-op"
run_case("MUTANT_A_M3_MISSING_POLICY", mut_a, expect_rc=1, expect_anchor_errs=0)

mut_b = {
    **real,
    "review-code-xyz": real["review-code-xyz"].replace(
        "**Never** substitute a same-family seat",
        "May substitute a same-family seat if convenient",
        1,
    ),
}
assert mut_b["review-code-xyz"] != real["review-code-xyz"], "mutant B no-op"
run_case("MUTANT_B_M4_SAME_FAMILY", mut_b, expect_rc=1, expect_anchor_errs=0)

mut_c = {
    **real,
    "review-pr-xyz": real["review-pr-xyz"]
        .replace("**never** removes `hold: slow-path`", "may remove `hold: slow-path`", 1)
        .replace("immediately invalidates it\n  (`H2 != H`)", "remains valid across minor follow-up commits", 1),
}
assert mut_c["review-pr-xyz"] != real["review-pr-xyz"], "mutant C no-op"
run_case("MUTANT_C_M1_M5_REPORT_ONLY_AND_FRESHNESS", mut_c, expect_rc=1, expect_anchor_errs=0)

print("\nALL CASES VERIFIED (real=exit 0, all 4 mutants=exit 1).")
# GH1938-CHECKER-END
```

Observed output from executing the exact command above is retained in `TESTS-RESULTS/2026-12-16+GH-1938/contract-and-mutants.log`.
