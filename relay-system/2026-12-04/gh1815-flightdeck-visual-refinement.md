# RELAY · GH-1815 Flightdeck Timeline Visual Design & UX Refinement
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-04.
-->

NEXT: Reviewer
STATUS: Open
ROUND: 1 / 3

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268):
     a beta test had this loop reach `Approved` in two rounds while an independent audit of the same
     branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the
     change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN
     SCOPE; if you find none, say so explicitly rather than leaving it unstated.
     **Declare it: every review block must contain a literal `swept file: yes` or `swept file: no`
     line.** Without it a reviewer that skipped the sweep is indistinguishable in the transcript from
     one that did it and found nothing — which is how the original 20 issues stayed invisible.
     Any `[Pass]` or "verified"/"confirmed" finding MUST
     carry a quoted span or a `file:line` citation — an uncited one is mechanically downgraded to
     `[Unverified — no citation]` (GH-173 B3). Do **not** edit the artifact; only append findings here.
     **A finding that asks for a behaviour change is a generalization unless you can paste the concrete
     input — a row, a value, a `file:line` — that fails under the current code** (GH-681: the gh673
     final QA relay generalized one late-error observation into "or a later invalid identity", the
     Producer implemented it, the same seat `[Pass]`ed it next round, and one historical NULL-URL
     ledger row then blanked every issue). Every `[Blocker]` or `[Should]` requesting a behaviour
     change MUST carry `Observed input:`, `Affected scope:` (the input predicate the change would govern),
     and `Falsifier:` (the fixture or data that would show the change unnecessary or wrong, and its expected
     result). `Observed input:` accepts two strict, non-speculative forms:
     (1) **Form 1 (observed failure or artifact contradiction):** a failing probe/gate output, or a concrete
     `fileA:line` vs `fileB:line` contradiction (e.g. IAM SA mismatch, inverted test, sibling guard omission);
     (2) **Form 2 (unrunnable runtime hazard trace):** permitted ONLY when reproduction requires an external
     service, multi-process concurrency, or a browser/container runtime forbidden in the relay worktree —
     must supply a hop-by-hop `file:line` trace plus an exact `Clone probe:` command/script for the Producer's
     disposable full clone. Default severity for an unexecuted Form 2 hazard is `[Should]`.
     A `[Blocker]` must cite an observed failure (Form 1); an unexecuted Form 2 hazard stays `[Should]`
     until a probe reproduces it, and remains pending probe verification until the Producer runs
     `Clone probe:` in a disposable full clone.
     A finding from an earlier round stays open, and the verdict stays failing, until new evidence closes it.
     This includes earlier [Nit] findings; only a newly raised [Nit] with VERDICT: PASS on STATUS: Approved remains optional.
     This is a protocol rule, not a mechanical check —
     the Producer may disposition a request lacking Form 1 evidence and lacking a complete Form 2 trace + `Clone probe:` as `Declined — unproven generalization`.
   - **Producer:** log a disposition for every open finding (Implemented / Modified / Declined + why,
     including `Declined — unproven generalization` for a behaviour-change request lacking Form 1 evidence and
     lacking a complete Form 2 trace + `Observed input:` / `Affected scope:` / `Falsifier:` / `Clone probe:`).
     For every Form 2 `Clone probe:` finding, read the probe before running it — refuse any probe that reaches
     the network, credentials, or paths outside the disposable clone and record the refusal as
     `[Unverified — clone probe failed/unavailable]` — then execute safe probes in a disposable full clone and
     record one of three outcomes: (a) Reproduced → fix and paste failing-before / passing-after probe output;
     (b) Falsified → `Declined — falsified by clone probe: <cmd → exit + output>`; (c) Errored, refused, or
     environment unavailable → keep the finding OPEN (`[Unverified — clone probe failed/unavailable]`, blocking
     `STATUS: Approved` until re-run cleanly or escalated/parked). Make approved changes, then add new work.
4. **Append ONE block** at the very bottom, directly **above** the marker line. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
   Reviewer headings may be `### Reviewer · Round N`, `### Round N · Reviewer · <agent>`, `### Reviewer (<agent>)` (optionally followed by `— rN`), or `### Reviewer — Round N` (optionally followed by `(<agent>)`); follow the heading with a non-empty review body.
5. **Update the header:** flip `NEXT`; set `STATUS` (`Approved` closes — Reviewer only; else `Open`);
   the Producer bumps `ROUND` when opening a new cycle. If the max `ROUND` ends without `Approved`,
   set `STATUS: Escalated`.
6. **Manual relay: commit only the relay file** (`relay(gh-1815-flightdeck-timeline-visual-design-ux-refinement): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review:
  - `web/flightdeck/timeline.html`
  - `web/flightdeck/timeline.css`
  - `web/flightdeck/timeline.js`
  - `web/flightdeck/design-tokens.json` (and generated `web/flightdeck/tokens.css`)
- Tracking issue: `https://github.com/HiQS-Labs/XYZ-forge/issues/1815` (branch `feat/gh1704-liquid-glass-history`, PR `#1802`, refs `#1704`)
- Baseline live desktop renders (`1440×900`, real local data from `http://127.0.0.1:8768/flightdeck/timeline`):
  - Classic Dark (default): `/Users/noelsaw/Documents/GitHub/XYZ-forge/temp/flightdeck-gh1704-publish/temp/visual-refinement/r0-classic-dark.png`
  - Classic Light: `/Users/noelsaw/Documents/GitHub/XYZ-forge/temp/flightdeck-gh1704-publish/temp/visual-refinement/r0-classic-light.png`
  - Repo Focus Mode (Classic Dark): `/Users/noelsaw/Documents/GitHub/XYZ-forge/temp/flightdeck-gh1704-publish/temp/visual-refinement/r0-focus-dark.png`
  - Liquid Glass Dark (parity): `/Users/noelsaw/Documents/GitHub/XYZ-forge/temp/flightdeck-gh1704-publish/temp/visual-refinement/r0-glass-dark.png`
- Reviewer: agy (`gemini-4-carbon-high`)   ·   Producer: claude-a (Antigravity Gemini 4 Neon)
- Started: 2026-12-04
- Definition of Done:
  1. **Readability, contrast & legibility** across Classic Dark (default), Classic Light, Repo Focus Mode, and Liquid Glass parity — clear typographic hierarchy, strong WCAG-friendly contrast for primary/secondary text and semantic run states, clean preview text (no repeated boilerplate or raw markdown/URL noise), even visual rhythm across cards.
  2. **Ease of use & viewport efficiency** — compact header/chrome budget so timeline rows breathe above the fold; self-sufficient Repo Focus Mode (navigation + exit affordances without losing pagination/Now); smooth exit behavior without unwanted scroll jumps.
  3. **Quick wins on functionality** — high-leverage, low-risk ergonomic improvements (e.g., keyboard shortcuts, scroll-edge affordance / button disabled state, collapsible source diagnostics, detail-modal readability/copy affordances).
  4. **Hard technical constraints (non-negotiable):**
     - `python3 -m src.flightdeck.tokens --check` and `audit_css()` MUST pass: **zero raw color literals** (`#hex`, `rgb()`, `rgba()`, `hsl()`, `hsla()`) and **zero raw `font-size`/`font-family` literals** in `timeline.css` (all colors via `var(--color-...)` or `color-mix(in srgb, var(--...) ...)`; if tokens need tuning, specify changes to `web/flightdeck/design-tokens.json` with identical `dark`/`light` key sets).
     - Strict CSP (`default-src 'self'; script-src 'self'; style-src 'self'`) — zero inline `<style>` or `<script>`.
     - Preserve Classic as the default skin (`data-skin="classic"`), Liquid Glass opt-in (`#skinToggle`), Theme switcher (`#themeToggle`), Repo Focus Mode (click `.repo-label` + top-right `.repo-focus-close` `×` + `Esc`), and far-right **Now** button (`#jumpNow`).
     - `python3 -m unittest test.flightdeck.test_flightdeck` + `node --check web/flightdeck/timeline.js` + `python3 -m src.flightdeck.manual_harness --check` green.
- Turn budget (important): After reading the 4 screenshots and source files, batch any WCAG/CSS measurements into **at most 1–2 shell commands** (do not chain 10+ tiny probes), then immediately append your review block and hand off the tick token so the turn finishes comfortably under 4 minutes.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only) or at the **3-round hard cap**. In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Producer · Round 0 (Baseline Submission)
- **GitHub issue filed:** `https://github.com/HiQS-Labs/XYZ-forge/issues/1815` (captures initial baseline findings & recommendations before Round 1).
- **Baseline screenshots captured at `1440×900`** with live local data (50 prompts, 7 spawned, 66 repo updates across 7 active repos) at the 4 paths listed in Setup.
- **Producer initial observations (for Reviewer to validate, challenge, expand, or prioritize):**
  1. Sticky `.topbar` is `~230px` tall; 8 inline source pills push `.summary-pill` onto an orphaned second row.
  2. `IDE · <provider> title unavailable` repeats on almost every card; raw Markdown (`**`, `` ` ``, `[text](url)`) and URL-encoded `Delegated task node:...` strings clutter card previews.
  3. Card heights are uneven within each row (`align-items: flex-start`), and a single spawned card anywhere on the track expands blank vertical space under every other card in the row.
  4. Secondary metadata (`.card-topline`, `.thread-title`, `.outcome-text`) all share `--text-xs` (`11px`) in muted gray; semantic run states (`In progress`, `Run interrupted`, `Assistant-reported`) rely only on a tiny dot + uppercase label.
  5. Repo Focus Mode hides `.timeline-head`, removing `←`, `→`, and `Now` buttons; exiting calls `label.focus()` which can vertically scroll rows underneath the sticky topbar.
  6. Quick-win candidates: collapsible source-health summary pill, keyboard shortcuts (`/` search, `n` Now), scroll-edge fade + accurate pagination disabled states, focus-mode inline `←`/`→`/`Now`/`Esc` controls, detail modal copy button.
- **Ask for Reviewer (Gemini 4 Carbon High — Round 1):** Please inspect the 4 baseline screenshots and the full source files (`timeline.html`, `timeline.css`, `timeline.js`, `design-tokens.json`). Give a sharp, prioritized visual design & UX critique with concrete CSS/token/JS fixes focused on readability, contrast, legibility, ease of use, and high-value quick wins (respecting `audit_css()` and strict CSP).
- Handing off to **Reviewer** (`agy` / `gemini-4-carbon-high`) for Round 1 critique.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
