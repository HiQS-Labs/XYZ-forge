<!-- Rendering of the review-code-xyz report schema (GH-1788) applied to merged PR #1588 (merge commit
     2ac998d13, parents 14cb8a60d..9b7a90b53). Excerpt: Surface Checks section plus the framing a reader
     needs. Evidence below was read with `git show` / `git diff` against that merge; no suite was run. -->

## 🛡️ Code Review Report: fix(qa): close 6 recurring High-severity review blind spots and GH-681/GH-564 Clone probe gap (GH-1587)

**Verdict:** `Comment`
**Target:** `PR #1588 @ 2ac998d13` | **Diff Size:** `31 files (+2219 / -31)`
**Review Mode:** `Ground-Truth Verified (/recon + /debug-mantra)` (rendering excerpt)

---

### 🗺️ Recon Map & Blast Radius
- **Surface Checks Triggered:**

  | Triggering path or seam | Check (`file:line` in Phase 1 or 2) | Evidence, or why unverified |
  |:---|:---|:---|
  | `test/gh615-start-task-reinforce.sh:33-34` (existing test modified: two assertions replaced) | `skills/2-daily/review-code-xyz/SKILL.md:199` (modified or weakened test inspected for an inverted invariant) | Not an inversion. Base `skills/1-hourly/start-task/SKILL.md` has 0 matches for the old `EXACTLY ONCE on the final approved` / `Run the full qualifying gate` wording and carries the new wording at `:291` (`ci-local.sh --fast` ... `the one full-gate run (GH-1518)`). The old assertions would already fail at base; the edit tracks GH-1518 (`e0cdff565`). |
  | `test/gh798-status-skill.sh:41-44` (existing test modified: tier-count assertion rewritten) | `skills/2-daily/review-code-xyz/SKILL.md:199` | Not a weakening. Base `ARCHITECTURE.md:75` heading is ``### `2-daily` — A few times a day`` with no count (GH-1266, `366e492a7`), so the old `($n_daily)` heading match could not pass. The new check keeps a disk-vs-table parity comparison (`n_arch_daily -eq n_daily`). |
  | `test/gh616-start-task-commensurate-envelope.sh:29-34, 54-57` (six assertions and four mutations added) | `skills/2-daily/review-code-xyz/SKILL.md:192` (Test-Honesty Body Audit) | Each new assertion is a `grep -qF` presence pin on `start-task/SKILL.md`; mutations `mut3b`-`mut3e` delete the pinned line with `sed` and expect rejection. The pins name a wording seam, not runtime behaviour, which matches the titles. Not executed here: suites run only in a disposable full clone (AGENTS.md GH-564). |
  | `utils/py/marathon_drive.py:3177-3191`, `relay-automation/new-relay.sh:94-122`, `relay-automation/relay-turn-lib.sh:1067` (three copies of the reviewer/producer rule) | `skills/2-daily/review-code-xyz/SKILL.md:119` (sibling guard parity across related surfaces) | All three carry the Form 1 / Form 2 rule and the `Clone probe:` wording (`new-relay.sh` and `relay-turn-lib.sh` in the diff; `marathon_drive.py:3184-3191` at the merge). The only difference is the role noun (`Builder` in `marathon_drive.py`, `Producer` in `new-relay.sh`), which follows each surface's own vocabulary. Prompt text only; no live relay was driven here, so the runtime reading of the rule is unverified. |

---

(Findings, Pass list and verification sections omitted from this excerpt.)
