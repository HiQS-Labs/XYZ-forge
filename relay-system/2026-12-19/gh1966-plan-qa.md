# RELAY · GH-1966 plan QA: shebangs for GH-1910 race probes
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-19.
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
     When re-reviewing remediation changes (rounds 2+), also apply `review-code-xyz` Phase 2 §4 (resolve from repo root: `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`): ask what new behavior the fix introduced and which named test (or target-repo equivalent under GH-831) covers it, flag folded coverage and any `"0 net-new tests"` outcome where no test named for that behavior turns red under mutation (wherever target-repo test policy permits/requires named tests), and verify Producer-supplied red-control evidence without running forbidden suites inside a driven relay worktree.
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
6. **Manual relay: commit only the relay file** (`relay(gh1966-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: the plan below (this section). Read-only inputs: `ci-local.sh` (`shellcheck_tracked`),
  `utils/ci-route.sh:65`, `TESTS-RESULTS/2026-12-12+GH-1910/` (all files), `PARKED/2026-11-13-pre-push-shellcheck.md`,
  `TESTS-RESULTS/2026-11-13+GH-1455/` (the precedent fix's evidence layout), `AGENTS.md` (*No new tests*, GH-831).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-19
- Definition of Done: the plan is grounded, complete for issue #1966's ASK, minimal, and its acceptance checks
  would reject an unfixed tree. Grade against the operational envelope below.

### Operational envelope
Local developer gate hygiene in one repo. The change is two lines in two archived evidence scripts. Machinery,
checks and prose must stay commensurate with that. No new `test/` suite, `validate.sh` entry, hook step or gate
(AGENTS.md *No new tests*, GH-831); asking for one is out of scope.

### Plan (GH-1966)
**Problem (observed).** `bash ci-local.sh --fast` runs `shellcheck_tracked` (`ci-local.sh:199-201`:
`git ls-files -z -- '*.sh' | xargs -0 -P 4 -n 1 shellcheck -S error`). On base `94e0e8b38` (origin/development,
2026-12-19) with shellcheck 0.11.0 that scan exits 1 with exactly two findings, both SC2148 at line 1 (`set -eu`, no
shebang): `TESTS-RESULTS/2026-12-12+GH-1910/race-probe.sh` (added `5a62371cd`) and `race-probe-2.sh` (added
`95303f48c`). 708 tracked `.sh` files scanned, 87 under `TESTS-RESULTS/`; no other file fails. Hosted CI misses it
because `utils/ci-route.sh:65` routes `TESTS-RESULTS/*` as docs, so its shellcheck steps are skipped.

**Change.** Insert `#!/usr/bin/env bash` as a new line 1 of both files. Nothing else in either file changes; mode
stays 100644. Both scripts are run as `bash race-probe.sh <seed>` per `TESTS-RESULTS/2026-12-12+GH-1910/README.md:10`,
so a bash shebang matches their recorded invocation. `provenance.jsonl` there lists file names only (no hashes), so no
recorded digest goes stale.

**Evidence (manual check, no new test).** New `TESTS-RESULTS/2026-12-19+GH-1966/` with README, `provenance.jsonl`
and logs, mirroring `TESTS-RESULTS/2026-11-13+GH-1455/`:
1. Red control: the exact scan on the unfixed base → exit 1, two SC2148 (these two files only).
2. After: the same scan on base + fix → exit 0, no findings, same file count.
3. `bash -n` on both files passes; `git diff` shows only the two added lines; modes unchanged.
4. Then `bash ci-local.sh --fast` once in a disposable full clone to confirm the step goes green in its real home.

**Overlap with open PR #1960 (decision to review).** Open, non-draft PR #1960 (`fix/...gh1949-scan-clones-lsof-smb-hang`,
a merge-cleanup fix) already adds the same two shebangs as an incidental change. Plan: still ship this as its own
small PR, because #1966 asks for it and the local qualifying scan stays red for every other branch until #1960
lands, and #1960 is a larger full-gate change on a different seam. Containment: make the resulting blobs
byte-identical to #1960's (`2bcd9aa85` for race-probe-2.sh, `c9571054c` for race-probe.sh) so either PR merges
cleanly after the other. Acceptance includes comparing the blob IDs. Alternative rejected: wait for #1960 (leaves
the gate red for an unknown time and couples an unrelated fix to a review in progress). Do not touch #1960.

**Lane.** Not `/express`: it lands by fast-forward to `development`, and this task must stop at a ready PR.

**Intake and rating.** Issue #1966 exists. Same treatment as precedent #1457 (GH-1455): a ≤2-line fix under the
ROUTER trivial-edit exemption, so no capture doc and no roadmap row; the rating is reported in the PR and closeout
only: **pri 30 / sev 20 / appeal 50 (neutral, no user preference) / effort 95**. Severity: no runtime behaviour breaks,
but the local qualifying scan exits 1 and its summary hides other steps' state. Priority above the GH-1455 report-only
rating (25) because of recurrence: shebang-less evidence scripts added on development after the GH-1455 fix are
`issued-probe.sh` (2026-12-03, fixed by #1862) and these two (2026-12-12), plus one non-shebang SC1073
(`walk_a3_a7.sh`, 2026-12-05, also #1862). Last-14-day window (12-05..12-19): 2 commits introducing 3 failing
files; preceding window (11-21..12-05): 1 file. Counted from `git log --diff-filter=A`; coverage limited to
files still tracked.

**Recommendation only (not built).** `PARKED/2026-11-13-pre-push-shellcheck.md` paused a pre-push scan of changed `.sh`
files and set its own revisit trigger: "A third shebang-less script lands after the GH-1455 fix". That trigger is now
met (issued-probe.sh, race-probe.sh, race-probe-2.sh). The PR body and closeout will say so and point at the note's
"Cheapest form if revisited"; the decision stays with the maintainer. No change to `githooks/`, `ci-route.sh` or the
PARKED note in this PR.

**Non-goals.** Commit-time check; `ci-route.sh`; any other file under `TESTS-RESULTS/2026-12-12+GH-1910/`; PR #1960;
CHANGELOG (default `CHANGELOG_WRITES` leaves PR branches off it).

**Rollback.** Revert the commit; the two files return to their old bytes.

### Questions (answer each, cite file:line)
0. **Paraphrase first, before reading any source file:** write 2–5 sentences under **What this proposes** and under
   **How the existing system works, per this document**, plus a short **What it's not**. Then read the sources.
1. Are the plan's factual claims grounded (the scan command, the routing line, the files' line 1, the invocation in the
   GH-1910 README, no hash pins)? Cite anything wrong.
2. What prevents an unchanged, unfixed tree from being reported as delivered? Is the red control (1) plus the after
   scan (2) and blob comparison enough, and is anything missing from the acceptance list?
3. Is shipping a separate PR despite #1960's identical hunk sound, and is the byte-identical blob containment correct
   (would both merge cleanly in either order)?
4. Is the rating and recurrence count supported, and is reading the PARKED note's trigger as met fair?
5. Anything over-built or under-built for a two-line fix?

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes, directly caused
regressions, and policy-appropriate named-test/red-control coverage for new behavior introduced by
those fixes per `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`;
declare `swept file: no` with the scope reason. A serious newly noticed defect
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
Add a Bash shebang to each of the two archived GH-1910 race probes, preserving every other byte and their modes. Publish a separate small PR with manual before/after evidence, compare its resulting blobs with the overlapping PR, and recommend that the maintainer revisit the parked check.

**How the existing system works, per this document**
The local fast gate scans all tracked shell scripts with ShellCheck at error severity, so archived evidence scripts can fail it. Hosted routing treats those evidence paths as docs and skips the corresponding check. The probes were recorded as Bash invocations, and their provenance records reportedly name files without pinning digests.

**What it's not**
A new gate, runtime change, routing change, or authorization to land the PR.

swept file: yes

VERDICT: PASS
Basis: The plan meets the issue's two-line ASK and provides a falsifiable acceptance path without new machinery. Approval is for the plan; disposable-clone execution and final implementation QA remain outstanding. No blocking pre-existing defect found in the complete plan or the archived probe bodies within this shebang-only scope.

- [Pass] Q1 — Grounded fix. `ci-local.sh:199-201` scans tracked `.sh` files at error severity; its actual width is `${XYZ_SHELLCHECK_JOBS:-4}`, so the plan's literal `-P 4` is the default expansion. `utils/ci-route.sh:65` classifies these paths as docs; `.github/workflows/ci.yml:306-318` skips ShellCheck setup/scan for docs-only changes. Both probes start with `set -eu` (`race-probe.sh:1`, `race-probe-2.sh:1`, under `TESTS-RESULTS/2026-12-12+GH-1910/`). That directory's `README.md:10,21` supports Bash use for the original and derived probe; `provenance.jsonl:1` names files without digests.
- [Pass] Q2 — The red/after pair, unchanged file census, exact two-line diff, modes and blob comparison together reject an unfixed tree (plan Evidence steps 1–3 and Overlap acceptance). A green syntax check alone would not. The planned real fast-gate run is appropriate additional integration evidence, not assumed to happen after this relay. Retain commands, revisions, tool version, actual exit codes and logs in the promised provenance, following `TESTS-RESULTS/2026-11-13+GH-1455/provenance.jsonl:1-3`. Full tracked census and `ci-local.sh --fast`: [Unverified — needs clone run]; neither was executed here.
- [Pass] Narrow static red control: ran Python `subprocess.run(['shellcheck','-S','error','-'], input=data, capture_output=True)` on each complete existing file, then on `b'#!/usr/bin/env bash\n' + original_bytes`; both before runs exited 1 with `In - line 1: set -eu` and `SC2148 (error): Tips depend on target shell and yours is unknown`; both after runs exited 0 with empty diagnostics. `subprocess.run(['bash','-n'], input=proposed_bytes, capture_output=True)` exited 0 for each. ShellCheck `--version` exited 0, version 0.11.0. No script body was executed and no source file was written. Inputs: the two cited line-1 files, each read in full.
- [Pass] Q3 — Separate delivery is reasonable while [PR #1960](https://github.com/HiQS-Labs/XYZ-forge/pull/1960) remains open/non-draft (connector read this turn, head `8b0de0943aeea335d53fd909a0c93d7b3638f858`); its diff contains the identical added headers and its body calls them incidental. Computed proposed Git blob IDs without invoking Git: `hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()` returned `c9571054c6c36336f0c66d62ce3accf2076f301a` and `2bcd9aa859850e7e301a6afd85ef8e1cf64bc76e`; both existing modes were `0o644` (Python probe exit 0). These match the plan's prefixes. Identical resulting blobs avoid conflicts for these two paths in either merge order; they do not promise that all of #1960 merges cleanly, whose live metadata currently says `mergeable: false`.
- [Pass] Q4/Q5 — The rating is a reasonable judgment for a reversible local-gate defect; the manual evidence layout extends the existing GH-1455 precedent (`README.md:3-17`) and stays proportionate. The parked trigger is fairly read as met: `PARKED/2026-11-13-pre-push-shellcheck.md:35-38` names the third script, `TESTS-RESULTS/2026-12-05+GH-1858/baseline-lint.txt:1-10` records the earlier issued-probe SC2148, and the static control above witnesses two more. Recommendation-only respects the operator-owned decision at the parked note's line 38. No new gate or suite is warranted here.
- [Nit] Optional reporting correction before publication: the exact recurrence commit count is not established. Plan lines 125–126 say “2 commits introducing 3 failing files”, but its Problem section assigns the two race probes to distinct commits, and `TESTS-RESULTS/2026-12-05+GH-1858/baseline-lint.txt:15-28` already records the third file failing a week earlier. GitHub commit reads confirmed separate additions in [5a62371cd](https://github.com/HiQS-Labs/XYZ-forge/commit/5a62371cd03310d7b19536e07023f46bbdf4de8b) and [95303f48c](https://github.com/HiQS-Labs/XYZ-forge/commit/95303f48c7a58d64727909a28f29ff330d978266). Say “3 files” without the commit count, or retain the exact history query/output and distinguish introducing commits from integration/merge commits. Use non-overlapping date intervals if publishing the adjacent-window comparison. This does not affect the fix, acceptance, or trigger decision; the full history census and prior rating 25 were not independently reproduced in this no-Git turn.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-20T02:32:38Z
task: RELAY-gh1966-plan-qa
reviewer: codex
status: Approved
reviewed-head: 10478199f021db4f576a128e46b2a13937692df8
added-range: 15413+5529
added-sha256: 145c353cfa73bcbd251d62a2782a1efa04d7dcef546be185aa79c0cc1621e803
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
