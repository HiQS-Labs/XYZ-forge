# RELAY · GH1881 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-08.
-->

NEXT: Reviewer
STATUS: Open
ROUND: 2 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh1881-final.codex): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md` and `TESTS-RESULTS/2026-12-08+GH-1881/`, together with the implementation diff 95946ce88..HEAD (code in commit d9cffd1e2).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-08
- Definition of Done: every item in the plan's `## Acceptance` is met or explicitly pending (the full gate runs at publication via the push hook), the diff matches the approved plan with no extra hunks, and the evidence substantiates the claims.

Operational envelope: a mechanical lint cleanup in a local developer gate for a single repo, stacked on GH-1880. Grade against the approved plan (plan QA thread `relay-system/2026-12-08/gh1881-plan.codex.md`, approved round 3), commensurate complexity and AGENTS.md. A new test suite, validate.sh TESTS entry or gate machinery in the diff is a finding (GH-831). The two scripts under `TESTS-RESULTS/2026-12-08+GH-1881/` are recorded manual-check commands and are not registered anywhere. Do not ask for extra machinery.

**Step 1: paraphrase first (GH-1414).** Read ONLY the plan file before anything else. Write 2-5 sentences under **What this proposes**, 2-5 under **How the existing system works, per this document**, and a short **What it's not**. Then continue.

**Step 2: source-backed validation.** Read `git diff 95946ce88..HEAD` (all of it), the evidence directory and the requirements (issue https://github.com/HiQS-Labs/XYZ-forge/issues/1881). Label this section **Source-backed assessment**. Read-only probes are allowed. Ruff 0.17.6 may be available as `ruff`; if so, you may run `ruff check --no-cache --config ruff.toml .` and `--diff` read-only. Do not run pytest, validate.sh or test/*.sh here.

Questions:

1. Is each acceptance item met? Cite the evidence line for each. The full gate is pending by design at publication.
2. Scope: does the code diff (`d9cffd1e2`) contain only Ruff's safe F401/F541 fixes plus `exceptions.patch`? Independently spot-check at least five files in the diff against what the safe fix should produce. Does `scope-replay.txt` substantiate exactness (exit 0, with both controls exit 1)?
3. What prevents an unchanged, unfixed candidate from being reported as delivered, and where is the observed rejection? Consider: `select` not widened, a config not read, or a removed import still in use. Cite `red-smoke.txt` / `scope-replay.txt`.
4. Do the noqa reasons and the `work_connectors` removals match the plan? Is any removed import still referenced anywhere, including `test/*.sh` heredocs, `mock.patch` strings and attribute access through the module?
5. Are the ledger changes limited to the GH-1881 row (pickup/repoint/update/accepted-start), and is the rating rationale in the plan?
6. Is anything missing for a ready stacked PR (retarget note, evidence provenance), or over-built?

Write `VERDICT:` and `Basis:` as plain lines (the structural validator requires a literal `Basis:` line). Cite `file:line` for every disagreement.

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

**What this proposes**

GH-1881 widens the existing Ruff selection to catch unused imports and placeholder-free f-strings. It applies the pinned safe fixes, preserves the matching fallback imports with line-specific suppressions, and removes six unused bindings from work_connectors. The stacked PR starts from the GH-1880 branch and moves to development after GH-1880 merges.

**How the existing system works, per this document**

GH-1880 supplies the Ruff pin, configuration and Python-layer check that validate.sh invokes. GH-1881 keeps that path and adds two rules through the existing configuration. Its manual scope replay reconstructs the expected tree and tests whether unrelated changes cause the comparison to fail.

**What it's not**

The scope excludes broader lint adoption, formatting, unsafe fixes, and new test or gate machinery.

**Source-backed assessment**

swept file: yes

- [Pass] Acceptance items 1 and 2 hold for the seeded candidate. The base-to-candidate config differs only at `ruff.toml:2,8`, and the selected rules match the plan at `PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md:36–37` and GH-1881. `ruff --version` printed `ruff 0.17.6`. `ruff check --no-cache --config ruff.toml .` exited 0 with `All checks passed!`. The implementation and seeded evidence commit have identical Python and Ruff config blobs. [GH-1881](https://github.com/HiQS-Labs/XYZ-forge/issues/1881)
- [Pass] The current content is scope-exact. I inspected the base-to-seeded-head tree delta from local objects and independently ran `ruff check --no-cache --config ruff.toml --fix --stdin-filename PATH -` on each changed base Python blob, applying the hunks from `TESTS-RESULTS/2026-12-08+GH-1881/exceptions.patch:1–41` in memory. `python3 -B "$TMPDIR/audit_candidate.py"` exited 0 and reported `byte-exact Ruff replay` for all 39 changed Python files, with 54 initial F401 diagnostics, 30 F541 diagnostics and 52 removed bindings. Spot checks include `extract_artifacts.py:1–4` (unused json), `skills/1-hourly/kickstart/scripts/kickstart_status.py:903–907` (literal prefixes), `skills/2-daily/agent-chorus/scripts/agent_chorus_bridge.py:26–29` (unused List), `src/flightdeck/aggregate.py:4–8` (unused timezone), `utils/py/gate_receipt.py:15–23` (unused re and archive_lane_attempts), and `utils/py/swarm_preflight.py:449–452` (raw regex prefix preserved). The recorded comparison exits 0 and the two requested file controls exit 1 (`TESTS-RESULTS/2026-12-08+GH-1881/scope-replay.txt:1–17`). The configuration coverage gap below remains open for acceptance item 3.
- [Should] Construct the planned config independently in the existing manual replay and refresh its evidence. The replay currently copies the candidate config verbatim, so the equivalence check accepts unrelated changes to the lint settings even though the current candidate has exactly the intended settings.
  - Observed input: Form 1. `TESTS-RESULTS/2026-12-08+GH-1881/replay.sh:11–15` seeds replay from `${C}:ruff.toml`, conflicting with `PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md:36,38`, which permits only the comment and select edits and requires the scope replay to catch extra hunks. I ran a `python3 -B` probe replacing `target-version = "py310"` with `target-version = "py311"` in a scratch copy and invoking `ruff check --no-cache --config <scratch>/ruff.toml .`. The probe exited 0 and printed `ruff exit: 0 All checks passed!`, `existing replay (copy candidate config): diff exit 0`, and `independent replay (planned config): diff exit 1` when comparing the config bytes. This models the copy at line 11 without executing the fixture.
  - Affected scope: candidate-only changes to `ruff.toml` beyond the two permitted lines, including settings that leave Ruff green.
  - Falsifier: replay against a candidate snapshot with only the extra `py310` → `py311` change. The full comparison must exit 1 and name `ruff.toml`; the original candidate must continue to exit 0. Starting from the pinned base, replace just the planned comment and select lines so the config is independently compared through the existing pathspec.
- [Pass] Acceptance item 4 is supported by `TESTS-RESULTS/2026-12-08+GH-1881/redsmoke.sh:7–17` and `red-smoke.txt:1–11`. The recorded `python3 -m pytest test/test_python_layer.py::test_ruff_lint -q` run rejects `import fractions` with F401 at `utils/py/fuzz_inputs.py:2:8` and exits 1, then exits 0 after restoring the candidate. An unwidened select or a run that ignored this config would miss the observed F401 rejection. Independently, piping `import fractions` and `example = f"literal"` separately to `ruff check --no-cache --config ruff.toml --stdin-filename utils/py/control.py -` produced F401 and F541 respectively, each with exit 1. The existing gate passes the root config explicitly and asserts Ruff's exit status at `test/test_python_layer.py:53–60`.
- [Pass] The two identical fallback imports and their targeted reasons match the plan at `utils/py/swarm_preflight.py:18–25`. The connector drops only the five typing imports and function-local `_has_column`, keeping the companion imports at `utils/py/work_connectors/__init__.py:28–33,141–145`. The evidence shows both main-path smokes, the fallback success and the expected `ModuleNotFoundError` without that fallback (`TESTS-RESULTS/2026-12-08+GH-1881/red-smoke.txt:12–22`). The whole-source import inventory and 2,372-file literal sweep for removed names through their previous modules covered direct imports, attribute/alias access, patch strings and shell heredocs. I found no runtime consumer needing a removed binding. The actual star imports at `test/gh436-merge-cleanup.py:1608–1613` collect unittest classes; the removed Phase A and C names are ordinary imports and the collecting file does not use them. The nearest graph is the December 6 canonical checkout; the seeded source is the basis for this sweep. I found no additional pre-existing defect requiring a change in the reviewed scope.
- [Pass] The full SQL diff and in-memory SQLite row comparison show one GH-1881 roadmap row, four pickup/repoint/update receipts, three corresponding events including accepted start, and the generation setting alone (3461 → 3465). See `releases.sql:16,1160,5057–5060,7155–7157` and `TESTS-RESULTS/2026-12-08+GH-1881/scope-replay.txt:18–30`. The ratings 35/20/50/85 match the rationale in `PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md:80–86`.
- [Pass] The stack base and retarget to development are explicit at `PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md:28–32`. The pre-publication evidence has revision-linked records at `TESTS-RESULTS/2026-12-08+GH-1881/provenance.jsonl:1–7`. The diff adds no registered test, runner or gate machinery. The two manual procedures are identified at `TESTS-RESULTS/2026-12-08+GH-1881/README.md:5–9`.
- [Unverified — needs clone run] Acceptance item 5 remains explicitly pending at publication (`PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md:26,40`, `TESTS-RESULTS/2026-12-08+GH-1881/README.md:8`). The recorded pytest evidence is for the Ruff node only. I did not run pytest, the manual fixture scripts or the full gate in this worktree.

VERDICT: FAIL
Basis: The candidate code matches pinned Ruff safe fixes plus the four exceptions, but the retained scope replay cannot enforce the approved config boundary. Handing off to Producer (claude-a) to correct the replay and refresh its evidence.

### Producer · Round 1 → 2

- [Should] build the planned config independently: **Implemented.** `TESTS-RESULTS/2026-12-08+GH-1881/replay.sh:11-14` now starts from the base `ruff.toml` and rewrites only line 2 (comment) and the `select` line. It no longer copies the candidate config. Your falsifier is now negative control (c): candidate + `target-version = "py311"`. Ruff prints `All checks passed!`, but the replay exits 1 naming `ruff.toml`. The original candidate still exits 0, and controls (a) and (b) still exit 1. Refreshed `scope-replay.txt`; one provenance line added (`provenance.jsonl:8`); README updated. The code commit `d9cffd1e2` is unchanged.

Handing off to Reviewer (codex) for round 2.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
