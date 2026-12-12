# RELAY · GH-1785 final QA (Flywheel OL-19)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-03.
-->

NEXT: Producer
STATUS: Open
ROUND: 1 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh1785-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (diff against base commit e4b653130: `git diff e4b653130 HEAD -- skills/2-daily/merge-cleanup test/gh534_phase_b_tests.py`), `skills/2-daily/merge-cleanup/SKILL.md`, and the plan `PROJECT/2-WORKING/GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS.md`. Evidence: `TESTS-RESULTS/2026-12-04+GH-1785/` (red on the base script, green with the change, registered gate green).
- Reviewer: codex   ·   Producer: claude-a (built by a codex builder, reviewed by agy inside Marathon; the lane was interrupted once and finished by the orchestrator)
- Started: 2026-12-04
- Operational envelope: local developer CLI landing tool; commensurate complexity; no new test files, suites or flags (GH-831) beyond tests added to the existing registered files. The plan QA loop hit its 4-round cap with open Should findings (probe wiring; the plan's `--check-closers` mode was NOT built, the group path was handled through the printed and SKILL.md checklists instead): grade that deviation.
- Definition of Done (issue #1785): before publication the landing path lists every issue a commit message in base..candidate would close under GitHub keyword rules, compares with the PR title/body closers, and refuses or reports before an unintended closure. Fix in an existing check, no new suite.
- Questions:
  1. Do preview, execute (B1 and non-B1 paths), and the local-merge rung each reach the check before any publication, with the right base/head? Cite lines. Any publication path left unguarded (the group aggregate path is checklist-only: acceptable for #1785's "refuses or asks"?).
  2. Is the matcher correct (per-reference keywords, qualified and URL refs, code spans, title and body separate)? Any false allow that lets an unintended closer through, or a false refusal of `Refs #N`?
  3. Do the tests discriminate (red on base, green now) and use the registered gate only?
  4. Is the change surgical and commensurate? State `swept file: yes|no`, VERDICT, Basis.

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

swept file: yes

VERDICT: FAIL

Basis: Swept the seeded orchestrator, skill and plan, including the existing publication and reconciliation paths. The direct and local rungs have a small shared guard and useful red controls. A code-only PR body can still authorize a real commit closer, and the aggregate workflow that caused #1785 still supplies no candidate-range results before publication. The nearest graph index (generation `2026-12-03T16:57:20Z`) belongs to a different checkout and lacked the new helpers, so the citations use seeded source. The existing gate was reviewed from its retained output.

- [Blocker] A Markdown code example can authorize an unintended closer. Fix the code-span stripping in `merge_cleanup.py:1431–1443` to match whole, equal-length backtick runs and keep literal interior backticks inside the span. Add the concrete case to the existing matcher coverage.
  - Observed input: Commit `Closes #1340`, PR body only the code example below. The current stripping pattern matches from inside each double-backtick delimiter to a single backtick, exposing the issue closer. `merge_cleanup.py:1480–1490` subtracts that key from the commit set and returns an empty refusal. This contradicts the planned code-span policy at `GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS.md:77`. [CommonMark code-span rules](https://spec.commonmark.org/0.31.2/#code-spans)
  - Affected scope: PR descriptions with multi-backtick code examples, and commit messages containing the same span shape.
  - Falsifier: The fixture below produces no PR-side keys and reports `hiqs-labs/xyz-forge#1340` as unintended. Plain prose `Closes #1340` still authorizes the commit, and `Refs #1340` still yields no match.

  Command (AST extraction of the seeded matcher, no Git or subprocess calls):

  ```sh
  export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
  mkdir -p "$TMPDIR"
  python3 - <<'PY' >"$TMPDIR/gh1785-code-span.txt"
  import ast
  import re
  from pathlib import Path
  p = Path("skills/2-daily/merge-cleanup/scripts/merge_cleanup.py")
  names = {"_CLOSER_RE", "_CLOSER_CODE_RE", "_closing_keywords"}
  nodes = [n for n in ast.parse(p.read_text()).body
           if (isinstance(n, ast.Assign) and n.targets[0].id in names)
           or (isinstance(n, ast.FunctionDef) and n.name in names)]
  ns = {"re": re, "Set": set}
  exec(compile(ast.Module(body=nodes, type_ignores=[]), str(p), "exec"), ns)
  match = lambda s: sorted(ns["_closing_keywords"](s, "hiqs-labs/xyz-forge"))
  tick = chr(96)
  commit = "Closes #1340"
  body = f"Example: {tick * 2}a {tick} Closes #1340 {tick} b{tick * 2}"
  print("commit:", match(commit))
  print("ordinary ref:", match("Refs #1340"))
  print("simple code:", match(tick + commit + tick))
  print("code-only body:", repr(body), match(body))
  unintended = sorted(set(match(commit)) - set(match(body)))
  print("unintended:", unintended)
  raise SystemExit(int(unintended != ["hiqs-labs/xyz-forge#1340"]))
  PY
  probe_rc=$?
  cat "$TMPDIR/gh1785-code-span.txt"
  exit "$probe_rc"
  ```

  Exit 1. Decisive output:

  ```text
  commit: ['hiqs-labs/xyz-forge#1340']
  ordinary ref: []
  simple code: []
  code-only body: 'Example: ``a ` Closes #1340 ` b``' ['hiqs-labs/xyz-forge#1340']
  unintended: []
  ```

- [Blocker] The group path ships instructions without the candidate-specific report and stop required by #1785. Reuse the range scanner in the existing group workflow, keyed by frozen integration and final aggregate OIDs and verified member heads. The planned read-only mode is one way to do that. A manual procedure can meet “asks” if it produces the same issue/SHA report and requires explicit disposition of unmatched items before either publication option.
  - Observed input: #1785 records batch #1756 publishing `8ddb448cc..34d478c84`, with `2b77bfbce` saying `close #1340/#1333/#1329` while member #1748 said `Refs #1340`. Given this shape, `merge_cleanup.py:3386–3410` only prints generic text and exits 0 before a candidate scan, while `SKILL.md:373–377` only delegates the comparison. The plan at `GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS.md:82–83,116` requires a report on the final range and refusal on an unresolved input or unmatched closure. [Issue #1785](https://github.com/HiQS-Labs/XYZ-forge/issues/1785)
  - Affected scope: Final grouped candidates sent by direct push or aggregate PR.
  - Falsifier: Replay the recorded #1756 shape in a disposable clone and see #1340 and its commit ID before publication, with a refusal or explicit decision request. A member that really closes #1340 clears that finding. Carry intended closures into the aggregate PR's description.

- [Should] Bind the B1 pre-push check to the repair OID, or narrow the documented guarantee to integration publication and explicitly document the intervening PR-branch push.
  - Observed input: For the successful B1 branch `merge_cleanup.py:2649,2683–2692`, the pushed input is `b1["commit"]`. The preceding scan at `:2571–2581` receives the original `info["headRefOid"]`. The B1 resolver creates a new commit at `ledger_merge.py:678–681`. The push helper refreshes and checks the old remote head but sends the new SHA at `merge_cleanup.py:1318–1339`. The actual repaired head reaches the scanner at `:2904`, after that push. `SKILL.md:293` should distinguish these checks.
  - Affected scope: A successful B1 repair followed by a push to the PR branch. The final integration merge still reaches the repaired-head scan.
  - Falsifier: In the existing B1 fixture, inspect the scanned HEAD arguments on either side of a successful repair. A pre-push guarantee holds only if the scan sees the repair OID before the push and stops it when a closer appears solely in the repair commit. An ordinary repair with no new closer should still proceed.

- [Should] Pre-existing issue reporting can use stale closure text. Pass the final eligibility snapshot to the witnessed-merge emitter while preserving the emitter's existing linkage rules.
  - Observed input: A PR initially discovered with body `Refs #1340` and later refreshed with `Closes #1340` at the same pinned head is authorized from `live` at `merge_cleanup.py:2869,2904`. The same landing still passes the discovery row `pr` to `emit_pr_merged` at `:2977–2980`. At `:1501–1509,1535–1543` that row yields no event for #1340.
  - Affected scope: The post-merge `pr_merged` event when the PR title/body changes between discovery and final eligibility, for either merge rung.
  - Falsifier: Supply the two snapshots above to the existing landed-PR fixture. The guard can allow the real closer and the emitter should emit exactly one `pr_merged` event for #1340 from the accepted final snapshot.

- [Should] Reconcile the plan probes and retain commit-bound evidence. The group-mode markers in `GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS.md:102–104` still describe the missing mode. The two added text markers at `:105–106` provide evidence of text presence, so the earlier plan QA disposition about wiring remains open (`gh1785-plan-qa.md`, Reviewer · Round 3). Align the contract to the group decision and use supported probes for the actual enforcement edges as far as practical. The three retained logs lack a `provenance.jsonl` tying the commands to base and candidate revisions as required by `AGENTS.md:131,176`. Retain that record in the PR and redact local home and temporary paths from the retained logs (`gate-gh436-merge-cleanup-green.tail.txt:51–54`, `LESSONS-LEARNED.md:262–265`).
  Evidence presence check: `test -f TESTS-RESULTS/2026-12-04+GH-1785/provenance.jsonl` exited 1 with no output. Direct regex replay of the plan's five markers on their declared paths returned present, absent, absent, present, present (exit 0).

- [Pass] Under the Forge merge-commit policy, clone preparation fetches integration and checks out the PR OID (`merge_cleanup.py:1271–1287`). Preview checks that range before both the B1 and normal preview exits, with the previewed parent's head excluded for a stacked child (`:2571–2581,2667–2675,2844–2868`). Non-B1 execute checks the fetched base and pin using the final eligibility snapshot before `execute_pr_merge`, and repaired execute uses the re-fetched clone and re-pin before the same check (`:2735–2741,2811–2842,2869–2907,2944–2947,650–655`). The local rung checks the actual candidate including its merge message, with verified parents/tree and a lease on the same base (`:1361–1394`). The post-merge reconciliation pushes use script-owned messages (`:2069–2071,3031–3033`).
- [Pass] Ordinary `Refs #N` yields no closer in the probe above. The matcher treats each reference separately, canonicalizes qualified and URL keys, and reads title and body independently (`merge_cleanup.py:1428–1443,1475–1480`). The existing tests distinguish one keyword from a slash continuation and exercise both repository forms and URL normalization (`test/gh534_phase_b_tests.py:478–509,567–589`). [GitHub keyword syntax](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue#linking-a-pull-request-to-an-issue-using-a-keyword)
- [Pass] The suite exercises observable preview, untouched refs, B1 refusal and local-rung refusal (`test/gh534_phase_b_tests.py:478–549,964–977`). The retained base log shows actual failures in those branches (`red-control-base-script.txt:66,82,110,119,130–131`); the candidate log reports five passing checks (`green-closer-tests.txt:92–95`); the gate tail reports 256 passing tests (`gate-gh436-merge-cleanup-green.tail.txt:56–60`). These are Producer results. Test collection uses the existing registry at `validate.sh:96`, `test/gh436-merge-cleanup.sh:11`, and `test/gh436-merge-cleanup.py:1524`. The implementation remains proportionate where it reuses one scanner and keeps the landing check separate from the pre-existing report parser (`merge_cleanup.py:1446–1509`).

Handing off to Producer (claude-a) to fix the matcher, close the group publication gap and disposition the remaining findings.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
