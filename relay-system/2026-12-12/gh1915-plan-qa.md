# RELAY · GH-1915 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-12.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 3

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268), except the restricted fourth review under the Final verification allowance in the relay skill:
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
6. **Manual relay: commit only the relay file** (`relay(gh1915-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1915-MERGE-CLEANUP-PY39-POSTMERGE.md` (the plan; no production code written yet).
  Requirements: GitHub issue HiQS-Labs/XYZ-forge#1915 (its Acceptance list is reproduced in the plan).
  Source to check claims against: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (`main()` ~L4126-4300, `standalone_prerequisites` ~L2031, post-merge `r_cmd` ~L1921),
  `skills/2-daily/merge-cleanup/SKILL.md` (Prerequisites ~L43-47, "Two modes" ~L51-55), `skills/2-daily/merge-cleanup/STANDALONE.md` L27, `README.md` L288.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-12
- Definition of Done: the plan, if implemented as written, makes merge_cleanup.py refuse under Python < 3.10 before any fetch/GitHub call/merge (dry-run and --execute alike) naming the interpreter and the PATH fix; leaves >= 3.10 behavior unchanged; and records verification without a new test suite (AGENTS.md "No new tests", GH-831).
- Operational envelope: a local operator CLI (one Python script, one version comparison). Grade against the stated requirements and commensurate complexity: no interpreter auto-discovery, re-exec, flags, new modules or new tests. The repo's own rules (AGENTS.md, GH-831) govern.

## Review packet (author questions)
**Step 0 — paraphrase first (GH-1414).** Before reading any source file or the issue, read ONLY the plan document and write, in your review block: **What this proposes** (2-5 sentences), **How the existing system works, per this document** (2-5 sentences), and **What it's not** (short; ground each exclusion in a plan section, label inference as inference). Then read the source and issue and label the rest of your review "source-backed".

Questions (cite file:line):
1. Is the root cause grounded? Confirm `r_cmd = [sys.executable, ...]` and that nothing in `main()` enforces a floor today; is any other child interpreter or import in default mode that would also fail on 3.9 and that the plan misses?
2. Placement: is "immediately after `args = parser.parse_args()`" before every fetch/GitHub call/clone/merge in every mode (plan, check-closers, retire-published-pr, scan-only, execute, resume, reconcile-pr, build)? Does anything run at import time or inside argparse construction that touches the network or writes? Is there an earlier code path that returns before this point yet can merge?
3. The `--standalone` exemption: plan claims standalone skips every 3.10-only child (wave_reconcile / releases_app / pdda.sh / Jog) so 3.9 is sufficient there (GH-1662, STANDALONE.md:27). Is that true on the code? If a standalone landing still reaches a 3.10-only child, the exemption is wrong. Is the exemption the smallest correct reading of the issue, or should the refusal apply everywhere?
4. Does refusing every non-standalone mode (including read-only ones such as `--scan-only`, `--plan`, `--check-closers`, `--retire-published-pr`) overreach? The issue's own probe says `--scan-only` must refuse; is there a mode that must keep working on 3.9?
5. What prevents an unchanged, unfixed candidate from being reported as delivered, and where is the observed rejection? Are the manual probes (3.9 refuses with exit 2 and no Phase 0 output; 3.9 `--standalone` not refused; 3.13 unchanged; existing suite green) sufficient and falsifiable, including a red control?
6. Does the plan extend the existing writer (`main()` startup validation, `log_err`) without a duplicate subsystem, new module, test file or validate.sh entry? Is the doc line in SKILL.md Prerequisites correct and sufficient (STANDALONE.md/README need no change)?
7. Are the rating (70/72/50/88), blast radius and rollback grounded?

Flag anything wrong, missing, incorrectly scoped, or over/under-engineered. Give a VERDICT (PASS/FAIL/PARKED), Basis, and the literal line `swept file: yes|no`.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes and directly caused
regressions only; declare `swept file: no` with the scope reason. A serious newly noticed defect
still blocks approval. Third-review changes requested hands back Open for the host decision;
unresolved fourth sets Escalated and stops. Failures do not qualify or replenish the allowance.
No fifth review or reset through another thread/token/invocation; do not stack factory extensions.

1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

**What this proposes:** Add an inline startup refusal for Python below 3.10 in default mode, naming the active interpreter and a PATH remedy. Keep standalone exempt and correct the skill prerequisite, with recorded manual probes and existing coverage.

**How the existing system works, per this document:** The CLI currently parses arguments without a default-mode interpreter floor. A successful merge later invokes reconcile with the same interpreter, whose imported chain needs 3.10; standalone skips that chain and has its own 3.9 prerequisite.

**What it's not:** No interpreter discovery, re-execution, new flags, compatibility rewrite or new suite (Non-goals and Preflight bet check). No standalone behavior change (Non-goals).

**Source-backed review:** Pending source inspection below.

swept file: yes

Reviewed the entire plan, including frontmatter, acceptance, verification, rating and rollback. Source citations below use `S` = `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, `P` = `PROJECT/2-WORKING/GH-1915-MERGE-CLEANUP-PY39-POSTMERGE.md`, and `L` = `skills/2-daily/merge-cleanup/scripts/ledger_merge.py`.

- [Pass] Root cause and placement: `S:1921-1923` runs reconcile using `sys.executable`; `S:4201` has no version refusal today. The proposed comparison precedes the early check-closers dispatch (`S:4240`), plan dispatch (`S:4245`), pin-policy import (`S:4247`), retirement (`S:4280`), and all later modes. Parser setup (`S:4126-4201`) reconfigures streams/environment and parses values; it does not fetch, call GitHub or merge. The direct imports (`S:13-70`) load local support modules; the Python 3.9 probe below reached argparse without a compatibility exception. No other startup 3.10 dependency was found. Note the downstream planner is launched as a subprocess by `utils/py/wave_reconcile.py:2474`, rather than literally imported directly by wave_reconcile; the failing annotation is `utils/py/swarm_preflight.py:28`. This wording detail does not change the remedy.
- [Pass] Standalone exemption is proportionate: its established floor is `S:2044` and `skills/2-daily/merge-cleanup/STANDALONE.md:27`. Primary and simulated landing overlay checks (`S:4341-4347`, `S:3038-3048`) prevent skipping an existing overlay; `S:3299-3304` bypasses the post-merge chain. The later event emitter (`S:1778-1780`) returns when releases_app is absent, and `L:263-273` resolves only the target/primary copies, not the installed Forge tree. Jog's ledger reader likewise returns without releases.db (`S:1938-1939`). No additional blocking pre-existing defect was found in these inspected paths. A target's own optional hook/canary still owns its own interpreter requirements.
- [Pass] Default-mode read-only refusal is an intentional toolchain floor, consistent with issue #1915's explicit `--scan-only` fix probe; there is no requirement to preserve another default mode on 3.9. Updating only the prerequisite line preserves the standalone-specific contract (`skills/2-daily/merge-cleanup/SKILL.md:53-57`, `STANDALONE.md:27`) and README's existing >=3.10 floor (`README.md:288`). The plan reuses startup validation/log_err and creates no module, suite or gate (`P:67-75`).
- [Pass] Verification is falsifiable at plan stage: `P:70-74` requires a baseline without refusal, then an exact named-interpreter/version refusal under 3.9, standalone adjacency, >=3.10 behavior and existing coverage; an unchanged candidate cannot produce that new diagnostic. Existing suites and the final gate remain future disposable-clone work, not results established in this relay. No suite, fixture or gate was executed here. Approval is of the plan only and assumes no later automatic gate.
- [Nit, optional] Make the execute probe concrete: in `P:71`, interpret “bogus --prs” as a syntactically valid nonexistent positive PR number, e.g. `--prs 999999999`, rather than the literal string `bogus`. Observed command: `PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --primary /nonexistent-gh1915-probe --execute --prs bogus` (stdout/stderr captured under `.relay-scratch/tmp/argparse.out`); exit **2**, decisive output: `merge_cleanup.py: error: argument --prs: not N or N@<head sha, 7-40 hex>: 'bogus'`. `/usr/bin/python3 --version` returned **0**, `Python 3.9.6`. The parser calls `parse_pr_list` before the proposed guard (`S:879-894`, `S:4146`, `S:4201`), so invalid syntax cannot exercise that guard. Keep the diagnostic assertion, not exit code alone.
- [Nit, optional] Tighten the explanatory wording of `P:71`: Phase 0 is not the first output (`S:4323`, `S:4336`), and early GitHub discovery can precede its banner (`S:4366-4369` versus `S:4481`). Absence of that banner alone cannot prove no work ran. The early guard's source placement plus its exact diagnostic establishes the refusal; optionally record a subprocess-call sentinel if independently measuring zero calls. No new test machinery is needed.
- [Pass] Rating matches the issue's PRS proposal (70/72/50/88), known recovery and one-version-check effort (`P:43`; issue #1915 “PRS proposal”). Easy reversibility and reverting the small addition are reasonable (`P:63`, `P:85`). Qualify the blast-radius sentence as an intentional refusal of all default modes on 3.9: read-only modes do not themselves merge, although sharing the floor is appropriate.

**VERDICT: PASS**

**Basis:** The inline guard and documented standalone exception meet the stated acceptance with minimal mechanism. The optional wording/probe clarifications above do not require a design change. Implementation and its retained final-commit evidence still need the planned final QA.

Relay closed (Approved), no further turn needed. Producer may proceed with implementation under the owning workflow.


### Attestation · relay-drive — 2026-12-12T23:40:33Z
task: RELAY-gh1915-plan-qa
reviewer: codex
status: Approved
reviewed-head: 27585634e3e5cf92f1c53f1de2117f4f1c20f985
added-range: 12323+5822
added-sha256: f3d54005149bde74fe31db690e188b0e689518f675dd70e37247bb44a89beffe
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
