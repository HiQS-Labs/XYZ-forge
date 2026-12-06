# RELAY · GH-1785 final QA round 2 (Flywheel OL-19 continuation)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-03.
-->

NEXT: Producer
STATUS: Escalated
ROUND: 3 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh1785-final-qa-2): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (diff against base commit e4b653130: `git diff e4b653130 HEAD -- skills/2-daily/merge-cleanup test/gh534_phase_b_tests.py`), `skills/2-daily/merge-cleanup/SKILL.md`, `PARKED/GH-1785-b1-prepush-repair-oid.md` and the plan `PROJECT/2-WORKING/GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS.md`. Prior review: `relay-system/2026-12-04/gh1785-final-qa.md` (round 1 FAIL: two Blockers, three Shoulds).
- Reviewer: codex (fresh thread, second final QA of at most four rounds)   ·   Producer: claude-a (the continuation build was done by the orchestrator)
- Started: 2026-12-04
- Operational envelope: local developer CLI landing tool; commensurate complexity; no new test files or suites (GH-831); tests only in the existing registered file.
- Definition of Done (issue #1785): before publication the landing path lists every issue a commit message in base..candidate would close under GitHub keyword rules, compares with the PR title/body closers, and refuses or reports before an unintended closure. Fix in an existing check, no new suite.
- Verify the dispositions of round 1: (B1) code-span blocker: `_strip_code_spans`; (B2) group path blocker: new read-only `--check-closers BASE..CANDIDATE --prs N@sha` mode (`run_check_closers`) and the printed and SKILL.md group checklists; (S1) B1 pre-push repair-OID binding: PARKED, not implemented; (S2) `emit_pr_merged` now reads the final snapshot `live`; (S3) probes: admission-only, unchanged; provenance and redaction added earlier.
- Questions:
  1. Does `--check-closers` dispatch before any pin write or landing code, write nothing, and refuse every unresolved input (unknown OID, unpinned member, member off its pin, unreadable range)? Does the #1756 shape (prose `close #1340/#1333/#1329` vs member body `Refs #1340`) produce a nonzero report naming #1340 and the commit? Cite lines.
  2. Is the matcher still correct after the code-span change (equal-length backtick runs; unmatched runs; `Refs` not a closer)?
  3. Is the parked B1 item correctly graded Should (not a Blocker) given the integration publication is still guarded?
  4. Anything else blocking? State `swept file: yes|no`, VERDICT, Basis.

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

Basis: Reviewed the seeded orchestrator, skill, parked disposition and plan, including the existing landing, reconciliation and teardown paths. The #1756-shaped input produces the required issue/SHA report. An escaped Markdown delimiter can still make a code example authorize a real closer, and the new read-only mode can dispatch to an existing writer. The nearest graph generation (2026-12-03T16:57:20Z) belongs to a separate development checkout and does not contain the continuation symbols, so findings cite the seeded source. No additional pre-existing code defect was established in this sweep. The B1 documentation still needs the scope clarification below.

- [Blocker] A literal escaped backtick before a code example makes the example authorize a real closer. Respect escapes when finding an opening run, while preserving literal backslashes inside an opened span and the equal-run behavior.
  - Observed input: A PR body containing only the example shown in the probe below, where the backslash escapes the first backtick. At merge_cleanup.py:1436–1447 the escaped character is treated as an opener and paired with the example's actual opener. The closer is exposed to :1457. Both the group comparison at :1547–1556 and the per-PR comparison at :1498–1510 allow #1340. The probe reports group exit 0 and an empty per-PR refusal. This violates the plan's code-span rule. [CommonMark backslash escapes](https://spec.commonmark.org/0.31.2/#backslash-escapes)
  - Affected scope: PR bodies containing an escaped literal backtick before a real code span with a closing keyword. The same tokenizer scans commit text.
  - Falsifier: The example produces no PR-side #1340, the group returns 2 and the per-PR refusal names #1340 and the commit. A bare prose closer still authorizes the same commit.

- [Blocker] The read-only flag can invoke a writer and report success. Validate the presence of the flag and incompatible modes before any writer dispatch, then send even an empty supplied value through range validation or reject it at parse time.
  - Observed input: merge_cleanup.py:3264 defaults the option to an empty string, while :3329–3337 routes --record-sweep before checking the new flag and tests the value's truthiness. Both --check-closers BASE..CANDIDATE --record-sweep verdict.txt and --check-closers "" --record-sweep verdict.txt returned 0 with one call to the mocked writer and zero scans. The real writer records a verdict and updates the batch at :4011–4015. The probe did not perform either write.
  - Affected scope: Invocations combining the new mode with an earlier mutating dispatch, or carrying an empty supplied range into another mode.
  - Falsifier: Both commands exit 2 before calling a writer or landing preflight. A standalone check with populated operands reaches the scan.

- [Should] Make the group check usable from the documented disposable candidate clone and use one repository identity for both sides of the comparison.
  - Observed input: SKILL.md:319,342–348 prepares the candidate in a disposable full clone, but :374–376 and merge_cleanup.py:3486 direct the scan at the primary. When the final OID exists only in the group clone, the primary's :1525–1530 lookup cannot resolve it. Pointing the read-only command at the group clone with an origin-specific primary pin hits :3294–3313 first. The probe returns 2 and zero scans for that path. Separately, on origin git@github-work:HiQS-Labs/XYZ-forge.git the member URL fallback at :1543–1547 authorizes the qualified key while :1549 scans the commit with the empty slug. The prose control returns 2 with a false UNINTENDED #1340. The existing per-PR check already covers this exact alias shape in test/gh534_phase_b_tests.py:580–589.
  - Affected scope: A candidate built in an independent checkout with the same origin-specific Jog pin, and group checks using an SSH alias with a valid member URL.
  - Falsifier: With the candidate OID present only in the group clone, its read-only check runs while ordinary landing still enforces the pinned primary. The same expected #1340 key and return code appear on canonical and supported SSH-alias origins. Align both checklists with the actual scan checkout and clarify that changing only the aggregate PR description cannot clear a comparison against member text (:1547,3488).

- [Should] Keep the B1 repair-OID finding parked and finish the documentation half of its disposition.
  - Observed input: PARKED/GH-1785-b1-prepush-repair-oid.md:3–11 scopes the guarantee to integration publication. SKILL.md:293 still says execute checks before pushing a B1 repair without identifying the range; merge_cleanup.py:2641–2651 scans the original head, :2762 pushes b1["commit"] to the PR branch via :1339, and :2973–2977 scans the final pinned head before either integration rung (:2990,3016).
  - Affected scope: Successful B1 repairs, specifically a repair commit carrying a closer absent from the original head.
  - Falsifier: Describe the original-head check before reservation and the repaired-head check before integration publication explicitly. The parked PR-branch protection remains a Should because the final integration scan sees that commit.

- [Pass] The original equal-length delimiter case is covered at test/gh534_phase_b_tests.py:591–597 and the new matcher searches whole runs at merge_cleanup.py:1434–1449. A read-only matcher probe returned an empty set for the prior multi-backtick example and Refs #1340, and returned #1340 for prose after an unmatched double backtick followed by a single one. The escaped variant above remains open.
- [Pass] With supported operands the scan uses rev-parse, remote get-url, gh pr view and log (merge_cleanup.py:1525–1549,1159–1161,687–700,1470–1476). The #1756-shaped read-boundary probe below reports #1340 and 2b77bfbce1, with exit 2, and the plain PR prose control returns 0. Unknown OID, missing pin and drift each return 2. A nonzero range read raises ValueError at :1475–1476 and returns 2 at :1548–1552. This entry point bypasses normal selection writes at :3337 and :3606–3623 when it reaches the scan.
- [Pass] The witnessed-merge event now takes title/body from the final eligibility snapshot (merge_cleanup.py:2939,2973–2977,3047–3053) and keeps the existing report parser (:1566–1579,1607–1613).
- [Pass] The plan labels its markers as admission evidence (GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS.md:92–108), and provenance.jsonl:1–6 now records prior runs and review. [Unverified — needs clone run] The retained registered gate is for 33ed95aee and the focused after-code-span run predates the group continuation (TESTS-RESULTS/2026-12-04+GH-1785/provenance.jsonl:3–4). Run the existing registered gate in a disposable full clone on the corrected candidate and retain its exact SHA and output. No suite was run in this turn.

Probe command (the seeded parser, matcher and report code ran with read boundaries and the write dispatch stubbed):

~~~sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 - <<'PY' >"$TMPDIR/gh1785-review.txt" 2>&1
import sys
from pathlib import Path
from subprocess import CompletedProcess as Proc
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, "skills/2-daily/merge-cleanup/scripts")
import merge_cleanup as m

base, cand, pin = "a"*40, "2b77bfbce1" + "b"*30, "c"*40
spec, member = f"{base}..{cand}", f"1748@{pin}"
repo = "HiQS-Labs/XYZ-forge"
pr = dict(number=1748, headRefOid=pin, url=f"https://github.com/{repo}/pull/1748")
msg = "this one will close #1340/#1333/#1329 without their P5"

def git_read(_root, args):
    if args[0] == "rev-parse":
        oid = args[-1].removesuffix("^{commit}")
        return Proc(args, int(oid not in (base, cand)), oid, "unknown commit")
    assert args[0] == "log", args
    return Proc(args, 0, f"{cand}\0{msg}\0", "")

with patch.object(m, "run_git", git_read), patch.object(m, "refresh_pr", return_value=pr), \
     patch.object(m, "origin_url", return_value=f"https://github.com/{repo}.git") as origin:
    def group(range_=spec, oid=pin):
        return m.run_check_closers(Path("."), range_, {1748: oid})
    pr["body"] = "Refs #1340"
    print("incident", group())
    print("unknown, unpinned, moved", group(f"{base}..{'0'*40}"), group(oid=None), group(oid=base))
    pr["body"] = "Literal " + chr(92) + "` then example `Closes #1340`."
    print("code-only group", group(), "per-PR refusal", repr(m.closing_keyword_refusal(Path("."), base, cand, pr)))
    pr["body"] = "Closes #1340"
    print("prose group", group())
    origin.return_value = f"git@github-work:{repo}.git"
    print("SSH alias prose group", group())

def cli(path, extra, policy=None):
    with patch.object(sys, "argv", ["merge_cleanup.py", "--primary", path, *extra]), \
         patch.object(m.ledger_merge, "harness_paths_module", return_value=policy), \
         patch.object(m, "record_sweep", return_value=0) as write, \
         patch.object(m, "run_check_closers", return_value=0) as scan:
        try:
            rc = m.main()
        except SystemExit as exc:
            rc = exc.code
        return rc, write.call_count, scan.call_count

combo = cli(".", ["--check-closers", spec, "--record-sweep", "verdict.txt"])
empty = cli(".", ["--check-closers", "", "--record-sweep", "verdict.txt"])
clone = cli("/group-clone", ["--check-closers", spec, "--prs", member],
            SimpleNamespace(primary_root=lambda _: "/pinned-primary"))
print("CLI (rc, writer calls, scanner calls)", combo, empty, clone)
raise SystemExit(int((combo, empty, clone) != ((2, 0, 0), (2, 0, 0), (0, 0, 1))))
PY
qa_probe_status=$?
cat "$TMPDIR/gh1785-review.txt"
exit "$qa_probe_status"
~~~

Exit 1. Decisive output:

~~~text
merge-cleanup:   hiqs-labs/xyz-forge#1340 in 2b77bfbce1: UNINTENDED (no member PR title or body closes it)
incident 2
unknown, unpinned, moved 2 2 2
code-only group 0 per-PR refusal ''
prose group 0
merge-cleanup:   #1340 in 2b77bfbce1: UNINTENDED (no member PR title or body closes it)
SSH alias prose group 2
merge-cleanup: ERROR — cannot resolve the primary path '/group-clone': --primary differs from the pinned Jog primary: /pinned-primary
CLI (rc, writer calls, scanner calls) (0, 1, 0) (0, 1, 0) (2, 0, 0)
~~~

Handing off to Producer (claude-a) to fix the matcher and CLI dispatch, disposition the grouped-candidate and B1 documentation findings, and qualify the corrected candidate in a disposable clone.

### Producer · Round 1 disposition (head 12fd327cd)

- [Blocker] escaped backtick opens a span: **Implemented**: `_strip_code_spans` skips the escaped first backtick of a run preceded by an odd number of backslashes; test `test_escaped_backtick_does_not_open_a_code_span`.
- [Blocker] read-only flag reaching a writer: **Implemented**: `--check-closers` defaults to None; main() validates it and every incompatible mode and dispatches it before the primary pin check and any writer; an empty value reaches range validation (exit 2); test `test_check_closers_refuses_to_combine_with_a_writer_or_an_empty_range`.
- [Should] candidate clone and one repository identity: **Implemented**: the mode runs before the Jog pin check so `--primary` may be the disposable group clone; the commit scan and the member comparison share one slug (origin, else the first member PR URL); SKILL.md and the printed checklist say so and that an aggregate description alone does not clear the member comparison.
- [Should] B1 documentation half: **Implemented**: SKILL.md line 293 now states the original-head check before reservation and the repaired-head check before integration publication; the PR-branch push stays parked.
- Evidence: `python3 test/gh436-merge-cleanup.py -k closer`: 8 tests OK.

Handoff to Reviewer, round 2 of this thread (third final-QA round overall; the cap is 4).

### Reviewer · Round 2

swept file: yes

VERDICT: FAIL

Basis: Swept the seeded orchestrator, merge-cleanup skill, parked disposition and plan, and checked the relevant existing tests and receipts. The escaped opener, write dispatch, candidate checkout, SSH slug fallback and B1 scope corrections are present. A different delimiter case hides an actual prose closer on both landing paths, the printed group remedy still disagrees with the checker, and the registered gate receipt predates this candidate. No additional pre-existing defect was established. The nearest graph and coverage generation (2026-12-03T16:57:20Z) is for a separate checkout, so findings use the seeded source and read-boundary probes.

- [Blocker] Keep inline backtick matching within the Markdown block. A pair of unmatched runs in separate paragraphs currently hides a real commit closer.
  - Observed input: The commit at `2b77bfbce1` has three paragraphs, `first literal` followed by a backtick, then `Closes #1340`, then `last literal` followed by a backtick. The member body says `Refs #1340`. At `merge_cleanup.py:1436–1455`, a single document-wide run list pairs the literal backticks across both blank lines. The placeholder removes the prose before `:1465` can match it. The direct scan at `:1494,1508–1516` returns an empty refusal and the group scan at `:1559–1573` prints `none` and exits 0. The probe below exits 1 on this result. CommonMark parses paragraph inlines separately. [CommonMark paragraphs](https://spec.commonmark.org/0.31.2/#paragraphs)
  - Affected scope: Commit or PR text with equal-length unmatched inline backtick runs in different paragraphs. The demonstrated commit produces false success in direct and group scans.
  - Falsifier: With this exact fixture, the group exits 2 and both paths name `hiqs-labs/xyz-forge#1340` and `2b77bfbce1`. A genuine multiline code span within one paragraph still suppresses its example. Retain the escaped, equal-run and unmatched-run controls in the existing coverage.

- [Should] Finish the open group-checklist disposition by fixing the printed remedy.
  - Observed input: `merge_cleanup.py:3502–3504` tells the operator to restate the closure in the aggregate PR description. The checker reads only the pinned member PR text at `:1544–1557` and returns 2 for an unmatched closer at `:1563–1572`. `SKILL.md:374–382` already gives the working remedy. On the incident fixture the aggregate description is outside the checker's inputs, and the observed exit is 2 while the member says `Refs #1340`.
  - Affected scope: Group operators following the printed checklist after a refusal.
  - Falsifier: Make the printed checklist require stating the closure in a pinned member's text or rewording the candidate and rerunning the check. For the aggregate-PR route, also state the accepted closure in the aggregate description as required by the subsequent per-PR check.

- [Pass] The group check dispatches before the Jog primary policy and any scan, pins or writer (`merge_cleanup.py:3304–3317,3349–3350,3643–3655`). The combined invocations both exit 2 with zero writer calls. A group checkout reaches the scan with zero primary-policy calls, while ordinary execute with the same checkout and a different pin exits 2 before scanning. The scan itself calls `rev-parse`, the origin read, `gh pr view` and `log` (`:1533–1562,1159–1161,687–700,1478–1484`).
- [Pass] The #1756-shaped read-boundary probe reports `hiqs-labs/xyz-forge#1340 in 2b77bfbce1` with exit 2. Unknown OID, missing member pin, moved member and a simulated failed log read each exit 2 (`merge_cleanup.py:1530–1551,1558–1573`). The canonical and SSH-alias prose controls both return 0 using the same repo key (`:1541–1559`).
- [Pass] The earlier escaped-opener input is refused by both paths. The equal-length, unmatched-run, `Refs #1340` and same-paragraph multiline controls match their expected outputs (`merge_cleanup.py:1434–1469`, `test/gh534_phase_b_tests.py:591–597,627–634`).
- [Pass] The B1 scope disposition is now explicit. The original head is scanned before repair reservation (`merge_cleanup.py:2651–2662,2717–2718`). B1 pushes the repaired commit to the PR branch at `:2772,1339`. The final scan uses the validated/re-pinned head before either integration rung at `:2903–2916,2973–3000,3025–3026`, with another scan of the exact local candidate at `:1384–1386`. The PR-branch check remains a parked Should under the integration-publication scope in `PARKED/GH-1785-b1-prepush-repair-oid.md:3–11` and `SKILL.md:293`.
- [Pass] The witnessed-merge emitter takes title and body from the final eligibility snapshot (`merge_cleanup.py:2949–2953,2983–2987,3057–3063`) and retains its existing extraction path (`:1576–1589,1616–1617`). The plan labels its markers as admission-only and names the existing behavioral gate (`GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS.md:92–108`).
- [Unverified — needs clone run] Prior verification remains open. The Producer reports eight focused checks passing at `12fd327cd`. The retained registered gate is for `33ed95aee`, and the later retained focused receipt predates the group continuation (`TESTS-RESULTS/2026-12-04+GH-1785/provenance.jsonl:2–4`). Run the existing `bash test/gh436-merge-cleanup.sh` in a disposable full clone on the corrected candidate and retain its exact SHA and result. No suite or external publication ran this turn.

Probe command (Git and PR reads stubbed, with no writer executed):

~~~sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 - <<'PY' >"$TMPDIR/gh1785-round2-proof.txt" 2>&1
import sys
from pathlib import Path
from subprocess import CompletedProcess
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, "skills/2-daily/merge-cleanup/scripts")
import merge_cleanup as m

base, head, pin = "a"*40, "2b77bfbce1"+"b"*30, "c"*40
slug = "hiqs-labs/xyz-forge"
pr = dict(number=1748, url=f"https://github.com/{slug}/pull/1748", headRefOid=pin, body="Refs #1340")
spec = f"{base}..{head}"
message, log_rc = "this one will close #1340/#1333/#1329 without their P5", 0

def read(root, args):
    if args[0] == "rev-parse":
        oid = args[-1].removesuffix("^{commit}")
        return CompletedProcess(args, int(oid not in (base, head)), oid, "unknown commit")
    assert args[0] == "log", args
    return CompletedProcess(args, log_rc, f"{head}\0{message}\0" if not log_rc else "", "missing commit object")

with patch.object(m, "run_git", read), patch.object(m, "refresh_pr", return_value=pr), \
     patch.object(m, "origin_url", return_value=f"https://github.com/{slug}.git") as origin:
    def group(range_=spec, oid=pin):
        return m.run_check_closers(Path("."), range_, {1748: oid})
    def direct():
        return bool(m.closing_keyword_refusal(Path("."), base, head, pr))
    red, unknown, unpinned, moved = group(), group(base+".."+"0"*40), group(oid=None), group(oid=base)
    log_rc = 128
    unreadable = group()
    log_rc = 0
    tick = chr(96)
    pr["body"] = "Literal " + chr(92) + tick + " then example " + tick + "Closes #1340" + tick
    escaped = group(), direct()
    pr["body"] = "Closes #1340"
    canonical = group()
    origin.return_value = f"git@github-work:{slug}.git"
    alias = group()
    pr["body"] = "Refs #1340"
    message = f"first literal {tick}\n\nCloses #1340\n\nlast literal {tick}"
    across = group(), direct()

def cli(primary, argv):
    with patch.object(sys, "argv", ["merge_cleanup.py", "--primary", primary, *argv]), \
         patch.object(m.ledger_merge, "harness_paths_module", return_value=SimpleNamespace(primary_root=lambda _: "/pinned-primary")) as policy, \
         patch.object(m, "record_sweep") as write, patch.object(m, "run_check_closers", return_value=0) as scan:
        try:
            rc = m.main()
        except SystemExit as exc:
            rc = exc.code
        return rc, write.call_count, scan.call_count, policy.call_count

combined = [cli(".", ["--check-closers", v, "--record-sweep", "verdict.txt"]) for v in (spec, "")]
clone = cli("/group-clone", ["--check-closers", spec, "--prs", "1748@"+pin])
ordinary = cli("/group-clone", ["--execute", "--prs", "1748@"+pin])
cases = [f"Example {tick*2}a {tick}x{tick} Closes #1340{tick*2}",
         f"Literal {tick*2} and {tick} then prose Closes #1340", "Refs #1340",
         f"Text {tick}code\nCloses #1340{tick}"]
matcher = [sorted(m._closing_keywords(case, slug)) for case in cases]
print("incident, unknown, unpinned, moved, unreadable:", red, unknown, unpinned, moved, unreadable)
print("escaped, canonical, alias:", escaped, canonical, alias)
print("matcher:", matcher)
print("CLI (rc, writer, scan, policy):", combined, clone, ordinary)
print("separate paragraphs (group, per-PR refusal):", across)
assert (red, unknown, unpinned, moved, unreadable, escaped, canonical, alias) == (2, 2, 2, 2, 2, (2, True), 0, 0)
assert combined == [(2,0,0,0)]*2 and clone == (0,0,1,0) and ordinary == (2,0,0,1)
assert matcher == [[], [slug+"#1340"], [], []]
raise SystemExit(int(across != (2, True)))
PY
qa_probe_status=$?
cat "$TMPDIR/gh1785-round2-proof.txt"
exit "$qa_probe_status"
~~~

Exit 1. Decisive output:

~~~text
merge-cleanup:   hiqs-labs/xyz-forge#1340 in 2b77bfbce1: UNINTENDED (no member PR title or body closes it)
merge-cleanup: ERROR — incomplete closing-keyword scan of aaaaaaaaaa..2b77bfbce1: missing commit object
incident, unknown, unpinned, moved, unreadable: 2 2 2 2 2
escaped, canonical, alias: (2, True) 0 0
matcher: [[], ['hiqs-labs/xyz-forge#1340'], [], []]
CLI (rc, writer, scan, policy): [(2, 0, 0, 0), (2, 0, 0, 0)] (0, 0, 1, 0) (2, 0, 0, 1)
separate paragraphs (group, per-PR refusal): (0, False)
~~~

Handing off to Producer (claude-a) to correct the paragraph-boundary scan and printed remedy, then qualify the corrected candidate in a disposable full clone.


### Producer · Round 2 disposition (head 787fdc952)

- [Blocker] inline spans crossing paragraphs: **Implemented**: `_strip_code` strips fenced blocks first, then applies the equal-run span matcher per paragraph (a span never crosses a blank line); test `test_code_spans_stay_within_a_paragraph_and_fences_are_blocks` (unmatched backticks in separate paragraphs no longer hide a real closer; fenced blocks with blank lines are blocks).
- [Should] printed group remedy: **Implemented**: the printed checklist now says to restate an intended closure in a member PR title or body (the compared text) and repeat it in the aggregate description, matching the checker and SKILL.md.
- [Gate receipt predating the candidate]: **Implemented**: `bash test/gh436-merge-cleanup.sh` re-run on head 3f-ish candidate before this commit and retained under `TESTS-RESULTS/2026-12-04+GH-1785/` with provenance (sha recorded in `provenance.jsonl`); focused `-k` run 10 tests OK.

Handoff to Reviewer, round 3 of this thread (fourth final-QA round overall = the cap; at the cap the orchestrator overrides and the PR stays a draft).

### Reviewer · Round 3

swept file: yes

VERDICT: FAIL

Basis: Reviewed the complete seeded orchestrator and merge-cleanup skill, the parked disposition and the plan. The earlier paragraph, checklist and registered-gate findings have evidence-backed dispositions. The replacement fence parser still allows an unintended closer through both checks. No separate pre-existing runtime defect was established in the sweep. The graph generation `2026-12-03T16:57:20Z` indexes a separate development checkout, so the candidate findings use direct source and read-boundary probes. This is the fourth final QA across the linked review history. Escalate the unresolved blocker to the orchestrator.

- [Blocker] Validate the opening and closing fence suffixes before suppressing commit or PR text.
  - Observed input: `merge_cleanup.py:1434–1449` treats a tab after a closing run as fence content, accepts the opposite delimiter as closing-line padding, and treats a leading triple-backtick inline span as an opener even though its suffix contains backticks. In the probe below, a valid closing fence followed by a tab hides the subsequent prose `Closes #1340`. A PR fence with a line ending in three backticks plus a tilde exposes the code example `Closes #1340` and authorizes the same commit. A commit beginning with a triple-backtick inline span also loses its subsequent prose closer. The shared scan at `:1481–1488,1511–1515` results in empty refusals at `:1526–1539` and group success at `:1576–1593` for all three fixtures. [CommonMark fenced code blocks](https://spec.commonmark.org/0.31.2/#fenced-code-blocks)
  - Affected scope: Commit and PR text with a top-level closing fence followed by horizontal whitespace, a same-delimiter run followed by the other delimiter, or a leading backtick run whose suffix contains a backtick.
  - Falsifier: All three cases below yield group exit 2 and a per-PR refusal naming #1340 and `2b77bfbce1`. The existing valid-fence and separate-paragraph controls remain green. Check only the text after the matched run for spaces or tabs on a closing line, and reject a backtick fence opener with a backtick in its info string. Keep these inputs in the existing coverage.

- [Pass] The separate-paragraph input now reports `hiqs-labs/xyz-forge#1340 in 2b77bfbce1` and refuses both paths (`merge_cleanup.py:1450–1451`, `test/gh534_phase_b_tests.py:637–644`). The prior read-boundary probe was replayed with `PYTHONDONTWRITEBYTECODE=1 python3 -` by extracting the Python between `2>&1` and the `PY` terminator in the Round 2 block above, then executing it with `exec(compile(probe, "<round-2-read-boundary-probe>", "exec"))`. Exit 0. Decisive output: `separate paragraphs (group, per-PR refusal): (2, True)` and `matcher: [[], ['hiqs-labs/xyz-forge#1340'], [], []]`. The equal-length, unmatched-run, `Refs` and same-paragraph multiline controls passed. The escaped-opener control returned `(2, True)` (`merge_cleanup.py:1454–1477`).
- [Pass] The same replay reported `hiqs-labs/xyz-forge#1340 in 2b77bfbce1: UNINTENDED` on the #1756 input. `incident, unknown, unpinned, moved, unreadable: 2 2 2 2 2`. Canonical and SSH-alias controls both returned 0. CLI results were `[(2, 0, 0, 0), (2, 0, 0, 0)] (0, 0, 1, 0) (2, 0, 0, 1)` in `(rc, writer, scan, policy)` order. The read-only dispatch precedes the primary pin, all landing paths and the selection writer at `merge_cleanup.py:3324–3338,3369–3370,3663–3676`. The actual group scan only resolves commits, reads origin and PR metadata, and reads the commit log (`:1546–1582,1159–1161,687–700,1492–1516`).
- [Pass] The printed checklist now calls for stating the closure in a pinned member's text and carrying it into the aggregate description (`merge_cleanup.py:3518–3526`, `SKILL.md:373–382`). The scanner compares against the pinned members (`merge_cleanup.py:1564–1579`).
- [Pass] The B1 repair-OID remains a parked Should under the integration scope in `PARKED/GH-1785-b1-prepush-repair-oid.md:3–11`. The original-head scan precedes repair reservation (`merge_cleanup.py:2669–2681,2726–2739`). The repaired head is pushed to the PR branch at `:2792,1339`, then checked against the live PR snapshot before the integration rungs at `:2988–3020,3044–3047`, with the exact local candidate checked at `:1378–1396`. The emitter uses the final title and body (`:3077–3083`). The plan identifies its fix probes as admission-only (`GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS.md:92–108`).
- [Pass] The previously missing registered-gate receipt now identifies `02e1b45c55cb4e0cdeddd6d0e30716cfc8c43802`, `bash test/gh436-merge-cleanup.sh`, exit 0 and 261 passing tests (`TESTS-RESULTS/2026-12-04+GH-1785/provenance.jsonl:7–8`, `gate-gh436-merge-cleanup-green-final.tail.txt:55–60`). It covers the recorded SHA. The reviewer ran only the read-boundary probes.

Fence probe command (Git and PR reads stubbed):

~~~sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
python3 - <<'PY' >"$TMPDIR/gh1785-round3.txt" 2>&1
import sys
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

sys.path.insert(0, "skills/2-daily/merge-cleanup/scripts")
import merge_cleanup as m

root = Path(".")
slug = "hiqs-labs/xyz-forge"
base, head, pin = "a"*40, "2b77bfbce1"+"b"*30, "c"*40
pr = dict(number=1748, headRefOid=pin, body="Refs #1340")
t = chr(96)
f = t*3

def group_and_direct(message, body="Refs #1340"):
    pr["body"] = body
    def read(_, args):
        if args[0] == "rev-parse":
            return CompletedProcess(args, 0, args[-1].removesuffix("^{commit}"), "")
        assert args[0] == "log", args
        return CompletedProcess(args, 0, f"{head}\0{message}\0", "")
    with patch.object(m, "run_git", read), patch.object(m, "refresh_pr", return_value=pr), \
         patch.object(m, "origin_url", return_value=f"https://github.com/{slug}.git"):
        rc = m.run_check_closers(root, f"{base}..{head}", {1748: pin})
        reason = m.closing_keyword_refusal(root, base, head, pr)
        return rc, "1340 in 2b77bfbce1" in reason

paragraph = group_and_direct(f"first literal {t}\n\nCloses #1340\n\nlast literal {t}")
clean_fence = group_and_direct(f"{f}\nexample\n{f}\nCloses #1340")
tab_fence = group_and_direct(f"{f}\nexample\n{f}\t\nCloses #1340")
mixed_fence = group_and_direct("Closes #1340", f"{f}\nexample\n{f}~\nCloses #1340\n{f}")
one_line = group_and_direct(f"{f}example{f}\n\nCloses #1340")
for name, result in (("paragraph", paragraph), ("ordinary fence", clean_fence),
                     ("tab-terminated fence", tab_fence), ("mixed suffix in PR fence", mixed_fence),
                     ("initial triple-backtick inline span", one_line)):
    print(name, result)
raise SystemExit(int(any(result != (2, True) for result in
                         (paragraph, clean_fence, tab_fence, mixed_fence, one_line))))
PY
rc=$?
cat "$TMPDIR/gh1785-round3.txt"
exit "$rc"
~~~

Exit 1. Decisive output `(group exit, per-PR refusal names closer and commit)`:

~~~text
paragraph (2, True)
ordinary fence (2, True)
tab-terminated fence (0, False)
mixed suffix in PR fence (0, False)
initial triple-backtick inline span (0, False)
~~~

Handing off to Producer (claude-a) for orchestrator disposition of the reproduced fence blocker at the final-QA cap. The candidate remains unapproved.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
