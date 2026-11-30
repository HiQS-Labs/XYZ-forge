# RELAY · GH-1726 plan QA (merged-aware scratch pruning + gh388 temp leak)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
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
6. **Manual relay: commit only the relay file** (`relay(gh1726-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1726-SCRATCH-PRUNE-AND-RTL-WT-LEAKS.md` (the plan). Issues: https://github.com/HiQS-Labs/XYZ-forge/issues/1726 and /1578 (read via the plan; no network needed).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-30
- Definition of Done: the plan's `## Acceptance` list is implementable by `## Plan` as written, safely and minimally.

### Paraphrase-first (GH-1414) — do this BEFORE reading anything else but the plan
Read ONLY the plan document first (no author conversation history is given). Under a heading **What this proposes** write 2–5 sentences; under **How the existing system works, per this document** write 2–5 sentences; add **What it's not** (short) where a consequential expectation could be mistaken. Ground exclusions in the plan's sections; label inference. Then read the source paths and write a separate, labelled **Source-backed assessment**.

### Operational envelope
Local developer CLI (merge_cleanup.py) and a bash test suite, XYZ-forge repo. Grade against the stated requirements and commensurate complexity; challenge unneeded machinery. Repo rule GH-831 (AGENTS.md "No new tests"): no new test file / validate.sh entry; verification via existing suites or manual checks under TESTS-RESULTS/. The plan proposes adding cases to the EXISTING `test/gh436-merge-cleanup.py` and an assertion block to the EXISTING `test/gh388-run-log-durability.sh` — rule on whether that is acceptable or should be manual evidence only.

### Files to read
- `PROJECT/2-WORKING/GH-1726-SCRATCH-PRUNE-AND-RTL-WT-LEAKS.md`
- `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (`_scratch_keep_reason` :308, `_remove_own_scratch` :336, `prune_retained_scratch` :390, `prepare_landing_clone` :1117, `refresh_pr` :590, landing `finally` ~:2851, `--reconcile-pr` ~:3217)
- `test/gh388-run-log-durability.sh`, `test/_setup.sh`, `relay-automation/relay-turn-lib.sh` (:778-797)

### Questions (cite file:line)
1. Unpublished-commit probe: is `git rev-list --max-count=1 HEAD --branches --not --remotes [<pr-head>]` correct for (a) a detached PR-head landing clone with `merge --no-commit` in progress, (b) a repair commit resolved on the landing clone and not pushed (#1578 falsifier), (c) the same after a successful push, (d) a fully published idle holder? Does exempting the dir-name `pr-<N>-<sha8>` head make any holder with real unpublished work prunable?
2. Merged proof: default strategy is squash, so is "PR state MERGED + base == integration + mergeCommit ancestor of primary `origin/<branch>`" a sound, conservative proof? What happens with a stale `origin/<branch>` in primary, a `gh` failure, or a PR number reused across repos?
3. Does pruning merged children bypass the keep/age floors without weakening the lsof / dirty / stash / worktree / tool-shape guards? Is anything in the child (e.g. a `verify-*` sibling, a repair clone with unpublished commits inside a merged PR's child) at risk?
4. Wiring: are the landing `finally` and `--reconcile-pr` the right/only call sites? Does dry run still prune nothing (GH-1626)? Any interaction with `current=workdir` or `landed_scratch`?
5. gh388: will `export TMPDIR="$WORK/rtl-tmp"` before Part C remove ALL leaks (`rtl-wt.*`, `.seedsig`, `claude-turn-shadow.*`, `marathon-adjudicated.*`) without `relay-turn-lib.sh:781` relocating it, and without changing Part A/B semantics? Is the sibling audit sufficient?
6. What prevents each unchanged, unfixed task from being reported as delivered — where is the intended rejection (red control) for (i) merged pruning, (ii) #1578 keep, (iii) the temp leak? Are the planned acceptance checks falsifiable?
7. Is the plan surgical and DRY (extends existing functions, no second cleanup system)? Flag over/under-engineering and anything missing from #1726/#1578 acceptance.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
