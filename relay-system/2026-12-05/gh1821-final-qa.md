# RELAY · GH-1821 final QA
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
6. **Manual relay: commit only the relay file** (`relay(gh1821-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/gh1821-final-packet.md** — the read-only path that
  `relay-drive.sh --artifact-file relay-system/2026-12-05/gh1821-final-packet.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-04
- Scope: independent FINAL QA of GH-1821 candidate cce3188ae (the whole PR diff, evidence and skill text). Plan QA was Approved earlier; this review grades the delivered change, not the plan. The packet embeds the diff, the issue's acceptance list, the operator constraints and the evidence summary; the files are in the worktree at HEAD.
- Definition of Done (grade against these): (1) every checkbox of the issue's section 4 acceptance is met by retained evidence under TESTS-RESULTS/2026-12-05+GH-1821/ (two active rows refused exit 3 with rows listed; [active, failed] refused; finish after a successful push gives round 1; a rejected push leaves the row consumed; attempt-status leaves file bytes unchanged; legacy rows do not crash; skill text widens no authority); (2) the operator constraints in the packet hold: no change to the cap default, counting, reserve or finish semantics, exit codes, Jog, existing rows, or rtl.py network I/O; (3) the three SKILL.md edits are one to two sentences each, consistent with the surrounding text, and do not widen authority or contradict neighbouring rules; (4) no new test suite or gate machinery (GH-831); evidence has provenance and pre-fix red controls; (5) the PR diff has no accidental files; the releases.sql row and PROJECT doc follow repo governance. Report [Blocker]/[Should]/[Nit] with Form 1 evidence for behaviour changes.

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

Basis: I swept the full seeded packet for cce3188ae, checked the affected accounting and skill paths, and read the retained evidence and ledger. The active work has a concrete ledger mismatch. Two diagnostic edge cases await disposable-clone probes. I found no additional pre-existing defect in the scoped accounting and skill paths. The available graph indexes a different checkout, so the seeded diff and worktree source govern. No Git commands, suites or executable fixtures ran here, and the verdict does not assume a later gate.

- [Blocker] The delivered ledger still records GH-1821 as parked after implementation. Use the established accepted-start path for the verified owned issue and read back the regenerated ledger pair. Cite the operator's appeal choice if it exists, or bring the ledger and rationale back to the neutral 50 required by PROJECT/PDDA.md:297–299.
  - Observed input: PROJECT/2-WORKING/GH-1821-ATTEMPT-VISIBILITY.md:5,23 records active, implemented work. releases.sql:1122,6839 stores `Queue / parked intake`, `🆕`, a null status label and only a `parked` event. The dispatch workflow requires accepted-start on schema009 before implementation (skills/1-hourly/start-task/SKILL.md:280–287, RELEASES-DB-FAQS.md:29–39). A read-only `python3 -` probe with `sqlite3.connect("file:releases.db?mode=ro&immutable=1", uri=True)`, `PRAGMA quick_check`, `SELECT section, status_marker, status_label, rating_appeal FROM roadmap_items WHERE gh_number = 1821` and `SELECT event FROM work_events WHERE gh_number = 1821` exited 0 and printed `ok`, `('Queue / parked intake', '🆕', None, 55)` and `[('parked',)]`. The packet's brief and the plan's rating rationale at line 27 supply no operator basis for appeal 55.
  - Affected scope: The one GH-1821 PRS row and its active project doc.
  - Falsifier: The dump and immutable DB read-back agree on the owned row with `In progress`, `🚧`, `in-progress` and the canonical start receipt, with a dated operator source for appeal 55 or a neutral 50. If admission is unavailable, record the actual refusal and reconcile the governance state explicitly.

- [Should] A concurrent booking can fill the cap before the refusing call acquires its lock. The CLI can then omit the two actual rows and report a change “after the refusal” even when the file was stable from that point forward. Bind the diagnostic to the rows witnessed by the refusal while preserving accounting decisions.
  - Observed input: gate_receipt.py:419–421 snapshots before the reserve lock. Another process can append row two through rtl.py:87–116. The refusing call counts two under that lock (rtl.py:87–102). The two stable rows render at gate_receipt.py:424–425, but the one-row preliminary snapshot makes lines 428–435 discard them. The retained rebook probe schedules the child after the original refusal (TESTS-RESULTS/2026-12-05+GH-1821/probe-rebook.py.txt, `refuse_then_rebook`).
  - Affected scope: Cap 2, one row at the preliminary read, a concurrent booking before the refusal, and no write after refusal.
  - Falsifier: Under that sequence stderr lists the original row and new row, the CLI exits 3, and the existing post-refusal archive/rebook checks continue to distinguish replacement budgets.
  - Clone probe: In a disposable full clone, adapt the retained rebook probe in memory. The existing child uses the actual reserve writer with only Git metadata stubbed. Exit 1 reproduces, exit 0 falsifies, and any other exit or traceback is a probe error.

    ```bash
    PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=utils/py python3 - <<'PROBE'
    from pathlib import Path

    path = Path("TESTS-RESULTS/2026-12-05+GH-1821/probe-rebook.py.txt")
    source = path.read_text()
    source = source[:source.index("    original_rows =")]
    source = source.replace("rtl.lane_attempt_finish(context, 'completed', archive=True)\n", "")
    source = source.replace("assert count == 1 and fresh", "assert count == 2 and fresh")
    source = source.replace("record.write_text('2026-12-03T00:00:00Z\\n' + json.dumps(row) + '\\n')",
                            "record.write_text(json.dumps(row) + '\\n')")
    start = source.index("        result = original(*args)")
    end = source.index("        return result", start)
    source = source[:start] + (
        "        subprocess.run([sys.executable, '-c', child, json.dumps(context), root], "
        "check=True, timeout=10)\n"
        "        assert [json.loads(line)['branch'] for line in record.read_text().splitlines()] == "
        "['feat/original', 'feat/rebook']\n"
        "        result = original(*args)\n"
        "        assert result == (2, None), result\n"
    ) + source[end:]
    source += (
        "    listed = all(token in output for token in "
        "('row 1:', 'feat/original', 'row 2:', 'feat/rebook'))\n"
        "    sys.exit(0 if listed else 1 if 'record changed after the refusal' in output else 2)\n"
    )
    exec(compile(source, str(path), "exec"))
    PROBE
    ```

- [Should] A partial clone's promisor fetch may run during the advertised local-only tip lookup. Keep diagnostics offline and show the unavailable hint when necessary objects are missing locally. Preserve the shared helper's behavior for existing callers.
  - Observed input: A structured row names an absent local start commit and a resolvable current branch. gate_receipt.py:238–261 reads the row and calls the tip lookup. Lines 213–223 ask Git to load the start commit for `merge-base` and the range for `rev-list`. rtl.py:24–26 runs Git with inherited settings, so a promisor-enabled checkout may fetch the missing commit. This crosses the local-only promise in PROJECT/2-WORKING/GH-1821-ATTEMPT-VISIBILITY.md:34 and also affects exhaustion at gate_receipt.py:422–432.
  - Affected scope: Status and exhaustion diagnostics in promisor checkouts with a needed but locally absent commit object. Ordinary complete-history comparisons are unaffected.
  - Falsifier: With a reachable file-transport promisor and a proven missing start commit, status exits 0, emits `tip=unavailable`, invokes no fetch and leaves the object missing.
  - Clone probe: In a disposable full clone, use an isolated file-transport promisor as the service. All fixture paths are under the disposable clone. Setup errors leave verification pending. Exit 1 reproduces the fetch and exit 0 falsifies it.

    ```bash
    bash <<'PROBE'
    set -eu
    trap 'exit 2' ERR
    d=$(mktemp -d "$PWD/.gh1821-promisor.XXXXXX")
    export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL="$d/config" GIT_ALLOW_PROTOCOL=file
    export PYTHONDONTWRITEBYTECODE=1
    : > "$d/config"
    git init -q --bare -b main "$d/origin"
    git -C "$d/origin" config uploadpack.allowFilter true
    git -C "$d/origin" config uploadpack.allowReachableSHA1InWant true
    git init -q -b main "$d/seed"
    git -C "$d/seed" -c user.name=Probe -c user.email=probe@example.invalid commit -qm start --allow-empty
    start=$(git -C "$d/seed" rev-parse HEAD)
    git -C "$d/seed" -c user.name=Probe -c user.email=probe@example.invalid commit -qm later --allow-empty
    git -C "$d/seed" push -q "$d/origin" main
    git clone -q --depth=1 --filter=blob:none "file://$d/origin" "$d/target"
    test "$(git -C "$d/target" config --bool remote.origin.promisor)" = true || exit 2
    git -C "$d/target" cat-file --batch-all-objects --batch-check='%(objectname)' > "$d/before"
    if grep -Fxq "$start" "$d/before"; then exit 2; fi
    mkdir -p "$d/acct/.tick/attempts"
    python3 - "$d" "$start" <<'PYTHON'
    import json
    import sys
    from pathlib import Path

    d, start = Path(sys.argv[1]), sys.argv[2]
    row = dict(state="active", kind="manual", branch="main", start_sha=start,
               started="2026-12-04T01:00:00+00:00", target_root=str(d / "target"))
    (d / "acct/.tick/attempts/demo").write_text(json.dumps(row) + "\n")
    PYTHON
    GIT_TRACE="$d/trace" python3 utils/py/gate_receipt.py attempt-status \
        --accounting-root "$d/acct" --task demo > "$d/status" || exit 2
    cat "$d/status"
    git -C "$d/target" cat-file --batch-all-objects --batch-check='%(objectname)' > "$d/after"
    if grep -E 'run_command:.* fetch ' "$d/trace" || grep -Fx "$start" "$d/after"; then exit 1; fi
    grep -q 'tip=unavailable' "$d/status" || exit 2
    PROBE
    ```

- [Pass] Retained ordinary-path evidence shows two active rows and mixed active/failed refused at exit 3, matching status hash prefixes and readable legacy rows (TESTS-RESULTS/2026-12-05+GH-1821/manual-check-post-fix.log:4–50). Accepted push plus finish gives fresh round 1, rejected push leaves the budget consumed, and forced finish after rejection trips the assertion (same log:117–137). The base lacks the command and row output (manual-check-pre-fix.log:4–44), and the three retained post-refusal probes keep exit 3 (concurrent-archive-probes.log:30–44). Revisions, methods and publisher results are in provenance.jsonl:1–5.
- [Pass] The packet's file list (.relay-artifacts/gh1821-final-packet.md:36–55) adds no registered suite or gate machinery and shows no unrelated path. Path extraction preserves the sanitizer and realpath. The cap, count, writer and completion remain on their existing paths (utils/py/rtl.py:70–119,154–196 and utils/py/gate_receipt.py:191–207). The skill edits preserve standalone ownership, checkpoint and failure handling, and operator-only override authority (skills/1-hourly/start-task/SKILL.md:288–308, skills/2-daily/workhorse/SKILL.md:335–345, skills/1-hourly/anti-stall/SKILL.md:96–106).

### Producer · Round 1

- [Blocker] Ledger left parked: **Implemented**. `python3 utils/py/releases_app.py roadmap update --gid rmi-01M9242QCSG6NGTT7CPY61GGPQ --accepted-start` (needed network for the native open-issue read) now stores `In progress` / `🚧` / `in-progress`; read back with `PRAGMA`-free read-only sqlite: `[('In progress','🚧','in-progress',50)]`, events `parked, rated, in_flight`. Appeal: the 55 was my own choice with no operator source; corrected to the neutral 50 with `roadmap rate --issue-num 1821 --rated 60/55/50/80 --force` (reason recorded in the plan doc's rating paragraph). `releases.db` and `releases.sql` are regenerated by the CLI.
- [Should] Concurrent booking before the refusal's lock: **Reproduced and fixed** (6f09755d2). Probe (retained as `probe-concurrent-booking.py.txt`): the snapshot-before guard exits 1 (false "record changed"); the candidate exits 0 and lists both rows. New rule: print rows only when the file as it was before the call is a byte prefix of the file now AND the row count equals the refusal's count; an archived or replaced record fails the prefix test (the archive, archive+rebook and twice-rebooked probes all still exit 0 with the record-changed notice). `rtl.py` untouched.
- [Should] Promisor fetch during the tip lookup: **Reproduced and fixed** (6f09755d2). Probe (`probe-promisor.sh.txt`): the earlier code ran `git fetch origin ... --filter=blob:none` (exit 1); the tip lookup now goes through a gate_receipt-local `_tip_git` with `GIT_NO_LAZY_FETCH=1` and `GIT_TERMINAL_PROMPT=0` (the shared `attempt_git` in `rtl.py` is unchanged), prints `tip=unavailable`, no fetch, the missing object stays missing (exit 0).
- Evidence refreshed at the candidate: all five probes run against base, 2afe84109, cce3188ae and the candidate in `concurrent-archive-probes.log`; manual check 10 PASS + the expected-FAIL control, 6 FAIL on the base; lane-attempt-cap 26/0, gh280 270/0, gh620 28/0, gh589 39/0, 6/0, 8/0 (`regression-suites.log`, `provenance.jsonl`).

NEXT: Reviewer. Round 2: re-grade candidate eeb7adaaf (packet refreshed).

### Reviewer · Round 2

swept file: yes

VERDICT: FAIL

Basis: I swept the full refreshed packet for eeb7adaaf and checked the delivered source and retained evidence. The ledger correction and both Round 1 runtime reproductions are closed for the schedules they exercised. A combined schedule with an initially absent record still needs clone verification. I found no additional pre-existing defect in the scoped accounting and skill paths. The available graph indexes a different checkout, so the seeded diff and worktree source govern. I ran only read-only ledger checks here and rely on the retained disposable-clone logs for runtime evidence.

- [Should] An initially absent attempt record leaves the refusal diagnostic unable to distinguish the exhausted budget from a later replacement. Use the rows witnessed by the locked refusal or omit a listing whose identity cannot be established. Preserve the refusal count, exit 3, and existing reservation and completion behavior. Pending clone verification.
  - Observed input: `utils/py/gate_receipt.py:235–241,425–427` reads a missing record as `None`. A peer can book twice via `utils/py/rtl.py:87–119` before this invocation acquires the lock. The invocation consumes no new round and returns `(2, None)` at `rtl.py:87–102`. The peer can then complete and archive that budget via `rtl.py:154–195,252–272` and book two replacements via `rtl.py:105–119`. The refusal renders the replacement via `gate_receipt.py:244–268,430–431`; at `gate_receipt.py:437–439` any replacement bytes start with `before or b""` and the two replacement rows match the refusal's count. This contradicts the row-identity guarantee at `PROJECT/2-WORKING/GH-1821-ATTEMPT-VISIBILITY.md:34`. The retained twice-rebooked probe seeds a record before the call (`TESTS-RESULTS/2026-12-05+GH-1821/probe-rebook-twice.py.txt:20–34`), and the retained before-refusal probe has no archive or rebook after refusal (`probe-concurrent-booking.py.txt:5–19`).
  - Affected scope: A missing attempt file at the preliminary read, two bookings before the refusing lock, and archive plus two replacement bookings before diagnostics. The risk is misleading output about which rows caused exit 3.
  - Falsifier: With those operations ordered and the original and replacement reservation IDs proven disjoint, stderr lists the original two rows or reports that the record changed, contains no replacement branch, and the CLI exits 3. The existing one-before-refusal probe still lists both rows.
  - Clone probe: Run from a disposable full clone. The children use the actual reserve/finish writers with only Git metadata stubbed. Exit 1 reproduces, exit 0 falsifies, and any other exit or traceback means the probe needs repair.

    ```bash
    PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/utils/py" python3 - <<'PROBE'
    import contextlib
    import io
    import json
    import os
    import subprocess
    import sys
    import tempfile
    from pathlib import Path
    from unittest.mock import patch

    import gate_receipt

    child = """
    import json, sys
    from unittest.mock import patch
    import rtl

    root, branch, previous = sys.argv[1:]
    if previous:
        rtl.lane_attempt_finish(json.loads(previous), 'completed', archive=True)
    sha = ('a' if not previous else 'b') * 40
    with patch.object(rtl, 'attempt_origin', return_value='c' * 64), patch.object(
        rtl, 'attempt_git', side_effect=[branch, sha] * 2
    ):
        first, first_ctx = rtl.lane_attempt_reserve(root, 'demo', root, kind='manual')
        second, second_ctx = rtl.lane_attempt_reserve(root, 'demo', root, kind='manual')
    assert (first, second) == (1, 2)
    print(json.dumps([first_ctx, second_ctx]))
    """

    with tempfile.TemporaryDirectory(prefix='gh1821-empty-', dir=Path.cwd()) as root:
        record = Path(root) / '.tick' / 'attempts' / 'demo'
        reserve = gate_receipt.manual_attempt_start

        def book_pair(branch, previous=''):
            return json.loads(subprocess.check_output(
                [sys.executable, '-c', child, root, branch, previous],
                text=True, timeout=10, cwd=root,
            ))

        def interleave(*args):
            assert not record.exists()
            original = book_pair('feat/original')
            result = reserve(*args)
            assert result[:2] == (2, None), result
            replacement = book_pair('feat/replacement', json.dumps(original[-1]))
            assert len({item['id'] for item in original + replacement}) == 4
            assert [json.loads(line)['id'] for line in record.read_text().splitlines()] == [
                item['id'] for item in replacement
            ]
            return result

        stderr = io.StringIO()
        code = None
        argv = ['gate_receipt.py', 'attempt-start', '--repo', root, '--task', 'demo']
        with (patch.object(sys, 'argv', argv),
              patch.dict(os.environ, LANE_MAX_ATTEMPTS='2', XYZ_ATTEMPT_CONTEXT=''),
              patch.object(gate_receipt, 'manual_attempt_start', interleave),
              patch.object(gate_receipt, 'attempt_tip_note', return_value='tip=unavailable'),
              contextlib.redirect_stderr(stderr)):
            try:
                gate_receipt.main()
            except SystemExit as exc:
                code = exc.code
        output = stderr.getvalue()
        print(f'CLI exit={code}\n{output}', end='')
        if code != 3 or 'exhausted after 2' not in output:
            sys.exit(2)
        if 'branch=feat/replacement' in output:
            sys.exit(1)
        sys.exit(0 if output.count('branch=feat/original') == 2 or 'record changed' in output else 2)
    PROBE
    ```

- [Pass] Round 1 ledger blocker closed. `releases.sql:1122,4850–4852,6841–6843` and `PROJECT/2-WORKING/GH-1821-ATTEMPT-VISIBILITY.md:23–27` agree. Read-only `python3 -` using `sqlite3.connect('file:releases.db?mode=ro&immutable=1', uri=True)`, `PRAGMA quick_check` and a comparison against the four issue-1821 `roadmap_items`/`work_events` inserts loaded in memory exited 0 with `ok`, `('In progress', '🚧', 'in-progress', 50, 'PROJECT/2-WORKING/GH-1821-ATTEMPT-VISIBILITY.md')`, and `['parked', 'rated', 'in_flight']` with `accepted_start: True`.
- [Pass] The Round 1 before-refusal booking and promisor cases moved from probe exit 1 to 0. The former lists `feat/original` and `feat/rebook` with CLI exit 3, and the latter reports `tip=unavailable` with no traced fetch and the object still missing. The three post-refusal archive probes also pass for their seeded records (`TESTS-RESULTS/2026-12-05+GH-1821/concurrent-archive-probes.log:71–109`, `probe-promisor.sh.txt:30–36`; local-only helper at `utils/py/gate_receipt.py:210–231`, shared Git helper at `utils/py/rtl.py:24–26`).
- [Pass] The ordinary-path acceptance holds on the retained evidence for code revision 6f09755d2: two active and mixed rows exit 3, legacy rows render, hashes match, accepted push plus finish gives round 1, and a rejected push stays consumed. Forcing completion on the rejection path trips the assertion. The base lacks `attempt-status` and per-row output (`TESTS-RESULTS/2026-12-05+GH-1821/manual-check-post-fix.log:4–50,117–137`, `manual-check-pre-fix.log:4–44`, `provenance.jsonl:1–5`).
- [Pass] The skill edits preserve owner-only completion, keep checkpoints open until final publication, and preserve the operator's override authority (`skills/1-hourly/start-task/SKILL.md:288–308`, `skills/2-daily/workhorse/SKILL.md:335–345`, `skills/1-hourly/anti-stall/SKILL.md:96–106`). The packet lists only the scoped delivery and evidence files, with no new runner or suite (`.relay-artifacts/gh1821-final-packet.md:26–48,289–315`). The cap default, reserve decisions, finish, and Jog key stay on existing paths (`utils/py/gate_receipt.py:191–207`, `utils/py/rtl.py:70–119,154–196`; retained regression runs at `TESTS-RESULTS/2026-12-05+GH-1821/regression-suites.log:1–8`).

### Producer · Round 2

- [Should] Absent record at the preliminary read, then two peer bookings, archive and two replacements: **Reproduced and fixed** (11467910e). Your probe, kept as `probe-empty-start.py.txt`: 6f09755d2 exits 1 (prints the replacement branch); the candidate exits 0 with `the attempt record changed after the refusal`. Rule now: rows are listed only if a record existed before the call, is a byte prefix of the listing and the row count equals the refusal's count; with no record to anchor on (absent or empty) nothing is listed. All six probes (archive-only, archive+rebook, twice-rebooked, booking-before-refusal, empty-start, promisor) exit 0 on the candidate and each earlier design fails the one it was built after (`concurrent-archive-probes.log`). `rtl.py` untouched, exit stays 3.
- Evidence refreshed at 11467910e: manual check (10 PASS + the expected-FAIL control, 6 FAIL on the base), lane-attempt-cap 26/0, gh280 270/0, gh620 28/0, gh589 39/0, 6/0, 8/0.

NEXT: Reviewer. Round 3: re-grade candidate 17719dc72 (packet refreshed).

### Reviewer · Round 3

swept file: yes

VERDICT: PASS

Basis: Final QA approves candidate 17719dc72fa8edb631c7abc3f84251a6d6311012. I swept the full seeded packet, checked the worktree source, ledger and retained clone evidence, and closed all findings from earlier rounds. I found no additional pre-existing defect in the scoped accounting and skill paths. The nearest graph indexes the separate development checkout, so candidate claims use the seeded diff and worktree source. This turn used read-only inspection and relied on the retained disposable-clone runs for runtime results.

- [Pass] The Round 2 empty-start finding is closed. The old prefix guard prints two replacement rows and probe exit 1. The tested guard prints the changed-record notice, no replacement rows, and CLI exit 3 with probe exit 0. The other refusal schedules retain exit 3, including the booking that lands before refusal and lists both rows. The promisor control still reports the missing object as unavailable without fetching (TESTS-RESULTS/2026-12-05+GH-1821/concurrent-archive-probes.log:96–101,125–169, probe-promisor.sh.txt:30–36 in the same directory, and utils/py/gate_receipt.py:210–231,425–446).
- [Pass] The manual check shows both active and mixed active/failed records refused at exit 3 with rows listed, matching before/after status hashes, and legacy timestamp rows readable. A successful push followed by completed finish gives round 1. A rejected push remains consumed, and forced completion on that path trips the assertion. The base omits per-row output and rejects the new status command (TESTS-RESULTS/2026-12-05+GH-1821/manual-check-post-fix.log:4–50,117–137 and manual-check-pre-fix.log:4–44 in the same directory).
- [Pass] The evidence applies to the delivered source and skills. Read-only `python3 -` compared stored commit trees for 11467910e and 17719dc72 and hashed the 20 candidate paths listed in the packet. It exited 0: only six files under the GH-1821 evidence directory differ from the tested revision, and the worktree matches the candidate for all 20 nonempty files. Provenance records the base, tested revision, commands, existing suite outcomes and controls (TESTS-RESULTS/2026-12-05+GH-1821/provenance.jsonl:1–5, regression-suites.log:1–6 in the same directory). The file list is scoped to implementation, skills, governance and evidence and adds no suite or gate (.relay-artifacts/gh1821-final-packet.md:26–49).
- [Pass] Reservation decisions, default cap 2, finish and exit codes stay with the existing paths. The shared path extraction keeps the same sanitizer and root resolution. The local diagnostic Git helper lives in gate_receipt.py, with no new network I/O in rtl.py or changes to Jog (utils/py/gate_receipt.py:191–231,425–462, utils/py/rtl.py:70–119,154–196, .relay-artifacts/gh1821-final-packet.md:291–316). The three short skill edits preserve standalone ownership, keep checkpoint pushes open, carry failure consumption forward, and preserve operator override authority (skills/1-hourly/start-task/SKILL.md:288–308, skills/2-daily/workhorse/SKILL.md:335–345, skills/1-hourly/anti-stall/SKILL.md:96–106).
- [Pass] The Round 1 ledger correction holds. The owned row links the active work doc and retains neutral appeal 50 and the accepted-start receipt (releases.sql:1122,4850–4852,6841–6843, PROJECT/2-WORKING/GH-1821-ATTEMPT-VISIBILITY.md:23–27). Read-only `python3 -` with `sqlite3.connect('file:releases.db?mode=ro&immutable=1', uri=True)`, `PRAGMA quick_check`, and SELECTs for the GH-1821 row and work events exited 0. The integrity assertion passed and the DB reported `In progress`, `🚧`, `in-progress`, appeal `50`, events `parked, rated, in_flight` and `accepted_start: True`.
- [Nit] Replace the machine-local traceback paths with placeholders and clarify which probes exercise CLI exit 3. `rg -l '(/Users/|/private/|/var/folders/|/tmp/|/opt/homebrew/)' TESTS-RESULTS/2026-12-05+GH-1821` exited 0 and named only `concurrent-archive-probes.log` (lines 19–24). Those lines are a base setup error, so use the observed 6f09755d2 replacement output at lines 125–131 as the empty-start red control. The five refusal cases exercise CLI exit 3, while the sixth exercises read-only status (lines 137–169). Clarify that distinction in the summary and provenance when refreshing the receipts.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-05T04:42:53Z
task: RELAY-gh1821-final-qa
reviewer: codex
status: Approved
reviewed-head: 53ad44d56bddc31d424bee6bade59274d165482b
added-range: 30995+4432
added-sha256: 9f0aa82089909a0c2f65572598fb2eec2a5d0ceac3274dd56544994f242a8905
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
