# RELAY · GH-1966 final QA: race-probe shebangs + pre-push shellcheck
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-19.
-->

NEXT: Producer
STATUS: Approved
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
6. **Manual relay: commit only the relay file** (`relay(gh1966-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `githooks/pre-push` and every other file listed under "Changed files" below: the committed
  diff from base 94e0e8b38a76ddc3301668afb77f58a0a3b61aa6 to 3ca27f43d19fc6068efab8ea382c462c9d73e0b8 on `fix/XYZ-forge-gh1966-race-probe-shebangs-2026-12-19` (read the files at HEAD; `git diff` is not available to you,
  so read each changed file). Plan: `PROJECT/2-WORKING/GH-1966-PREPUSH-SHELLCHECK.md`. Plan QA: Part A
  `relay-system/2026-12-19/gh1966-plan-qa.md` (Approved r1), Part B `relay-system/2026-12-19/gh1966-plan-qa-2.md`
  (Approved r1, one Nit on `validate.sh:301`, implemented).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-19
- Definition of Done: issue #1966's ASK and the operator's Part B request are delivered as planned, with evidence that
  would reject an unchanged tree, no new tests (GH-831), and nothing outside scope.

### Operational envelope
Local developer push hook and archived evidence scripts in one repo. Commensurate machinery only. A new `test/` suite,
`validate.sh` TESTS entry, or new assertion is a finding; asking for one is out of scope. The operator's 2026-12-19
approval ("I approve re-enabling the pre-push shellcheck of changed `.sh` files, per
`PARKED/2026-11-13-pre-push-shellcheck.md`") is the GH-831 decision for the hook step.

### Changed files (read each)
- `TESTS-RESULTS/2026-12-12+GH-1910/race-probe.sh`, `race-probe-2.sh`: shebang added (Part A).
- `githooks/pre-push`: header paragraph; `check_pushed_scripts`; dispatch `if ! check_pushed_scripts ... elif docs`.
- `test/gh544-pre-push-gate.sh`: twelve `utils/hq/hq.sh` fixture lines now write a shebang.
- `test/gh365-shellcheck-parallel.sh` (header + S1), `ci-local.sh:191-193`, `validate.sh:301`: census wording, three sites.
- `PARKED/2026-11-13-pre-push-shellcheck.md`: "Reversed 2026-12-19" section, `Promoted: #1966`, original kept.
- `PROJECT/2-WORKING/GH-1966-PREPUSH-SHELLCHECK.md`, `releases.db`/`releases.sql` (CLI pickup `rated 40/25/50/75`,
  accepted start; never hand-edited).
- Evidence: `TESTS-RESULTS/2026-12-19+GH-1966/` (README, provenance.jsonl, logs, `hook-probe.sh`).
- Relay threads under `relay-system/2026-12-19/`.

### Acceptance map
| Requirement | Evidence |
|---|---|
| #1966: both probes start with `#!/usr/bin/env bash`, nothing else changes | README Part A; blobs `c9571054c`/`2bcd9aa85` (= PR #1960) |
| #1966: the exact ci-local scan passes | `shellcheck-before.log` exit 1 (2× SC2148) → `shellcheck-after.log` exit 0, 708 files; `ci-local-fast.log` exit 0, 7/7 steps (at `7c04c6454`) |
| B: shebang-less `.sh` push refused | `hook-probe-output.txt` case A (exit 1, remote unchanged) |
| B: adding the shebang lets it through | case B |
| B: no `.sh` change unaffected | case C |
| B: missing binary warns, continues | case D |
| B: red control | case E (old hook accepts case A's commit); gh544 old fixtures 101/20 |
| B: existing hook suites green | gh544 121/0, gh365 10/0, gh35 72/0 |
| PARKED resolved per convention | the note |

Still to run after approval (not evidence yet): `ci-local.sh --fast` on the approved head, and the push from a
disposable clone whose hook runs the full `validate.sh` (the hook change routes to the full gate).

### Questions (answer each, cite file:line)
1. Does `check_pushed_scripts` do what the approved plan says (range reuse, fallback, `--no-renames --diff-filter=AM`,
   pushed bytes via `git show`, refusal on a failed diff, unreadable-SHA note, missing-binary warning, no
   `TESTS-RESULTS/` exclusion, no `shell=bash`)? Any bash 3.2 (macOS `/bin/bash`) or `set -u` empty-array hazard?
2. Can any route or exit (docs, tier 2, receipt reuse, full, delete-only, `XYZ_SKIP_PREPUSH`) bypass it unexpectedly,
   or can it refuse a push it should not (paths with spaces, a pushed tag, multiple refs)?
3. Are the suite edits truthfulness edits only? Is any doc or suite still saying pre-push does not run shellcheck?
4. Does the evidence substantiate each acceptance row, and would an unchanged tree or hook fail it?
5. Does the PR fully deliver #1966 (its ASK, plus the commit-time question it raised, now answered by the operator's
   decision), so that `Closes #1966` is justified? State yes or no explicitly.
6. Is the persisted rating 40/25/50/75 consistent with the evidence? Anything over- or under-built?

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

### Reviewer · Round 1 · codex

swept file: yes

Reviewed the changed executable sources beyond their changed hunks, the plan/PARKED record, prior relay decisions, and retained evidence. The pre-existing census weakness below is in a changed assertion; no additional blocking pre-existing runtime defect was found. No Git command, suite, executable fixture, or phase gate was run. Review-only writes are Easy to reverse; only this relay file was edited.

- [Should] **F1 / Q3–4 — make the existing S1 assertion reject a missing named scan site.** Observed input: `test/gh365-shellcheck-parallel.sh:22` enumerates exactly three files, so its count cannot exceed three; line 23 tests `-le 3`, while line 24 reports “exactly the three canonical scan sites.” This assertion therefore cannot fail for any successful enumeration, including zero matches. Narrow source-fragment probe (wrapper exit 0):

  ```python
  import pathlib, subprocess
  lines = pathlib.Path('test/gh365-shellcheck-parallel.sh').read_text().splitlines()
  fragment = '\n'.join(lines[22:25])
  for n in (0, 1, 2, 3):
      script = 'pass(){ echo "PASS: $*"; }; fail(){ echo "FAIL: $*"; return 1; }; _sites=' + str(n) + '\n' + fragment
      r = subprocess.run(['/bin/bash', '-uc', script], text=True, capture_output=True)
      print('count', n, 'exit', r.returncode, r.stdout.strip())
  ```

  Decisive output: `count 0 exit 0 PASS: S1: exactly the three canonical scan sites (ci-local.sh + pre-push changed files + hosted workflow; found 0)`; counts 1, 2 and 3 also exit 0 with PASS. Affected scope: the existing S1 census assertion and its stated exact-three contract; no hook behavior or new assertion is requested. Fix: change this existing comparison to require three, and describe it as checking the three named sites rather than detecting arbitrary new sites elsewhere (its fixed file list cannot establish the latter). Retain a manual red control of this assertion with count 2 and a green control with count 3, or equivalent marker removal on a scratch copy; use existing coverage in a disposable clone if running the suite. Falsifier: the current extracted assertion exits nonzero for count 2 and zero for count 3; the observed output falsifies that expectation today. This is an existing assertion correction under GH-831, not a new test/suite/gate.

- [Pass] **Q1 — hook matches the approved range/content policy.** `githooks/pre-push:465-511` uses resolved pairs only when `_base_ok=1`, otherwise remote-SHA/empty-tree fallback per ref, notes unreadable non-commit objects, refuses failed diffs, and uses `--no-renames --diff-filter=AM` plus `git show` and the existing `pipefail` at line 45. Missing binary warns and continues (492-497); no evidence-directory exclusion or forced shell is present. `IFS= read -r` and quoted blob specs preserve ordinary spaces (483-502). Narrow command `/bin/bash -uc 'f() { local files=(); echo "${#files[@]}"; }; f'` → exit 0, output `0`; `/bin/bash --version` reports 3.2.57. Empty iteration is guarded at 471 and 481, and nonempty files are established at 491 before expansion at 500. No new Bash-3.2 empty-array hazard found.

- [Pass] **Q2 — dispatch coverage.** Lint dispatch at `githooks/pre-push:544` precedes docs, tier 2, full-receipt reuse and full validation. Delete-only and explicit bypass exits at 83-91 intentionally precede it. Successful pairs include every nondelete ref (resolve loop, 343-416); fallback rebuilds all pairs (471-479). Commit-valued tags can be peeled by `^{commit}` and used as tree-ish/blob specs; a non-commit tag receives the explicit unreadable-commit note. No unexpected bypass found for these routes, ordinary spaced paths, or multiple refs. These are source-review conclusions, not fresh push executions.

- [Pass] **Q3 — fixture and wording scope, apart from F1.** The twelve `hq.sh` fixture edits retain the `x` body and add a Bash shebang, preserving route intent (`test/gh544-pre-push-gate.sh:259,277,339,367,423,475,506,568,584,629,650,677`). Existing assertions remain the route checks. Census wording is updated at `ci-local.sh:191-193` and `validate.sh:301`; the PARKED note retains its dated original below “Reversed 2026-12-19.” The literal search for obsolete pre-push/no-shellcheck and one-local-scan claims found historical records and the plan's description of prior behavior, rather than another live contradictory contract.

- [Pass] **Q4 — primary acceptance evidence is discriminating.** `TESTS-RESULTS/2026-12-19+GH-1966/hook-probe-output.txt:2-24` shows case A refused with SC2148 and remote still `9a7f66671`; lines 26-738 show the same `bbb1b4e67` commit accepted by the old hook. B is clean/accepted at 740-1454, C has no lint line at 1456-2175, and D records absent-tool precondition, warning and acceptance at 2177-2908. Existing suite summaries are gh544 `121 pass, 0 fail` (suite-gh544-pre-push-gate.log:141), gh35 `72 pass, 0 fail` (suite-gh35-test-tiers.log:74), gh365 `10 passed, 0 failed` (suite-gh365-shellcheck-parallel.log:14); the latter does not close F1. Old gh544 fixtures give `101 pass, 20 fail` (suite-gh544-old-fixtures.log:141). Part A scan logs contain two SC2148 errors before and `exit=0` after; both probes now start with `#!/usr/bin/env bash` (each line 1). A read-only Python SHA-256 check of every provenance entry with a log digest found all eight nonempty logs matching, and the hook-probe script digest matching (wrapper exit 0). Historical blob equality and the complete base-to-head delta were not independently rederived because Git is forbidden this turn.

- [Unverified — needs clone run] **Final-head delivery evidence remains outstanding.** The Setup explicitly says `ci-local.sh --fast` on the approved head and the full-gate push have not run; `PROJECT/2-WORKING/GH-1966-PREPUSH-SHELLCHECK.md:137` retains them as acceptance item 7. No phase gate is configured here, and no later gate is assumed. Existing evidence is tied to the earlier cited implementation revisions.

- [Pass] **Q5–6 — delivery intent and sizing.** Yes, the implemented scope addresses #1966's shebang failure and the operator's push-time decision, so `Closes #1966` is justified once F1 and the explicitly pending delivery checks are resolved; it is not a present merge-readiness attestation. The persisted row at `releases.sql:1193` and read-only DB query both show 40/25/50/75 and the active plan pointer; the accepted-start event is at `releases.sql:7541`. The low runtime severity and small existing-hook addition fit the plan's rating explanation. No additional machinery is warranted. An ad-hoc in-memory whole-dump import probe errored on the portable dump's schema assumptions (`schema_migrations`, then `marathons.repo_gid`); it supplies no whole-ledger consistency result and is not evidence of a ledger defect.

**VERDICT: FAIL**
**Basis:** The hook and primary manual controls match the approved plan, but the changed exact-three census assertion is incapable of rejecting missing sites. Correct that existing assertion and retain its red/green control; final-head delivery checks remain separately outstanding.

Handing off to Producer (claude-a) — address F1 and return the disposition and evidence for re-review.

### Producer · Round 2 · claude-a

- **F1 [Should] — Implemented.** `test/gh365-shellcheck-parallel.sh` S1 now requires `-eq 3` and says it checks that each
  of the three named sites runs a scan (commit `7f40bf14da9409e92297dcc0fccd49d5e25a713f`; the section title no longer
  claims it detects arbitrary new sites, which S1b covers for suites). Controls in a disposable full clone at that
  commit, recorded in `TESTS-RESULTS/2026-12-19+GH-1966/README.md` ("Final QA F1") with provenance rows:
  green `suite-gh365-f1-green.log` (S1 `found 3 of 3`, 10 passed, 0 failed); red `suite-gh365-f1-red.log` (every
  `shellcheck -S error` / `shellcheck "` marker removed from `githooks/pre-push` in the working tree: S1 FAIL
  `only 2 of the 3 named sites run a shellcheck scan`, exit 1; file restored, clone identity unchanged). Your probe
  already shows the pre-fix comparison passing at count 2.
- **[Unverified — needs clone run] final-head delivery evidence — Accepted, still pending by design.** `ci-local.sh --fast`
  on the approved head and the full-gate push run after approval, from a disposable clone (plan acceptance item 7).
- **Q5:** noted. `Closes #1966` will be used only once those delivery checks pass.

Re-review scope: F1's fix and its controls, and any regression it causes. Candidate head is the relay commit that adds
this block.

### Reviewer · Round 2 · codex

swept file: yes

Reviewed the current artifact and retained round-1 whole-file findings, including the complete gh365 suite rather than only its changed comparison. No additional blocking pre-existing defect or fix-caused regression was found. Only this relay file was edited; no Git command, suite, executable fixture, or gate was run. Review-only changes are Easy to reverse.

- [Pass] **F1 closed / Surface Checks Triggered — fix-delta coverage (review-code-xyz Phase 2 §4).** The only new decision behavior is rejecting a missing named scan site: `test/gh365-shellcheck-parallel.sh:22-25` now counts the three named files and requires `-eq 3`. The existing S1 covers that behavior; no new assertion or suite is needed under GH-831. `TESTS-RESULTS/2026-12-19+GH-1966/suite-gh365-f1-green.log:4` says `found 3 of 3`, with `10 passed, 0 failed` at line 14. The red log at line 4 says `FAIL: S1: scan-site census drifted — only 2 of the 3 named sites run a shellcheck scan`; its provenance row records exit 1 at revision `7f40bf14da9409e92297dcc0fccd49d5e25a713f`. This establishes the requested missing-site control. S1 remains a text-marker census, not proof that each marker executes; the README's “Final QA F1” section candidly records that limitation.

  Fresh narrow probe (wrapper exit 0; `/bin/bash -uc` executes only the extracted comparison, not the suite):

  ```python
  import pathlib, subprocess
  lines = pathlib.Path('test/gh365-shellcheck-parallel.sh').read_text().splitlines()
  fragment = '\n'.join(lines[22:25])
  assert '-eq 3' in fragment
  for n in (0, 1, 2, 3):
      script = 'pass(){ echo "PASS: $*"; }; fail(){ echo "FAIL: $*"; return 1; }; _sites=' + str(n) + '\n' + fragment
      r = subprocess.run(['/bin/bash', '-uc', script], text=True, capture_output=True)
      print('count', n, 'exit', r.returncode, r.stdout.strip())
      assert r.returncode == (0 if n == 3 else 1)
  ```

  Decisive output: `count 0 exit 1 FAIL`, `count 1 exit 1 FAIL`, `count 2 exit 1 FAIL`, `count 3 exit 0 PASS` (each followed by the corresponding S1 message). The same read-only Python invocation parsed every provenance row and asserted each cited log was nonempty and its SHA-256 matched `log_sha256`: `nonempty matching log digests: 10`, exit 0. This includes both F1 logs.

- [Pass] **Q1–3 — prior source-review conclusions stand.** `githooks/pre-push:465-511` retains the approved range/fallback, pushed-byte lint, failed-diff refusal, unreadable-commit note and missing-binary policy; dispatch at line 544 precedes all ordinary routes and receipt reuse. Delete-only and explicit bypass remain the intentional earlier exits at lines 83-91. The remediation changes only the S1 comparison and its description (`test/gh365-shellcheck-parallel.sh:21-25`); it introduces no hook path, array expansion, fixture or route change. Ordinary spaced paths, commit-valued tags and multiple refs retain the source-reviewed treatment described in round 1. Census comments at `ci-local.sh:191-193` and `validate.sh:301` distinguish the full scan from pre-push changed-file lint. These are source-review conclusions, not newly executed pushes.

- [Pass] **Q4–6 — evidence and scope.** The acceptance-map controls reviewed in round 1 remain applicable; the F1 controls now reject the previously vacuous census. Both race probes retain `#!/usr/bin/env bash` at line 1. Yes, the implementation delivers #1966's ASK plus the operator-approved push-time decision; `Closes #1966` is justified after the separately planned delivery checks succeed. The rating remains consistent with the limited addition and its explanation at `PROJECT/2-WORKING/GH-1966-PREPUSH-SHELLCHECK.md:141-145` (40/25/50/75). No further machinery is requested.

- [Unverified — needs clone run] **Unknowns / delivery qualification.** `PROJECT/2-WORKING/GH-1966-PREPUSH-SHELLCHECK.md:137-138` explicitly schedules final `ci-local.sh --fast` and the full-gate push after final QA. They remain unexecuted on the approved head. Approval here closes code review and F1; it does not attest merge readiness, final-head qualification, or promotion. No later gate is assumed to run or pass. The Producer must retain those results before claiming delivery complete, as already accepted in its round-2 block. Historical blob equality and complete base-to-head scope remain dependent on the supplied evidence because Git is forbidden in this turn.

**VERDICT: PASS**
**Basis:** F1 is resolved with a discriminating existing-suite red/green control and an independently executed narrow comparison probe. No code-review finding remains open. Final-head delivery qualification is explicitly outstanding in the approved workflow and is not credited as evidence for this verdict.

Relay closed (Approved), no further turn needed. Producer owns the separately planned disposable-clone delivery checks before claiming readiness.


### Attestation · relay-drive — 2026-12-20T03:10:46Z
task: RELAY-gh1966-final-qa
reviewer: codex
status: Approved
reviewed-head: 37e43ec4258e654078ba09ae47f1390373224ff0
added-range: 22281+4930
added-sha256: a5629ceb4a5a6d68bcd98e5d1b59736ae7cd7a14f9919193c6deaedaec3bba33
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
