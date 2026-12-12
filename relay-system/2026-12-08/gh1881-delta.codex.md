# RELAY · GH1881 post-approval delta QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-08.
-->

NEXT: Producer
STATUS: Approved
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
6. **Manual relay: commit only the relay file** (`relay(gh1881-delta.codex): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `TESTS-RESULTS/2026-12-08+GH-1881/replay.sh` and `TESTS-RESULTS/2026-12-08+GH-1881/redsmoke.sh`
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-08
- Definition of Done: the post-approval delta (final QA approved `f13af3066`, thread `relay-system/2026-12-08/gh1881-final.codex.md`) only replaces BSD-only `sed -i ''` with portable `sed -i.bak … && rm -f <file>.bak`, without changing what the scripts do.

Scope: the delta is commit 54422e920 only: `git diff f13af3066..54422e920` (6 lines, two evidence scripts). Context: the push-hook full gate on f13af3066 ran every suite green except `test/gh204-sed-portability.sh`, which scans executable files tree-wide and listed these four call sites. Code (`d9cffd1e2`) is unchanged. Re-run in the disposable verify clone: the scope replay output is byte-identical to the committed `scope-replay.txt`, and the red/smoke output is identical except for pytest timing.

Operational envelope: evidence-script portability fix only. Restricted delta review: verify this diff and any regression it directly causes; declare `swept file: no` with that scope reason. Do not run test/*.sh or pytest here. You may run `rg -n "sed -i ''" TESTS-RESULTS/2026-12-08+GH-1881` and read `test/gh204-sed-portability.sh` to confirm what it accepts.

Questions:
1. Is each replacement semantically identical on BSD and GNU sed (including the `1a\` append in redsmoke.sh and the two-expression `-e` call in replay.sh)?
2. Does each `rm -f <file>.bak` target exactly the backup that sed created, so no backup is left behind to perturb the later `git diff`/`commit -a` steps?
3. Would `test/gh204-sed-portability.sh` now accept these files?

Write `VERDICT:` and `Basis:` as plain lines. On approval, close the token with `tick done`.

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

swept file: no

The Setup limits this review to commit 54422e920 and regressions caused by its four sed replacements.

- [Pass] The only changed tree entries from f13af3066 to its direct child 54422e920 are the two script blobs. The seeded files match those blobs byte for byte. Reversing just the sed option and its cleanup reproduces the parent bytes, with file modes and all other tree entries unchanged. See TESTS-RESULTS/2026-12-08+GH-1881/replay.sh:12–13,20,26 and TESTS-RESULTS/2026-12-08+GH-1881/redsmoke.sh:8–10. The read-only object comparison in python3 -B "$TMPDIR/gh1881-delta.probe" exited 0 and reported “seeded bytes match 54422e920; reversing only sed option and cleanup restores f13af3066” for both scripts.
- [Pass] The same probe ran just the four old and new sed fragments on scratch copies with macOS /usr/bin/sed. Each reported “old/new exit 0; byte-identical expected edit”. It exercised both -e substitutions at replay.sh:12–13 and checked that redsmoke.sh:8–10 inserts exactly import fractions at line 2. The GNU sed manual documents the attached -i suffix, ordered -e expressions, and the backslash-newline append form. This supports the GNU behavior by inspection. [GNU sed invocation](https://www.gnu.org/software/sed/manual/sed.html#Command_002dLine-Options), [GNU sed script commands](https://www.gnu.org/software/sed/manual/sed.html#sed-commands-list).
- [Pass] The same probe ran the new edit and cleanup separately for each site. Each suffix backup was byte-identical to its input, and cleanup exited 0 with the backup absent and the edited file unchanged. The paths are ruff.toml.bak at replay.sh:13,26, utils/py/swarm_preflight.py.bak at replay.sh:20, and utils/py/fuzz_inputs.py.bak at redsmoke.sh:10. GNU sed uses exactly the input filename plus the suffix when the suffix has no asterisk. Each cleanup is placed before the later diff or commit. [GNU sed suffix rules](https://www.gnu.org/software/sed/manual/sed.html#Command_002dLine-Options).
- [Pass] The two files clear the residual call-site check in test/gh204-sed-portability.sh:77–99. Its content probe uses the same -i.bak option at lines 33–41. The scoped command rg -n "sed -i ''" TESTS-RESULTS/2026-12-08+GH-1881 exited 1 with no matches.
- [Unverified — needs clone run] This turn did not execute the complete GH-204 gate or either replay script. The Setup records the Producer’s disposable-clone replay. GNU sed was unavailable locally, so the GNU assessment uses its documented syntax.

VERDICT: PASS
Basis: The pinned delta changes only the four in-place edit options and their cleanup. The scoped macOS probe preserved the expected edit bytes at every site and removed each backup. GNU sed documents the same option, edit syntax and backup naming, and neither script matches the portability gate’s residual check. Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-08T21:26:59Z
task: RELAY-gh1881-delta
reviewer: codex
status: Approved
reviewed-head: 11eebebb7c0164d4b7a04499ccaed9d462906b5b
added-range: 10293+2920
added-sha256: 4165850bc4b39b742f0a4d48a56bbdae5a9ae086d31398259929954c97c28f38
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
