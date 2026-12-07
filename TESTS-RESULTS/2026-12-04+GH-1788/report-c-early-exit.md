<!-- Rendering of the review-pr-xyz report (GH-1788) for an early exit. SYNTHETIC FIXTURE: PR number and
     issue are placeholders, not a real PR. It shows the report shape when Phase 1 (claim validation)
     ends the review, per review-pr-xyz "Early exit". -->

## 🛡️ Code Review Report: fix: stop `widget-sync` from crashing on empty input (synthetic fixture PR #0000)

**Verdict:** `Changes Requested`
**Target:** `PR #0000 @ <head>` | **Diff Size:** `N lines (+A / -B)`
**Review Mode:** `Claim-Validated Ground Truth (/recon + /debug-mantra), report-only`
**Head reviewed:** `<headRefOid>`

| Category | Count | Status |
|:---|:---:|:---|
| 🛑 `[Blocker]` | 1 | Core claim Invalid |

### 🧾 Claim Validation
| Claim | Source | Verdict | Evidence |
|:---|:---|:---:|:---|
| "`widget-sync` crashes on empty input" (core) | PR body | Invalid | Did not reproduce on the base `abc1234`: exit 0 with empty input |

The code was not reviewed in depth because the premise failed.

Surface checks: not run, review ended at Phase 1

#### 🛑 Blockers
- [ ] PR body — Core claim does not reproduce on the base (evidence above). `[Blocker]`
