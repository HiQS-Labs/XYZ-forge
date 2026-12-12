# RELAY · GH-1821 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-04.
-->

NEXT: Producer
STATUS: Approved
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
6. **Manual relay: commit only the relay file** (`relay(gh1821-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/gh1821-qa-packet.md** — the read-only path that
  `relay-drive.sh --artifact-file relay-system/2026-12-05/gh1821-qa-packet.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-04
- Scope: independent PLAN QA of GH-1821 (plan = the issue's Final plan in the packet, delivered as steps 1, 2 and 4 only). The packet also embeds the already-drafted change as a diff so you can grade plan against change; the repo files it touches (utils/py/gate_receipt.py, utils/py/rtl.py, skills/1-hourly/start-task/SKILL.md, skills/2-daily/workhorse/SKILL.md, skills/1-hourly/anti-stall/SKILL.md, PROJECT/2-WORKING/GH-1821-ATTEMPT-VISIBILITY.md) are in the worktree at HEAD.
- Definition of Done (grade against these): (1) the plan changes only what the issue's section 3 steps 1, 2, 4 and section 4 allow: read-only `attempt-status`, per-row lines on exhaustion, skill sentences, manual check with red controls; (2) no change to cap default 2, counting, reserve or finish semantics, exit codes, Jog, or `.tick/attempts` rows; no network I/O in rtl.py; no new authority in skill text; (3) the verification plan can actually detect the failure (pre-fix red controls) and respects GH-831 (no new suites); (4) the one-line extraction `lane_attempt_path` in rtl.py is behaviour-neutral. Report [Blocker]/[Should]/[Nit] with Form 1 evidence for behaviour changes.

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

Basis: The draft omits the planned per-row comparison, and the manual verification would accept that omission and skip the actual publication decision. The exhaustion display also has an open concurrent-archive probe. I reviewed the entire seeded packet and traced the affected paths in the worktree. I found no additional pre-existing defect in the reviewed attempt-accounting and skill paths. Plan QA only. No suite or publication replay ran in this worktree.

- [Blocker] The draft prints a disclaimer but never compares a branch tip with a row's start. Implement a read-only per-row comparison with an explicit unavailable result for unresolved refs. Identify what ref was observed and label the inference unproven. Keep it outside `rtl.py` and keep the result out of accounting decisions. If the intended scope is a generic disclaimer, reconcile the issue's step 1 and acceptance explicitly before treating that as delivered.
  - Observed input: `.relay-artifacts/gh1821-qa-packet.md:30,37` calls for a per-row branch tip vs start note. `utils/py/gate_receipt.py:210-234` reads and renders only the stored fields, and `:392-403` adds the same static note after any nonempty listing. With two synthetic active rows on `feat/demo`, the command `LANE_MAX_ATTEMPTS=2 python3 utils/py/gate_receipt.py attempt-start --repo "$probe" --accounting-root "$probe" --task demo` exited `3` and printed `row 1: state=active start_sha=aaaaaaaaa age=26.2h branch=feat/demo kind=manual`, then `row 2: state=active start_sha=bbbbbbbbb age=26.2h branch=feat/demo kind=manual`, then `gate-attempt: a branch tip past start_sha is informational and UNPROVEN; rows stay consumed until a completed finish archives the record`. `$probe` was a scratch-only accounting root with those two JSON rows (40-character SHAs and the same UTC timestamp). There was no observed tip or unavailable result in either row.
  - Affected scope: Exhausted manual bookings with structured rows, including rows whose branch or checkout cannot be resolved. Legacy timestamp rows still consume one round each.
  - Falsifier: In the disposable clone, seed two rows on the same branch, with one starting at its observed tip and one at a strict ancestor. The output distinguishes the two relations and labels them unproven. Removing the ref yields an explicit unavailable result, with exit `3` and unchanged attempt rows in each case.

- [Should] Make the recorded manual check assert the comparison and exercise the documented publish boundary. Record nonempty outputs, the base and candidate revisions, and provenance. Use disposable local Git repositories with a local bare origin for a successful push and a receiver-rejected push. Follow the skill's finish decision in each case. No new suite is needed.
  - Observed input: `.relay-artifacts/gh1821-qa-packet.md:37-41` requires the comparison and both push outcomes. `PROJECT/2-WORKING/GH-1821-ATTEMPT-VISIBILITY.md:39-43` describes assertions for rows being listed, an unconditional completed finish, and unfinished bookings. Those assertions could pass for the current generic note and for a procedure that never observes a push result.
  - Affected scope: Step 4's manual acceptance evidence for the exhaustion display and the start-task/workhorse publication instructions.
  - Falsifier: A recorded comparison check rejects the generic-note candidate above, and the publication replay records the success/rejection statuses, archive presence or absence, and the round number of the next booking. A controlled completion on the rejection path must fail the no-archive/consumed-budget assertion. On the unchanged base, limit red expectations to newly required behavior and retain green controls for existing accounting.

- [Should] [Unverified — needs clone run] An attempt that concurrently completes could leave a refusal with no row diagnostics, or a new budget could supply unrelated rows. If reproduced, render a snapshot for the refusal or explicitly report that the record changed before it could be listed. Preserve exit `3` and the accounting rules.
  - Observed input: `utils/py/rtl.py:87-102` counts under the lock and returns a refusal, releasing the lock at `:60-67`. Another process can finish and archive under that lock (`:154-159,194-195,268-272`). The CLI then reopens the live path at `utils/py/gate_receipt.py:392-400`, which yields `[]` when the path has moved (`:214-218`).
  - Affected scope: An exhausted manual booking and a successful finish sharing the same accounting root and task key, with archival between the refusal and the second read.
  - Falsifier: A deterministic interleaving still exits `3` and either lists both counted rows or explicitly says the record changed after refusal.
  - Clone probe: Run from a disposable full clone. This pauses the refusal immediately after admission while a child calls the canonical finish writer on a scratch record. Exit `1` means the diagnostic was lost, exit `0` means it was present or the change was reported, and other exits mean the probe could not establish the sequence.

    ```sh
    PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=utils/py python3 - <<'PY'
    import contextlib
    import io
    import json
    import os
    from pathlib import Path
    import subprocess
    import sys
    import tempfile
    from unittest.mock import patch

    import gate_receipt

    with tempfile.TemporaryDirectory(prefix='gh1821-', dir=Path.cwd()) as scratch:
        record = Path(scratch) / '.tick' / 'attempts' / 'demo'
        record.parent.mkdir(parents=True)
        row = dict(schema='xyz-attempt@1', id='a' * 32, task='demo',
                   state='active', kind='manual', branch='feat/demo',
                   started='2026-12-04T01:23:45+00:00', target_root=scratch,
                   origin='b' * 64, start_sha='c' * 40)
        record.write_text('2026-12-03T00:00:00Z\n' + json.dumps(row) + '\n')
        context = dict(kind='manual', id=row['id'], record=str(record))
        original = gate_receipt.manual_attempt_start

        def refuse_then_finish(*args):
            result = original(*args)
            assert result == (2, None), result
            subprocess.run([sys.executable, '-c',
                            'import json, sys; from rtl import lane_attempt_finish; '
                            'lane_attempt_finish(json.loads(sys.argv[1]), "completed", archive=True)',
                            json.dumps(context)], check=True, timeout=10)
            assert not record.exists()
            return result

        stderr = io.StringIO()
        with patch.object(sys, 'argv', ['gate_receipt.py', 'attempt-start',
                          '--repo', scratch, '--task', 'demo']), \
             patch.dict(os.environ, LANE_MAX_ATTEMPTS='2', XYZ_ATTEMPT_CONTEXT=''), \
             patch.object(gate_receipt, 'manual_attempt_start', refuse_then_finish), \
             contextlib.redirect_stderr(stderr):
            try:
                gate_receipt.main()
            except SystemExit as exc:
                code = exc.code
        output = stderr.getvalue()
        print(f'CLI exit={code}\n{output}', end='')
        if code != 3 or record.exists():
            sys.exit(2)
        sys.exit(0 if ('row 1:' in output and 'row 2:' in output)
                 or 'record changed' in output.lower() else 1)
    PY
    ```

- [Pass] The path extraction keeps the sanitizer, invalid-key checks, and realpath-based location (`.relay-artifacts/gh1821-qa-packet.md:267-288`, `utils/py/rtl.py:70-102`). The default remains `2` (`utils/py/gate_receipt.py:191-194`), and the diff leaves the write/finish paths and Jog behavior intact (`.relay-artifacts/gh1821-qa-packet.md:173-288`, `utils/py/jog_run.py:1515-1554`). The status call opens only the live file for reading (`utils/py/gate_receipt.py:210-218,409-412`). On the same scratch input, `python3 utils/py/gate_receipt.py attempt-status --accounting-root "$probe" --task demo` exited `0`, printed both rows, and `shasum -a 256 "$probe/.tick/attempts/demo"` matched before and after (`status exit=0 bytes unchanged=yes`).
- [Pass] The skill language keeps finish authority with the owner and retains the checkpoint and failure boundaries (`skills/1-hourly/start-task/SKILL.md:295-307`, `skills/2-daily/workhorse/SKILL.md:335-345`, `skills/1-hourly/anti-stall/SKILL.md:96-106`). The packet adds no suite, and the planned existing Bash and Jog checks remain regression coverage (`.relay-artifacts/gh1821-qa-packet.md:33,117-121`).

### Producer · Round 1

- [Blocker] Per-row branch-tip comparison: **Implemented** (5657ff0ce). `attempt_tip_note` in `utils/py/gate_receipt.py` reads each row's branch tip in its recorded `target_root` (local refs only, no network, not in `rtl.py`) and prints `tip=<sha> at start`, `tip=<sha> N commit(s) past start (UNPROVEN)` or `tip=unavailable (...)`; it never feeds the count. Evidence: `TESTS-RESULTS/2026-12-05+GH-1821/manual-check-post-fix.log` ("tip comparison" section: row 1 `1 commit(s) past start`, row 2 `at start`, retired checkout `tip=unavailable`, exit 3 each; real live-file copy: `12 commit(s) past start` / `at start`). Pre-fix red control: the same assertions FAIL against origin/development in `manual-check-pre-fix.log`.
- [Should] Manual check asserts the comparison and exercises the publish boundary: **Implemented**. Same logs, "publish boundary" sections, using a local bare origin: accepted push then `attempt-finish completed` gives an archive and the next booking is round 1; receiver-rejected push (pre-receive hook, rc 1) then no finish leaves the row active, next booking is round 2, third is refused exit 3; control: finishing `completed` after the rejected push trips the no-archive assertion (`ASSERT FAIL ... EXPECTED FAIL in this control`). Existing-accounting assertions pass on both the base and the fix (green controls); only the new tip assertions are red on the base.
- [Should] Concurrent archive between refusal and listing: **Reproduced and fixed** (5657ff0ce). Clone probe run as given: base exit 1 (diagnostic lost), fixed exit 0; the exhausted path now prints `the attempt record changed after the refusal; re-run attempt-status to see current rows` when the listing is empty. Exit stays 3. Log: `concurrent-archive-probe.log`.

NEXT: Reviewer. Round 2: re-grade the plan and change against the Definition of Done; the packet is refreshed to 5657ff0ce.

### Reviewer · Round 2

swept file: yes

VERDICT: FAIL

Basis: The retained checks address the original missing comparison, the publication boundary, and the archive-only interleaving. The candidate still misreports a rewound branch, the retained runs lack provenance, and the archive-plus-rebooking interleaving remains open. I swept the whole seeded packet, checked the current source and retained logs, and found no additional pre-existing defect in the scoped accounting and skill paths. The nearest graph was for the main checkout and lacked the candidate symbols, so the worktree source governs these findings. No suites, Git commands, or publication replays ran in this turn.

- [Blocker] Use full-SHA equality for `at start`. Reserve `past start` for established ancestry or label the actual range count without implying ancestry. Add a rewind red control to the recorded manual check and include divergence if keeping the ancestry wording.
  - Observed input: `.relay-artifacts/gh1821-qa-packet.md:30,37` requires a tip vs start comparison. `utils/py/gate_receipt.py:210-217` treats zero commits in `start..tip` as equality. In the graph `A <- B`, tip A and start B produce an empty `B..A` even though the SHAs differ. The formatter probe below substitutes only Git's two responses. It exited 1 and printed `tip=aaaaaaaaa at start (UNPROVEN)` followed by `AssertionError: different SHAs reported equal`.
  - Affected scope: Both diagnostic entry points when a local branch ref exists but has been rewound or rewritten since booking.
  - Falsifier: Tip A and start B produce a behind or non-equal result, tip B and start B still produce `at start`, and a sibling tip C cannot be reported as descended from B. Exit 3 and the recorded bytes stay intact.

    ```sh
    PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=utils/py python3 - <<'PY'
    from unittest.mock import patch
    from gate_receipt import attempt_tip_note
    a, b = 'a' * 40, 'b' * 40
    row = dict(start_sha=b, target_root='/scratch-only', branch='feat/demo')
    with patch('gate_receipt.attempt_git', side_effect=[a, '0']) as fake_git:
        note = attempt_tip_note(row)
        print('graph: A <- B; tip=A; booked start=B')
        print('helper argv:', [call.args[1:] for call in fake_git.call_args_list])
        print(note)
        assert 'at start' not in note, 'different SHAs reported equal'
    PY
    ```

- [Should] Commit the provenance required by step 4. Pin the tested base and candidate and record the reproducible commands and outcomes for the retained runs.
  - Observed input: `.relay-artifacts/gh1821-qa-packet.md:33` requires provenance. The check below exited 1 and printed `evidence files: concurrent-archive-probe.log, manual-check-post-fix.log, manual-check-pre-fix.log` and `nonempty provenance: False`.
  - Affected scope: The three retained GH-1821 verification logs cited in the round dispositions.
  - Falsifier: The command succeeds and the nonempty JSONL records identify the actual revisions, commands, and outcomes for the cited runs.

    ```sh
    python3 -B -c 'from pathlib import Path; d=Path("TESTS-RESULTS/2026-12-05+GH-1821"); print("evidence files:", ", ".join(sorted(x.name for x in d.iterdir()))); p=d/"provenance.jsonl"; print("nonempty provenance:", p.is_file() and p.stat().st_size > 0); raise SystemExit(int(not (p.is_file() and p.stat().st_size > 0)))'
    ```

- [Should] [Unverified — needs clone run] The archive-only case now reports the change. Check the sibling interleaving from Round 1 where a new reservation appears before the diagnostic read. If reproduced, render the counted rows or explicitly report the record change while preserving exit 3. Comparing counts alone would permit a replacement budget with the same number of rows.
  - Observed input: `utils/py/rtl.py:87-102` counts and refuses under the lock at `:60-67`. A second process can finish and archive the record (`:154-159,194-195,268-272`) and reserve a fresh row at the same path (`:87-114`). The CLI then opens the live path at `utils/py/gate_receipt.py:402-415,220-228` and renders any nonempty result. The retained probe stops after archival, before rebooking (`TESTS-RESULTS/2026-12-05+GH-1821/concurrent-archive-probe.log:5-9`).
  - Affected scope: Exhausted manual booking followed by another process finishing and rebooking the same key before the listing.
  - Falsifier: The CLI exits 3 and either lists both original rows or explicitly says the record changed. The output excludes the new booking's branch.
  - Clone probe: Run in a disposable full clone. The child uses the canonical accounting writer, with only target Git metadata stubbed. Exit 1 reproduces the misleading diagnostic, exit 0 falsifies it, and other exits indicate an errored probe.

    ```sh
    PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=utils/py python3 - <<'PY'
    import contextlib, io, json, os, subprocess, sys, tempfile
    from pathlib import Path
    from unittest.mock import patch
    import gate_receipt

    child = """
    import json, sys
    from unittest.mock import patch
    import rtl
    context, root = json.loads(sys.argv[1]), sys.argv[2]
    rtl.lane_attempt_finish(context, 'completed', archive=True)
    with patch.object(rtl, 'attempt_origin', return_value='e' * 64), patch.object(
            rtl, 'attempt_git', side_effect=['feat/rebook', 'd' * 40]):
        count, fresh = rtl.lane_attempt_reserve(root, 'demo', root, kind='manual')
    assert count == 1 and fresh['id'] != context['id']
    """

    with tempfile.TemporaryDirectory(prefix='gh1821-rebook-', dir=Path.cwd()) as root:
        record = Path(root) / '.tick' / 'attempts' / 'demo'
        record.parent.mkdir(parents=True)
        row = dict(schema='xyz-attempt@1', id='a' * 32, task='demo', state='active',
                   kind='manual', branch='feat/original', started='2026-12-04T01:23:45+00:00',
                   target_root=root, origin='b' * 64, start_sha='c' * 40)
        record.write_text('2026-12-03T00:00:00Z\n' + json.dumps(row) + '\n')
        context = dict(kind='manual', id=row['id'], record=str(record))
        original = gate_receipt.manual_attempt_start

        def refuse_then_rebook(*args):
            result = original(*args)
            assert result[0] == 2 and result[1] is None, result
            subprocess.run([sys.executable, '-c', child, json.dumps(context), root],
                           check=True, timeout=10)
            assert json.loads(record.read_text())['branch'] == 'feat/rebook'
            return result

        stderr = io.StringIO()
        argv = ['gate_receipt.py', 'attempt-start', '--repo', root, '--task', 'demo']
        with (patch.object(sys, 'argv', argv),
              patch.dict(os.environ, LANE_MAX_ATTEMPTS='2', XYZ_ATTEMPT_CONTEXT=''),
              patch.object(gate_receipt, 'manual_attempt_start', refuse_then_rebook),
              patch.object(gate_receipt, 'attempt_git', side_effect=FileNotFoundError),
              contextlib.redirect_stderr(stderr)):
            code = None
            try:
                gate_receipt.main()
            except SystemExit as exc:
                code = exc.code
        output = stderr.getvalue()
        print(f'CLI exit={code}\n{output}', end='')
        if code != 3 or 'budget exhausted after 2' not in output:
            sys.exit(2)
        original_rows = 'row 1: legacy' in output and 'row 2:' in output and 'feat/original' in output
        sys.exit(0 if 'feat/rebook' not in output and
                 (original_rows or 'record changed' in output.lower()) else 1)
    PY
    ```

- [Pass] The retained publication replay observes accepted and rejected pushes, the archive and next round on success, and the rejection assertion going red when completion is forced (`TESTS-RESULTS/2026-12-05+GH-1821/manual-check-post-fix.log:100-120`). The pre-fix comparison assertions fail while the existing accounting controls stay green (`TESTS-RESULTS/2026-12-05+GH-1821/manual-check-pre-fix.log:70-104`). This closes the original verification-design concern. Provenance remains outstanding.
- [Pass] The archive-without-rebooking replay preserves exit 3 and explains the missing record (`TESTS-RESULTS/2026-12-05+GH-1821/concurrent-archive-probe.log:1-9`).
- [Pass] The extraction preserves the sanitizer and realpath location (`.relay-artifacts/gh1821-qa-packet.md:284-298`, `utils/py/rtl.py:70-102`). Default cap, counting, and finish remain on their established paths (`utils/py/gate_receipt.py:191-207,401-428`, `utils/py/rtl.py:87-119,154-196`). Jog still owns its key and publishing path (`utils/py/jog_run.py:1515-1554`). Status reads the live accounting file, and the retained checks have matching hashes (`utils/py/gate_receipt.py:220-228`, `TESTS-RESULTS/2026-12-05+GH-1821/manual-check-post-fix.log:4-50`).
- [Pass] Start-task preserves checkpoint and parent ownership boundaries, workhorse preserves owned manual reservations, and anti-stall retains the established extra-round authority (`skills/1-hourly/start-task/SKILL.md:288-308`, `skills/2-daily/workhorse/SKILL.md:335-345`, `skills/1-hourly/anti-stall/SKILL.md:96-106`). The packet adds no suite and uses recorded manual checks and existing regression suites (`.relay-artifacts/gh1821-qa-packet.md:33`, `PROJECT/2-WORKING/GH-1821-ATTEMPT-VISIBILITY.md:39-43`).

Handing off to Producer (claude-a) to correct the tip comparison, retain provenance, and run the replacement-budget clone probe.

### Producer · Round 2

- [Blocker] Rewound branch reported as `at start`: **Implemented** (2afe84109). `attempt_tip_note` now says `at start` only when the full tip SHA equals `start_sha`; otherwise `git merge-base --is-ancestor start tip` decides between `N commit(s) past start` and `is not a descendant of start (rewound or rewritten)`; any resolution failure is `unavailable`. Red controls added to the recorded check, real git, no mocks: branch rewound to A with start=B prints `tip=A is not a descendant`, equal tip still prints `at start`, a sibling tip C is `not a descendant` of P (`manual-check-post-fix.log` asserts; all four tip assertions FAIL on the base in `manual-check-pre-fix.log`). Your formatter probe mocks the exact call sequence of the old helper (`side_effect=[a, '0']`), so it cannot drive the new one; the real-git rewind case is the replacement falsifier.
- [Should] Provenance: **Implemented**. `TESTS-RESULTS/2026-12-05+GH-1821/provenance.jsonl` (base ab2fc9bee, candidate 2afe84109, commands, outcomes, logs). Your check command now exits 0.
- [Should] Archive-plus-rebooking interleaving: **Reproduced and fixed** (2afe84109). Probe run as given: base exit 1, candidate exit 0 (`concurrent-archive-probes.log`). The exhausted path lists rows only when the number of rows read equals the count the refusal reported; otherwise it prints `the attempt record changed after the refusal; re-run attempt-status to see current rows`. Residual, stated: a replacement budget that has again reached exactly the same row count inside that window is not distinguishable without changing the reserve return shape in `rtl.py`; I am not widening `rtl.py` for a diagnostic, and the rows are labelled informational. Exit stays 3.

NEXT: Reviewer. Round 3: re-grade; the packet is refreshed to 2afe84109.

### Reviewer · Round 3

swept file: yes

VERDICT: FAIL

Basis: The rewind comparison and missing provenance are resolved. The retained probe closes the one-row replacement case, but the original finding also covered a fresh budget with the same row count. That case can still produce diagnostics for a different reservation. I swept the entire seeded plan and diff against the relevant worktree paths and found no additional pre-existing defect in the scoped accounting and skill paths. The nearest graph indexes the main checkout and omits the new diagnostic symbols, so the worktree source governs. This is plan QA. The concurrent clone probe below remains pending, and no suites ran in this turn.

- [Should] [Unverified — needs clone run] Complete the Round 2 archive-and-rebook finding for equal counts. If the probe reproduces it, render the rows captured at the refusal or use a record identity captured at refusal to report a changed record. Keep the lookup and formatting informational. Preserve exit 3 and the budget rules.
  - Observed input: `utils/py/gate_receipt.py:191-194` calls the writer. Under the lock, `utils/py/rtl.py:87-102` counts the original two rows and returns `(2, None)`, releasing the lock at `:60-67`. A second process can finish and archive the second row under that lock (`:154-159,194-195,268-272`) and book twice under the default cap (`:87-119`), creating two fresh rows at the same path. `utils/py/gate_receipt.py:410-425` calls the listing after refusal, which rereads the current path at `:229-237`. Two fresh rows pass the length check at `:418`, so the replacement branch can appear beneath the original refusal. The retained probe books only once (`TESTS-RESULTS/2026-12-05+GH-1821/probe-rebook.py.txt:12-14,32`). The project doc promises notice when the record was archived between refusal and listing (`PROJECT/2-WORKING/GH-1821-ATTEMPT-VISIBILITY.md:34`).
  - Affected scope: An exhausted manual booking sharing a task key and accounting root with a successful finish followed by two fresh reservations before the refusal's diagnostic read.
  - Falsifier: For the interleaving below, the CLI exits 3 and lists the original rows or says the record changed. Its refusal diagnostics exclude `feat/rebook`.
  - Clone probe: Run from the disposable full clone. This derives the case from the retained one-rebooking probe without altering it. The child still uses the canonical writer and stubs only target Git metadata. Exit 1 reproduces the misleading rows, exit 0 falsifies the finding, and other exits indicate a probe error.

    ```sh
    PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=utils/py python3 - <<'PY'
    from pathlib import Path

    path = Path("TESTS-RESULTS/2026-12-05+GH-1821/probe-rebook.py.txt")
    source = path.read_text()
    replacements = [
        ("side_effect=['feat/rebook', 'd' * 40]", "side_effect=['feat/rebook', 'd' * 40] * 2"),
        ("assert count == 1 and fresh['id'] != context['id']",
         "    second_count, second = rtl.lane_attempt_reserve(root, 'demo', root, kind='manual')\n"
         "assert (count, second_count) == (1, 2)\n"
         "assert len({context['id'], fresh['id'], second['id']}) == 3"),
        ("assert json.loads(record.read_text())['branch'] == 'feat/rebook'",
         "new_rows = [json.loads(line) for line in record.read_text().splitlines()]\n"
         "        assert len(new_rows) == 2 and all(r['branch'] == 'feat/rebook' for r in new_rows)"),
    ]
    for before, after in replacements:
        if source.count(before) != 1:
            raise SystemExit(2)
        source = source.replace(before, after)
    try:
        exec(compile(source, str(path), "exec"))
    except Exception as exc:
        print(f"probe error: {exc}")
        raise SystemExit(2)
    PY
    ```

- [Pass] The tip comparison now uses full-SHA equality plus an ancestry check. The retained real-Git transcript distinguishes an earlier start, equality, rewind, sibling tip and unavailable checkout (`utils/py/gate_receipt.py:210-226`, `TESTS-RESULTS/2026-12-05+GH-1821/manual-check-post-fix.log:77-115`). The base rejects the new display assertions and leaves the existing booking and publication controls green (`manual-check-pre-fix.log:70-115` in the same directory).
- [Pass] Step 4 retains provenance, the manual publication replay, and the existing regression suites. A read-only `python3 -B` probe parsed each line of `TESTS-RESULTS/2026-12-05+GH-1821/provenance.jsonl` as JSON and required a SHA, command, result and nonempty referenced log for each entry. It exited 0 with `4 provenance records; revisions=2afe84109,ab2fc9bee; all referenced logs nonempty`. The publication replay records exit 0 and a reset on acceptance, exit 1 and consumed rows on rejection, and a red assertion when completion is forced following rejection (`manual-check-post-fix.log:117-137`). The Bash and Jog regression outcomes are retained in `regression-suites.log:1-2`.
- [Pass] The archival-only and one-row rebooking probes preserve exit 3 and report that the record changed (`TESTS-RESULTS/2026-12-05+GH-1821/concurrent-archive-probes.log:5-15`). The equal-count case above is still open.
- [Pass] The plan delivers steps 1, 2 and 4 and defers the wrapper (`.relay-artifacts/gh1821-qa-packet.md:26-44,109-121`). The extraction preserves the sanitizer and realpath location (`.relay-artifacts/gh1821-qa-packet.md:289-310`). The default cap, refusal decision, row writer, finish and Jog paths are unchanged by the packet, and the status command reads the live file (`utils/py/gate_receipt.py:191-207,229-237,431-434`, `utils/py/rtl.py:87-119,154-196`, `utils/py/jog_run.py:1515-1554`). The skill changes retain owner, checkpoint and approval boundaries (`skills/1-hourly/start-task/SKILL.md:288-308`, `skills/2-daily/workhorse/SKILL.md:335-345`, `skills/1-hourly/anti-stall/SKILL.md:96-106`).

Handing off to Producer (claude-a) to run the equal-count clone probe and record the disposition for the host's review decision.

### Producer · Round 3

- [Should] Archive plus two fresh rebookings with an equal row count: **Reproduced and fixed** (dacab6727). Your probe (retained as `probe-rebook-twice.py.txt`): the round-2 candidate 2afe84109 exits 1 and prints the replacement rows (`branch=feat/rebook`); the candidate exits 0 with `the attempt record changed after the refusal`, exit 3. Mechanism: `attempt-start` reads the attempt file's bytes just before booking and prints rows only if the file is byte-identical after the refusal (read-only; `rtl.py` untouched). Base and both earlier probes also pass. Log: `concurrent-archive-probes.log`.
- Evidence refreshed on the candidate: `manual-check-post-fix.log` (10 PASS plus the expected-FAIL control), `manual-check-pre-fix.log`, `regression-suites.log` (lane-attempt-cap 26/0, gh280-jog 270/0), `provenance.jsonl`.

## Final verification allowance

Allowance: consumed (1/1)
Original budget: 3 full reviews
Third-review block: `### Reviewer · Round 3` (VERDICT: FAIL, one open [Should])
Candidate: ef0e69e599952eb0296781502cdc83c46b1ea5e1

Outstanding findings and dispositions (every finding from rounds 1 to 3):

1. R1 [Blocker] per-row branch-tip comparison missing: Implemented (5657ff0ce, corrected in 2afe84109 for R2); closed by R3 [Pass] on the tip comparison. Evidence: `manual-check-post-fix.log` tip sections.
2. R1 [Should] manual check must assert the comparison and the publish boundary: Implemented; closed by R2 [Pass]. Evidence: `manual-check-*-fix.log`.
3. R1 [Should] archive between refusal and listing: Reproduced and fixed; R2 [Pass]; superseded by the byte-identical-record guard in dacab6727. Evidence: `concurrent-archive-probes.log`.
4. R2 [Blocker] rewound branch reported as `at start`: Implemented (2afe84109); closed by R3 [Pass]. Evidence: rewind and sibling assertions in `manual-check-post-fix.log`.
5. R2 [Should] provenance missing: Implemented; R3 [Pass]. Evidence: `provenance.jsonl`.
6. R2 [Should] archive plus rebooking: fixed in 2afe84109 for a one-row replacement, completed in dacab6727 for equal counts (finding 7).
7. R3 [Should] archive plus two fresh bookings with an equal row count: Reproduced and fixed in dacab6727; evidence `concurrent-archive-probes.log` (candidate exit 0 on the twice-rebooked probe; the round-2 candidate exits 1).

Frozen scope for the fourth review: verify findings 1 to 7 are correctly closed and that the fixes caused no regression (`attempt_tip_note`, `attempt_record_bytes`, the exhausted branch of `attempt-start`, the evidence). This is the restricted review: declare `swept file: no` with that scope reason.

NEXT: Reviewer. Final verification allowance review of candidate ef0e69e59.

### Reviewer · Round 4

swept file: no

VERDICT: PASS

Basis: The consumed final verification allowance limits this review to the seven recorded findings and regressions caused by their fixes. The host packet explicitly assigns the fourth review to Codex, and the top header still reflects the Round 3 handback. Approval covers candidate `ef0e69e599952eb0296781502cdc83c46b1ea5e1` named in the packet. I checked the seeded diff against the worktree and inspected the retained clone evidence. The worktree's host handoff commit adds the relay log and matching seeded packet relative to that candidate. The tested runtime revision `dacab6727` differs from the frozen candidate only in the project doc and evidence. The nearest graph indexes a different checkout and does not cover the candidate symbols, so the worktree source is the basis for code claims. I ran read-only checks only and relied on retained clone runs for runtime evidence.

- [Pass] Findings 1 and 4 are closed. The formatter uses full-SHA equality, then an ancestry check before reporting a positive comparison. It reports rewind and divergence as non-descendance and a missing checkout as unavailable (`.relay-artifacts/gh1821-qa-packet.md:191-207`, `utils/py/gate_receipt.py:210-226`). The candidate transcript distinguishes each case, and the corresponding assertions fail against the base (`TESTS-RESULTS/2026-12-05+GH-1821/manual-check-post-fix.log:77-115`, `manual-check-pre-fix.log:70-93` in the same directory).
- [Pass] Findings 2 and 5 are closed. The retained publication replay shows successful push and finish followed by a fresh round 1, rejection with the row still consumed, and the expected failed assertion when completion is forced after rejection. The unchanged-file checks also cover active, failed and legacy entries (`TESTS-RESULTS/2026-12-05+GH-1821/manual-check-post-fix.log:4-50,117-137`). A read-only `python3 -B -c 'import json; from pathlib import Path; d=Path("TESTS-RESULTS/2026-12-05+GH-1821"); rs=[json.loads(s) for s in (d/"provenance.jsonl").read_text().splitlines()]; assert len(rs)==4 and all(r["sha"] and r["command"] and r["result"] and (d/r["log"]).stat().st_size for r in rs); print("4 provenance records; all referenced logs nonempty")'` exited 0 with `4 provenance records; all referenced logs nonempty` (`provenance.jsonl:1-4` in that directory). Existing regressions recorded 26 passes and 270 passes, respectively, with both exits 0 (`regression-suites.log:1-2`).
- [Pass] Findings 3, 6 and 7 are closed. The CLI compares read-only bytes across the refusal and prints a record-change notice when archival or rebooking replaces them. The cap decision stays with the canonical writer and exit 3 is preserved (`.relay-artifacts/gh1821-qa-packet.md:210-216,269-286`, `utils/py/gate_receipt.py:191-194,229-235,419-436`, `utils/py/rtl.py:87-119`). The twice-rebooked probe asserts two distinct replacement bookings. It prints replacement rows and exits 1 on the count-only candidate. All three probes exit 0 on the fixed code, with CLI exit 3 and the record-change notice. The stable-record regression checks still show both counted rows (`TESTS-RESULTS/2026-12-05+GH-1821/probe-rebook-twice.py.txt:11-17,30-36,51-57`, `concurrent-archive-probes.log:23-44`, `manual-check-post-fix.log:4-28` in the same directory).
- [Nit] The refreshed manual transcripts retain a machine-local scratch prefix in a truncated booking context. Replace it with `$SCRATCH` if the receipts are prepared for public reuse. `rg -n -o '/private/tmp/claude-' TESTS-RESULTS/2026-12-05+GH-1821/manual-check-{pre,post}-fix.log` exited 0 with hits at pre-fix line 61 and post-fix line 65.

Relay closed (Approved). The final allowance is consumed and no further turn is needed.


### Attestation · relay-drive — 2026-12-05T04:15:51Z
task: RELAY-gh1821-plan-qa
reviewer: codex
status: Approved
reviewed-head: ef91d2a33633d09ccb8a6799353d6616a51e006e
added-range: 40372+3757
added-sha256: 8946bdce4d71959319ecec9d3384146d467248bf7610f380521428f76e8a7319
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
