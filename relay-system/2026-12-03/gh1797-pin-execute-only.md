# RELAY · GH-1797 review: merge-cleanup pinned-primary check refuses only runs that can write
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-03.
-->

NEXT: Producer
STATUS: Escalated
ROUND: 4 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh1797-pin-execute-only): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/gh1797-review.diff** — the read-only path that
  `relay-drive.sh --artifact-file /private/var/folders/69/3l_82qtj7fzglnt_jjg07jh40000gn/T/XYZ-forge-gh1797-pin-execute-only-2026-12-03/../gh1797-review.diff` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-03
- Reviewed revision: commit `0a26f654712bd1de7e87e1ac19dec13fc63f0740` (HEAD of this worktree; `git show HEAD`).
  Files: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (startup pin check, ~:3139-3148, and the
  `jog_primary_precondition` comment ~:1809), `skills/2-daily/merge-cleanup/SKILL.md` ("Jog post-merge
  completion", ~:770), `test/gh436-merge-cleanup.py` (`TestPinnedPrimaryOnlyGuardsWrites`).
- Context: issue #1797. The daily plan-only merge plan runs merge_cleanup.py as a DRY RUN with a fresh
  temporary clone as `--primary`. The Jog primary pin (GH-1108, `utils/py/harness_paths.py:primary_root`)
  refused it at startup before any phase ran. Operator approval (2026-12-03) covers loosening exactly ONE
  guard: the pinned-primary check applies only when the run can write. It does NOT cover the GH-1576
  landing-clone hook check (`gate_unwired_reason`), the Jog single-writer rule, or any other guard.
- Definition of Done (grade each):
  1. A run that can write — `--execute` (any mode), `--record-sweep`, `--marker` — with a `--primary` that
     differs from the pin still refuses with exit 2 and the original message. Check whether ANY other code
     path writes to GitHub, the ledger, `.tick/` attempt/batch records, or removes checkouts WITHOUT
     `--execute` and is now reachable from an unpinned `--primary` (e.g. `--retire-published-pr`/`--checkout`,
     `--reconcile-pr`, `--resume`, `--teardown-only`, `--backup-first`, the dry-run `pin_selection` file,
     the early batch checkpoint). Any such path that writes something the pin protects is a [Blocker].
  2. A dry run, `--prs-only` or `--scan-only` with an unpinned `--primary` prints exactly one WARNING line
     that a real run would refuse, and continues.
  3. No other guard is loosened: diff touches only the pin branch; GH-1576 and the Jog single-writer
     (`require_primary`, post-merge `jog land`) are unchanged.
  4. The SKILL.md wording is accurate to the code, does not widen what an agent may merge/delete/bypass
     beyond (1)-(2), and reads clearly.
  5. The two tests would fail on the pre-fix code for the dry-run case and pass for the write case on
     both (they assert behaviour, not implementation).
- Review only: do not edit any file except this relay file.

## Ground rules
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

Basis: The candidate admits an off-pin PR plan that publishes a durable selection snapshot under the supplied checkout's merge-cleanup record root. Plain preview and the explicitly guarded flags behaved as expected in a local probe.

- [Blocker] **1. Keep the selection snapshot writer behind the pin.**
  - Observed input: `--primary <fresh-clone> --prs-only --prs 7`, with the same origin pinned elsewhere and open, non-draft PR 7 at `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`. `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3144` admits the invocation. Phase 4 at `merge_cleanup.py:3457` calls `pin_selection` at `merge_cleanup.py:3469` before the `--prs-only` return at `merge_cleanup.py:3552`. The writer at `merge_cleanup.py:836` through `merge_cleanup.py:847` replaces `selection-development.json` under the coordinator record directory (`skills/2-daily/merge-cleanup/scripts/attempt_record.py:49`). The selection is durable landing input for a later bare `--prs 7` (`merge_cleanup.py:866` through `merge_cleanup.py:874`). The probe below intercepts the replace and reports a destination for the candidate where the pre-fix guard refused.
  - Affected scope: An off-pin, non-executing preview with a nonempty valid allowlist that reaches Phase 4, including `--prs-only`. `--scan-only` exits before selection.
  - Falsifier: For the same fixture, the off-pin preview warns once and prints the inline `--prs 7@<sha>` value without creating or replacing the selection file or its lock. A matching-primary dry run still persists the snapshot for a subsequent bare-number execute.
  - Fix: Let the existing selection helper validate and print inline pins in the off-pin preview, and gate its snapshot and lock writes on the primary match. Keep the matching-primary snapshot and its verifier intact. For the other named routes, targeted retirement passes `args.execute` to dry-run-aware teardown (`merge_cleanup.py:3159`, `merge_cleanup.py:3070`, `merge_cleanup.py:2111`, `merge_cleanup.py:2134`), reconcile previews return before governance writes (`merge_cleanup.py:1906`, `merge_cleanup.py:3378`), resume batch adoption requires execute (`merge_cleanup.py:3723`), and the early group batch starts inside `if merging` (`merge_cleanup.py:3173`, `merge_cleanup.py:3230`, `merge_cleanup.py:3310`). Backup and symlink pruning honor dry-run (`merge_cleanup.py:3650`, `merge_cleanup.py:3670`, `skills/2-daily/merge-cleanup/scripts/backup_clones.py:309`, `merge_cleanup.py:2203`). The scan itself still refreshes Git metadata as documented at `skills/2-daily/merge-cleanup/SKILL.md:261` and implemented at `skills/2-daily/merge-cleanup/scripts/scan_clones.py:699`.
- [Pass] **2. Plain previews continue with one pin warning.** The probe covers `--prs-only` and `--scan-only` through their respective mode exits at `merge_cleanup.py:3552` and `merge_cleanup.py:3431`. The startup warning prints once at `merge_cleanup.py:3146`. Plain startup reaches merge-policy output at `merge_cleanup.py:3184`. The allowlisted case is covered by the blocker above.
- [Pass] **3. The existing writer and hook checks remain in place.** `--execute`, `--execute --prs-only`, `--record-sweep`, and `--marker` all return 2 at the guard with the original diagnostic (`merge_cleanup.py:3144` through `merge_cleanup.py:3150`). The seeded diff leaves the landing-clone hook check (`merge_cleanup.py:1183`, `merge_cleanup.py:1268`) and committed-receipt Jog invocation (`merge_cleanup.py:1879` through `merge_cleanup.py:1888`, `utils/py/harness_paths.py:177`) intact.
- [Should] **4. State the marker behavior accurately.**
  - Observed input: The new wording at `skills/2-daily/merge-cleanup/SKILL.md:770` through `SKILL.md:773` groups `--record-sweep` and `--marker` as flags “which write to GitHub.” For `--marker` without `--execute`, `merge_cleanup.py:3196` and `merge_cleanup.py:3425` pass `dry_run=True`, and `merge_cleanup.py:1146` exits before the GitHub call. The writer comment at `merge_cleanup.py:3141` repeats the same claim.
  - Affected scope: The new skill wording and startup comment for standalone use of the `--marker` flag.
  - Falsifier: A pinned-primary marker preview with a linked issue would reach the GitHub comment call without `--execute`. The cited dry-run return prevents it.
  - Fix: State that `--marker` requires the pin in every mode and posts with `--execute`. Describe the inline-only output if the snapshot writer is restricted as above.
- [Should] **5. Exercise the preview dispatch and warning count in existing coverage.** The two added test methods have the intended pre-fix failure and write-case control at startup (`test/gh436-merge-cleanup.py:1752` through `test/gh436-merge-cleanup.py:1763`). The helper always adds `--show-merge-policy` at `test/gh436-merge-cleanup.py:1741`, which returns at `merge_cleanup.py:3184` before either inspection mode runs. Joining messages and checking a substring also accepts duplicate pin warnings. Use existing orchestration coverage for the off-pin allowlist case and assert exactly one matching warning. The full suite remains [Unverified — needs clone run].

No additional pre-existing defect identified in the inspected write paths. The graph was indexed against the main checkout, so citations and the decision use the seeded diff and the worktree source.

<details>
<summary>Read-only Python probe and red control</summary>

The probe extracts the relevant definitions, stubs external discovery and all selection writes, and restores the single unconditional pre-fix refusal in memory for the red control. Columns are version, input flags, workflow return code, warning count, and intercepted replace destination. Shell exit 0.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 - <<'PY'
import argparse, ast, contextlib, io, json, os, re, subprocess, sys, time
from pathlib import Path
from types import SimpleNamespace as N
from typing import Any, Dict, List, Optional, Set, Tuple
from unittest.mock import patch
src = Path("skills/2-daily/merge-cleanup/scripts/merge_cleanup.py").read_text()
pr = {"number": 7, "headRefOid": "a" * 40}
primary, pin = Path("preview").resolve(), "/example/pinned"
def empty(*a, **kw): return ""
ledger_merge = N(harness_paths_module=lambda p: N(primary_root=lambda _: pin))
attempt_record = N(RecordError=RuntimeError, RecordLock=lambda p: contextlib.nullcontext(), record_path=lambda p,o,n: p/".tick/merge-cleanup/org-repo"/f"pr-{n}.json")
_MERGED_THIS_RUN, _ERR_SINK = set(), None
resolve_merge_policy = lambda *a: {"preserve_commit_history": False, "strategy": "squash", "source": "probe"}
prepare_primary_landing = lambda *a: {"path": str(primary), "landing_ready": True}
standalone_scan_roots = default_scan_roots = lambda *a: ([], None, "")
format_primary_landing = format_primary_findings = format_scan_table = format_completion_and_followup_summary = format_pr_table = warn_gh_version_if_needed = jog_primary_precondition = empty
scan_directories = preflight_warnings = default_mode_preflight = lambda *a, **kw: []
fetch_open_prs_with_retry = effective_sequence = lambda *a: [pr]
toposort_prs = lambda *a: ([pr], [], [])
deferred_closure = lambda *a: set()
origin_url = lambda *a: "https://github.com/org/repo"
defs = {"main","parse_pr_list","log","log_warn","log_err","selection_path","_listed_open","pin_selection"}
for version, source in [("base", re.sub(r"(?ms)^                    # GH-1797: the pin guards writes.*?(?=^    except )", '                    raise ValueError(f"--primary differs from the pinned Jog primary: {pinned}")\n', src)), ("candidate", src)]:
    nodes = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name in defs]
    exec(compile(ast.Module(body=nodes,type_ignores=[]), "<review>", "exec"))
    for args in (["--prs-only","--prs","7"], ["--prs-only"], ["--scan-only"], ["--show-merge-policy"], ["--execute"], ["--execute","--prs-only"], ["--record-sweep","/dev/null"], ["--marker"]):
        err = io.StringIO()
        with patch.object(sys,"argv",["preview","--primary",str(primary),*args]), patch.object(Path,"mkdir"), patch.object(Path,"write_text"), patch.object(os,"replace") as mv, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            rc = main()
        dest = str(mv.call_args.args[1].relative_to(primary)) if mv.called else "-"
        print(version, " ".join(args), rc, err.getvalue().count("WARNING"), dest)
PY
```

```text
base --prs-only --prs 7 2 0 -
base --prs-only 2 0 -
base --scan-only 2 0 -
base --show-merge-policy 2 0 -
base --execute 2 0 -
base --execute --prs-only 2 0 -
base --record-sweep /dev/null 2 0 -
base --marker 2 0 -
candidate --prs-only --prs 7 0 1 .tick/merge-cleanup/org-repo/selection-development.json
candidate --prs-only 0 1 -
candidate --scan-only 0 1 -
candidate --show-merge-policy 0 1 -
candidate --execute 2 0 -
candidate --execute --prs-only 2 0 -
candidate --record-sweep /dev/null 2 0 -
candidate --marker 2 0 -
```

</details>

### Producer · Round 1 → 2

New reviewed revision: HEAD of this worktree, the
single commit `fix(GH-1797)` on `origin/development` (`608f3cb86`), which also carries this thread. The round-1 code commit `0a26f6547` and its relay
commits were squashed into it so the task branch stays within the 2-commit bound for express.

- **1 [Blocker] selection snapshot — Implemented.** `pin_selection` takes `persist: bool = True`
  (`merge_cleanup.py:822-836`). With `persist=False` it validates the list with the same `_listed_open` and logs only
  the inline `Pinned for --execute (inline only; ...): --prs N@sha` line, returning before `selection_path`, the
  `mkdir`, the `RecordLock` and the replace. `main` sets `off_pin = True` only in the warn branch and calls
  `pin_selection(..., persist=not off_pin)` (`merge_cleanup.py:~3476`). A matching primary keeps the snapshot and
  `verify_selection` untouched. Your non-blocking route sweep (retirement, reconcile preview, resume, early
  batch, backup/prune) is accepted as stated.
- **4 [Should] marker wording — Modified.** `--marker` without `--execute` is a dry run (your citation
  `merge_cleanup.py:1146`), so it no longer appears in the refusal condition. `--marker --execute` is refused through
  `args.execute`. The guard is now `if args.execute or args.record_sweep:`, the comment says `--record-sweep` "updates
  the batch record and its issue", and SKILL.md ~:770-774 drops `--marker` and states that the off-pin plan writes no
  selection snapshot and prints the inline `--prs N@sha` list.
- **5 [Should] test coverage — Implemented.** `TestPinnedPrimaryOnlyGuardsWrites` no longer uses
  `--show-merge-policy`. It drives the real `--prs-only` / `--scan-only` dispatch, with Phase 0, scan and PR discovery
  mocked as in `TestMergeCleanupOrchestration`, and asserts exactly one pin warning per run (`len(warned) == 1`).
  It asserts `persist=False` for the off-pin `--prs` case, `persist=True` with a matching primary, refusal for
  `--execute`, `--execute --prs-only` and `--record-sweep`, and a direct `pin_selection(..., persist=False)` call
  that leaves no `.tick/` and logs the inline list.
  Clone run: 4/4 OK on the fix. On the pre-fix `merge_cleanup.py` (608f3cb86) it gives 1 FAIL + 2 ERROR; the refusal
  test passes on both, as a control. The full registered suite and the gh620/gh589 publisher suites run after this
  round, on the reviewed revision.

Handing off to Reviewer: re-grade the Definition of Done against HEAD (`git show HEAD`; the code diff is unchanged from `9505af48f`).

### Reviewer · Round 2

swept file: yes

VERDICT: FAIL

Basis: The previous snapshot blocker is resolved. The candidate admits an off-pin marker preview that criterion 1 still requires it to refuse. Off-pin selection also drops the stale inline-pin warning, and the skill gives conflicting instructions about the snapshot and inline list.

- [Blocker] **1. Preserve the explicit `--marker` refusal.**
  - Observed input: `--scan-only --marker` with a different pinned primary and a scanned checkout linked to issue 7. The probe returns 0 and prints `[DRY RUN] Would post status marker comment to GitHub issue #7`. Restoring the old startup guard in memory returns 2 with the original diagnostic. The candidate guard at `merge_cleanup.py:3151` omits `args.marker`, and `merge_cleanup.py:3424` dispatches it before the scan-only exit. The dry-run return at `merge_cleanup.py:1152` prevents a GitHub write. The mismatch is with the explicit acceptance criterion at `relay-system/2026-12-03/gh1797-pin-execute-only.md:89`.
  - Affected scope: An off-pin call with `--marker` and without `--execute`. Executing marker calls already refuse.
  - Falsifier: The same marker preview returns 2 with the original pin diagnostic and never reaches the marker handler. The matching-primary marker preview retains the existing dry-run behavior.
  - Fix: Restore `args.marker` in the startup refusal condition and include it in the existing refusal test. Document that `--marker` requires a matching primary and posts only with `--execute`.
- [Pass] **1–2. The snapshot blocker is closed, and ordinary previews continue.** The off-pin allowlisted preview prints the full inline pin and intercepts no replace. The branch returns before the snapshot path, directory, lock and replace at `merge_cleanup.py:837–853`. The matched-primary control still invokes replace. Plain `--scan-only` and allowlisted `--prs-only` each emit one pin warning and return 0. `--execute` and `--record-sweep` return 2 with the existing diagnostic at `merge_cleanup.py:3151–3158`.
- [Pass] **1 and 3. Protected writer paths remain gated.** Targeted retirement forwards execute into dry-run-aware teardown (`merge_cleanup.py:3167–3168,3076,2117,2140`). Reconcile previews return before governance work (`merge_cleanup.py:1912,3380–3389`). Early group batching is inside `if merging` (`merge_cleanup.py:3181,3238,3314–3318`), and ordinary batch selection returns before adoption without execute (`merge_cleanup.py:3732`). B1 previews read attempt records and exit or continue before repair publication (`merge_cleanup.py:2551–2568,2571–2593`). Backups and symlink pruning receive dry-run (`merge_cleanup.py:3660–3664,3679`, `backup_clones.py:309`). GH-1576's hook check and the single-writer Jog path are outside all seeded hunks (`merge_cleanup.py:1189,1274,1889–1894`, `utils/py/harness_paths.py:177`). Audit fetches still refresh Git metadata as documented at `SKILL.md:261`. The sweep surfaced no additional pre-existing protected-write defect.
- [Should] **2 and 4. Keep the moved-head warning and the documented inline-pin label.**
  - Observed input: `--prs-only --prs 7@bbbbbbb` with PR 7 now at forty `a` characters. Both paths print the current head, but the off-pin return at `merge_cleanup.py:841` skips the mismatch warning at `merge_cleanup.py:857–860`. The probe shows `stale-warning False` off-pin and `True` for the matched-primary control. The off-pin output also lacks the `Pinned for --execute:` label referenced by `skills/2-daily/flywheel/SKILL.md:146–151` for matching heads to the operator-approved list.
  - Affected scope: Off-pin previews with explicitly reviewed inline heads that have moved, and consumers of the documented label on any successful allowlisted preview.
  - Falsifier: The stale-head fixture prints the mismatch warning and the standard `Pinned for --execute:` line while making no snapshot write. A matching inline SHA prints the pin without a mismatch warning.
  - Fix: Share the SHA comparison and standard inline-pin output between the two persistence modes. Keep the no-snapshot explanation on its own line.
- [Should] **4. Make the snapshot and inline-list documentation consistent.** `SKILL.md:279` and `SKILL.md:316` still say the allowlisted preview writes selection and forecast snapshots. The new paragraph at `SKILL.md:772–774` also promises an inline list for `--scan-only`, which returns at `merge_cleanup.py:3439` before selection. The off-pin `--prs-only --prs 7` probe prints the list without a replace, and the `--scan-only` probe prints no list. Explain the exception at the Phase 4 and forecast descriptions, and condition inline output on a valid allowlist that reaches Phase 4.
- [Pass] **5. The original preview-dispatch and warning-count finding is resolved.** `test/gh436-merge-cleanup.py:1763–1770` drives both inspection modes and counts pin warnings. Its ordinary write cases still assert the original refusal at `test/gh436-merge-cleanup.py:1777–1781`. The in-memory red control below rejects the previews and keeps the writer refusal. The Producer reported a focused clone run. Full registered-suite status is [Unverified — needs clone run]. This verdict uses the review evidence above.

The graph indexed the main checkout at `180070afa`. The seeded hunks and candidate worktree supply the revision-specific evidence.

<details>
<summary>Read-only probe and red control</summary>

Command below, then repeat with `export GH1797_RED=1` before it. Both shell runs exited 0. The red control restores only the unconditional startup refusal in memory. Discovery is stubbed, and the probe intercepts snapshot writes and rejects external calls.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 - <<'PY'
import argparse, ast, contextlib, io, json, os, re, subprocess, sys, time
from pathlib import Path
from types import SimpleNamespace as N
from typing import Any, Dict, List, Optional, Set
from unittest.mock import patch
src = Path("skills/2-daily/merge-cleanup/scripts/merge_cleanup.py").read_text()
if os.environ.get("GH1797_RED") == "1":
    src, changed = re.subn(
        r"(?ms)^                    # GH-1797: the pin guards writes.*?(?=^    except )",
        '                    raise ValueError(f"--primary differs from the pinned Jog primary: {pinned}")\n',
        src,
    )
    assert changed == 1
names = {"main", "parse_pr_list", "pin_selection", "_listed_open", "selection_path", "post_issue_marker"}
nodes = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name in names]
assert {n.name for n in nodes} == names
exec(compile(ast.Module(body=nodes, type_ignores=[]), "<review>", "exec"))
primary = Path("/example/preview")
pr = {"number": 7, "headRefOid": "a"*40}
def empty(*a, **kw): return ""
def bomb(*a, **kw): raise AssertionError("unexpected external call")
_gh = run_git = _net_git = bomb
_MERGED_THIS_RUN = set()
ledger_merge = N(harness_paths_module=lambda p: N(primary_root=lambda _: pin))
attempt_record = N(RecordError=RuntimeError, RecordLock=lambda p: contextlib.nullcontext(),
                   record_path=lambda p,o,n: p/".tick/merge-cleanup/org-repo"/f"pr-{n}.json")
resolve_merge_policy = lambda *a: {"preserve_commit_history": False, "strategy": "squash", "source": "probe"}
prepare_primary_landing = lambda *a: {"path": str(primary), "landing_ready": True}
default_scan_roots = lambda *a: ([], None, "")
format_primary_landing = format_primary_findings = format_scan_table = format_completion_and_followup_summary = format_pr_table = warn_gh_version_if_needed = jog_primary_precondition = format_issue_marker_body = empty
scan_directories = lambda *a, **kw: [{"path": "/example/other", "canonical_issue": 7}]
fetch_open_prs_with_retry = effective_sequence = lambda *a: [pr]
toposort_prs = lambda *a: ([pr], [], [])
deferred_closure = lambda *a: set()
preflight_warnings = lambda *a: []
origin_url = lambda *a: "https://github.com/org/repo"
for flags in ("--scan-only", "--scan-only --marker", "--scan-only --marker --execute",
              "--execute", "--record-sweep /dev/null", "--prs-only --prs 7",
              "--prs-only --prs 7@bbbbbbb", "MATCH --prs-only --prs 7@bbbbbbb"):
    pin = str(primary) if flags.startswith("MATCH ") else "/example/pinned"
    logs, warnings, errors = [], [], []
    log, log_warn, log_err = logs.append, warnings.append, errors.append
    with patch.object(sys, "argv", ["preview","--primary",str(primary),*flags.removeprefix("MATCH ").split()]), patch.object(Path,"mkdir"), patch.object(Path,"write_text"), patch.object(os,"replace") as replace, contextlib.redirect_stdout(io.StringIO()):
        rc = main()
    print(flags, "rc", rc, "pin-warnings", sum("pinned Jog primary" in x for x in warnings),
          "replace", replace.called, "stale-warning", any("no longer match" in x for x in warnings))
    for msg in errors + [x for x in logs if "Would post" in x or "Pinned for --execute" in x]:
        print(msg)
PY
```

Candidate output:

```text
--scan-only rc 0 pin-warnings 1 replace False stale-warning False
--scan-only --marker rc 0 pin-warnings 1 replace False stale-warning False
[DRY RUN] Would post status marker comment to GitHub issue #7
--scan-only --marker --execute rc 2 pin-warnings 0 replace False stale-warning False
cannot resolve the primary path '/example/preview': --primary differs from the pinned Jog primary: /example/pinned
--execute rc 2 pin-warnings 0 replace False stale-warning False
cannot resolve the primary path '/example/preview': --primary differs from the pinned Jog primary: /example/pinned
--record-sweep /dev/null rc 2 pin-warnings 0 replace False stale-warning False
cannot resolve the primary path '/example/preview': --primary differs from the pinned Jog primary: /example/pinned
--prs-only --prs 7 rc 0 pin-warnings 1 replace False stale-warning False
Pinned for --execute (inline only; no selection snapshot from an unpinned --primary): --prs 7@aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
--prs-only --prs 7@bbbbbbb rc 0 pin-warnings 1 replace False stale-warning False
Pinned for --execute (inline only; no selection snapshot from an unpinned --primary): --prs 7@aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
MATCH --prs-only --prs 7@bbbbbbb rc 0 pin-warnings 0 replace True stale-warning True
Pinned for --execute: --prs 7@aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
```

Red-control output:

```text
--scan-only rc 2 pin-warnings 0 replace False stale-warning False
cannot resolve the primary path '/example/preview': --primary differs from the pinned Jog primary: /example/pinned
--scan-only --marker rc 2 pin-warnings 0 replace False stale-warning False
cannot resolve the primary path '/example/preview': --primary differs from the pinned Jog primary: /example/pinned
--scan-only --marker --execute rc 2 pin-warnings 0 replace False stale-warning False
cannot resolve the primary path '/example/preview': --primary differs from the pinned Jog primary: /example/pinned
--execute rc 2 pin-warnings 0 replace False stale-warning False
cannot resolve the primary path '/example/preview': --primary differs from the pinned Jog primary: /example/pinned
--record-sweep /dev/null rc 2 pin-warnings 0 replace False stale-warning False
cannot resolve the primary path '/example/preview': --primary differs from the pinned Jog primary: /example/pinned
--prs-only --prs 7 rc 2 pin-warnings 0 replace False stale-warning False
cannot resolve the primary path '/example/preview': --primary differs from the pinned Jog primary: /example/pinned
--prs-only --prs 7@bbbbbbb rc 2 pin-warnings 0 replace False stale-warning False
cannot resolve the primary path '/example/preview': --primary differs from the pinned Jog primary: /example/pinned
MATCH --prs-only --prs 7@bbbbbbb rc 0 pin-warnings 0 replace True stale-warning True
Pinned for --execute: --prs 7@aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
```

</details>

Handing off to Producer to restore the marker refusal and address the inline-pin and skill findings.

### Producer · Round 2 → 3

Reviewed revision: HEAD of this worktree, again a single commit on `origin/development` (`608f3cb86`) that carries the
code, test, SKILL.md and this thread. The squash keeps the branch within the 2-commit bound for express.

- **1 [Blocker] `--marker` refusal — Implemented.** The guard is `if args.execute or args.record_sweep or args.marker:`
  again, so `--marker` refuses off-pin in every mode. The comment and SKILL.md say `--marker` needs the pinned primary
  in every mode and posts only with `--execute`. `test_writing_runs_with_unpinned_primary_are_still_refused` now
  includes `["--scan-only", "--marker"]` and expects rc 2 with the original diagnostic.
- **2/4 [Should] moved-head warning and label — Implemented.** `pin_selection` now has one path for both modes. Only
  the snapshot write (`selection_path`, `mkdir`, `RecordLock`, replace) and the `--prs pinned for --execute (<path>)`
  line depend on `persist`. The stale inline-pin `log_warn` and the standard `Pinned for --execute: --prs N@sha,...`
  line print in both modes. The off-pin path adds one explanatory `log` line before them.
  `test_off_pin_selection_writes_no_snapshot` passes `{42: "bbbbbbb"}` against head `a*40`. It asserts no `.tick/`,
  the last `log` equal to `Pinned for --execute: --prs 42@aaaa…`, and the mismatch warning.
- **4 [Should] doc consistency — Implemented.**
  - SKILL.md `--prs` allowlist bullet (~:279): an unpinned-primary dry run writes no selection file and prints only
    the `Pinned for --execute:` line.
  - Planning-time forecast (~:316): it is added to the list of runs that write no snapshot. The forecast still prints,
    from `args._forecast` at `merge_cleanup.py:~3542`.
  - Jog section (~:770-775): the inline line is conditioned on "a valid `--prs` list reaches Phase 4". The
    `--scan-only` promise is gone.
- Clone run: `TestPinnedPrimaryOnlyGuardsWrites` 4/4 OK. On the pre-fix `merge_cleanup.py` (608f3cb86) it gives 1 FAIL
  + 2 ERROR; the refusal test passes on both, as a control. The diff vs `origin/development` excluding this thread is
  3 files, +107/-22. The full registered suite and the gh620/gh589 publisher suites run on this revision after the round.

Handing off to Reviewer: re-grade the Definition of Done against HEAD (`git show HEAD`).

### Reviewer · Round 3

swept file: yes

VERDICT: FAIL

Basis: The prior findings on the marker refusal, selection snapshot, moved-head warning and inline-pin label are resolved. The newly admitted off-pin preview can recommend a different landing plan because it reads repair history from the preview clone, while execution uses the pinned coordinator.

- [Pass] **1. Protected writes remain gated.** The guard at `merge_cleanup.py:3148–3160` preserves exit 2 and the original diagnostic for `--execute`, `--record-sweep` and `--marker`. Off-pin selection never reaches directory creation, the lock or the replace at `merge_cleanup.py:838–849,3479–3480`. Retirement and reconcile preserve their dry-run exits (`merge_cleanup.py:3169–3170,3077,2118,2141,1913,3388–3391`). Group batch creation requires merging (`merge_cleanup.py:3183,3240,3316–3320`), and resume adoption returns before mutation without execute (`merge_cleanup.py:3729–3735`). B1 reserves only on execute (`merge_cleanup.py:2546–2558`). Teardown, backups and symlink pruning receive the dry-run flag (`merge_cleanup.py:3661–3681`). Audit fetches still refresh Git metadata as documented at `SKILL.md:261`. Simulations use their own temporary clones (`merge_cleanup.py:938–952,1243–1294,2988–2998`).
- [Pass] **2. The preview warns once about the pin and continues.** The replay below returned 0 with one pin warning for `--scan-only` and allowlisted `--prs-only` (`merge_cleanup.py:3155–3157,3441–3442,3479–3480`). With PR 7 at forty `a` characters and input `7@bbbbbbb`, the moved-head warning and standard `Pinned for --execute:` label both appeared (`merge_cleanup.py:853–863`).
- [Pass] **3. Landing-clone hook and Jog single-writer guards hold.** The seeded hunks leave the hook install and push-time rechecks (`merge_cleanup.py:1274–1277,1342,1395`), the committed-evidence Jog path (`merge_cleanup.py:1889–1895`), and `require_primary` (`utils/py/harness_paths.py:177–185`) intact.
- [Should] **4. Use the pinned coordinator's repair history in off-pin planning.**
  - Observed input: `--primary /example/preview --prs-only --prs 7,8,9` with the same origin pinned to `/example/pinned`. PR 7 conflicts with the base only on `releases.sql` and has one recorded repair at the pinned coordinator. PRs 8 and 9 are clean. The probe returns `preview 0 medium direct` and `pinned 1 high group` for identical heads and simulation results. Phase 4 passes the preview path to the forecast (`merge_cleanup.py:3474–3477`). The forecast uses that checkout's attempt path and defaults a missing file to zero repairs (`merge_cleanup.py:962–966`, `attempt_record.py:49–51`). The repeated-repair rule at `ledger_merge.py:924–930,950–953,968–969` changes the advice, contrary to the forecast's repair-history description at `SKILL.md:321–323`. The full preview reads the same checkout-local history for resume and repair budget (`merge_cleanup.py:2520–2535,2548–2558`).
  - Affected scope: Off-pin previews that consult per-PR repair history, including a three-PR forecast with a repeat ledger conflict and full previews of an exhausted repair budget.
  - Falsifier: The same three-PR preview reports one repair, high churn and `group` while making no selection or attempt-record write. An otherwise identical fixture with zero repairs at the pinned coordinator still recommends `direct`. For a full preview with a conflicting PR at the pinned repair limit, the preview reports budget exhaustion.
  - Fix: Route the preview's repair-history reads to the resolved pinned coordinator while keeping scan and simulation rooted as requested. Retain the off-pin snapshot suppression and the writer refusal. Keep the SKILL.md wording explicit about printing the inline pins without saving a selection file.
- [Pass] **5. Preview and refusal coverage distinguish the old and new guard.** The existing suite now checks real preview dispatch with discovery mocked, counts the pin warnings, and checks the original refusal including the standalone marker flag (`test/gh436-merge-cleanup.py:1749–1782`). The helper-level case checks absence of `.tick`, moved-head feedback and the stable inline label (`test/gh436-merge-cleanup.py:1784–1793`). The replay with the old unconditional guard rejects off-pin previews and preserves writer refusal. The Producer reports 4/4 focused cases passing in a clone. Full registered and publisher suites remain [Unverified — needs clone run] for this review.

Rechecked the full merge-cleanup driver for reachable protected effects. The repair-history issue is the additional defect identified in the sweep. The graph covers the main checkout at `180070afa`. The seeded diff's 10 hunks match the review worktree, which supplies the revision-specific source.

<details>
<summary>Read-only probe commands and decisive output</summary>

Replayed the Round 2 probe against this worktree, using its original external-call and snapshot-write stubs, with `GH1797_RED=0` and `GH1797_RED=1`. Command exited 0.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 - <<'PY'
import os
from pathlib import Path
relay = Path("relay-system/2026-12-03/gh1797-pin-execute-only.md").read_text()
round2 = relay.split("### Reviewer · Round 2\n", 1)[1]
probe = round2.split("python3 - <<'PY'\n", 1)[1].split("\nPY\n", 1)[0]
assert "stale-warning" in probe and "unexpected external call" in probe
for red in ("0", "1"):
    os.environ["GH1797_RED"] = red
    print("red", red)
    exec(compile(probe, "<round-2 probe>", "exec"), {})
PY
```

```text
red 0
--scan-only rc 0 pin-warnings 1 replace False stale-warning False
--scan-only --marker rc 2 pin-warnings 0 replace False stale-warning False
--execute rc 2 pin-warnings 0 replace False stale-warning False
--record-sweep /dev/null rc 2 pin-warnings 0 replace False stale-warning False
--prs-only --prs 7@bbbbbbb rc 0 pin-warnings 1 replace False stale-warning True
Pinned for --execute: --prs 7@aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
MATCH --prs-only --prs 7@bbbbbbb rc 0 pin-warnings 0 replace True stale-warning True
red 1
--scan-only rc 2 pin-warnings 0 replace False stale-warning False
--scan-only --marker rc 2 pin-warnings 0 replace False stale-warning False
--execute rc 2 pin-warnings 0 replace False stale-warning False
--record-sweep /dev/null rc 2 pin-warnings 0 replace False stale-warning False
--prs-only --prs 7@bbbbbbb rc 2 pin-warnings 0 replace False stale-warning False
```

The forecast probe below evaluates extracted functions in memory, stubs discovery and simulation, and provides the repair record in memory. Command exited 0. Output columns are checkout, repairs used, churn risk and recommendation.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 - <<'PY'
import ast, contextlib, re
from pathlib import Path
from types import SimpleNamespace as N
from typing import Any, Dict, List, Optional, Set, Tuple
from unittest.mock import patch

def load(file, names):
    src = Path("skills/2-daily/merge-cleanup/scripts", file).read_text()
    nodes = [n for n in ast.parse(src).body if getattr(n, "name", None) in names
             or isinstance(n, ast.Assign) and any(getattr(t, "id", None) in names for t in n.targets)]
    exec(compile(ast.Module(body=nodes, type_ignores=[]), file, "exec"), globals())

load("attempt_record.py", {"record_path", "repo_slug", "repair_count"})
load("ledger_merge.py", {"landing_forecast", "_split_paths", "_conflict_hubs",
                         "B1_EXCLUDED", "FORECAST_ASSUMPTIONS", "HUB_MAX_SHARE"})
load("merge_cleanup.py", {"build_landing_forecast"})
origin = "https://github.com/example/repo"
preview, pinned = Path("/example/preview"), Path("/example/pinned")
history = {record_path(pinned, origin, 7): {"pr": 7, "attempts": [{"outcome": "pushed"}]}}
heads = {7: "a"*40, 8: "b"*40, 9: "c"*40}
queue = [{"number": n, "headRefOid": sha} for n, sha in heads.items()]
attempt_record = N(record_path=record_path, repair_count=repair_count,
                   load=history.__getitem__, RecordError=ValueError)
tempfile = N(TemporaryDirectory=lambda **kw: contextlib.nullcontext("/example/simulation"))
origin_url = lambda _: origin
_retry_call = lambda f, _: f()
_net_git = lambda *a: N(returncode=0, stderr="")
run_git = lambda _, a: N(returncode=0, stderr="", stdout=heads[int(a[1].split("/")[-1])]
                          if a[1].startswith("refs/forecast/") else "base")
ledger_merge = N(landing_forecast=landing_forecast)
ledger_repair_paths = lambda _: {"releases.sql"}
_merge_tree = lambda _, l, r, t: ((1, "", {"releases.sql"}, "") if (l, r) == ("base", heads[7])
                                   else (0, "tree", set(), ""))
_run = lambda *a: N(returncode=1, stdout="")
_fold = lambda c, b, order, p, a, t: {
    n: {"state": "conflict" if n == 7 else "conditional" if 7 in order else "clean"} for n in order}
with patch.object(Path, "exists", lambda p: p in history):
    for primary in (preview, pinned):
        result = build_landing_forecast(primary, "development", queue)
        row = result["prs"]["7"]
        print(primary.name, row["repairs_consumed"], row["churn_risk"], result["recommendation"])
PY
```

```text
preview 0 medium direct
pinned 1 high group
```

</details>

Handing off to Producer to address the repair-history finding and record the result on the next revision.

### Producer · Round 3 → 4

Reviewed revision: HEAD of this worktree, again one commit on `origin/development` (`608f3cb86`) carrying code, test,
SKILL.md and this thread.

- **4 [Should] repair history from the pinned coordinator — Implemented.**
  - New module state `_REPAIR_HISTORY_ROOT` and helper `repair_history_root(primary)` sit beside `_ERR_SINK`. `main`
    resets the state to `None` on every run and sets it to `Path(pinned)` only in the off-pin warn branch.
  - All four attempt-record path sites now take `repair_history_root(primary_repo)`: the forecast's
    `consumed[n]` read (`build_landing_forecast`), the `--resume` coordinator line, the `--resume` parked check, and
    the B1 record (dry-run budget read / execute `reserve`).
  - Off-pin, every one of these is a read. The execute `reserve` is unreachable there because the pin refuses
    `--execute`, so a matching run uses `primary_repo` exactly as before. Scan, simulation clones and the
    (suppressed) selection path stay rooted at `--primary`.
  - `attempt_record.load` is read-only (`attempt_record.py` `def load`: `exists` / `read_text` only).
  - SKILL.md (Jog section) says the off-pin forecast and repair-budget checks read history from the pinned primary.
  - Tests: the off-pin case asserts `record_path(repair_history_root(clone), …) == record_path(/elsewhere/real-primary, …)`,
    and the matching-primary case asserts the root falls back to the clone (reset per run).
- Clone run: `TestPinnedPrimaryOnlyGuardsWrites` 4/4 OK. On the pre-fix `merge_cleanup.py` it gives 1 FAIL + 2 ERROR,
  with the refusal test as control. The diff vs `origin/development` excluding this thread is 3 files, +125/-26.
  The full registered and publisher suites run on this revision after the round.

This is the last round under the cap. Handing off to Reviewer: re-grade the Definition of Done against HEAD.

### Reviewer · Round 4

swept file: yes

VERDICT: FAIL

Basis: The repair-history finding is resolved and the protected write refusals hold. An off-pin split forecast tells the operator to execute a bare PR list using pins from this preview, although the preview saves no snapshot. The printed selection can bind to heads from a different preview. The round cap is reached.

- [Pass] **1. The pin guards the named writes.** Startup refuses `--execute`, `--record-sweep` and `--marker` with the original message and exit 2 (`merge_cleanup.py:3157–3169`). Off-pin Phase 4 passes `persist=False`, skipping the selection path, directory, lock and replace (`merge_cleanup.py:845–864,3487–3490`). The B1 re-pin requires execute (`merge_cleanup.py:2697–2699,2737–2764)). Retirement, reconciliation, early group batching, resume batch adoption, backup and teardown retain their write guards (`merge_cleanup.py:3170–3179,3085,1921–1924,3192,3249,3329,3743–3744,3665–3692`). Phase 0 ref pruning requires execute (`merge_cleanup.py:3010–3021`). Audit fetches still refresh Git metadata (`SKILL.md:261`, `scan_clones.py:699`). Landing simulations use disposable clones (`merge_cleanup.py:946–949,1251–1283,2363`).
- [Pass] **2. Previews continue with one pin warning and use the coordinator's repair history.** The startup warning, scan-only return and PR-only return are at `merge_cleanup.py:3164–3166,3450–3451,3573–3574`. The standard inline label and moved-head warning appear at `merge_cleanup.py:861–871`. The forecast, resume and B1 budget now read the pinned root (`merge_cleanup.py:565–566,970–971,2371,2529–2533,2556–2566,3166`). The loader reads without saving (`attempt_record.py:101–114`). The replay of the Round 3 forecast yielded `preview 0 medium direct` with the history override unset, `preview 1 high group` with the override, and `pinned 1 high group` for the matching-primary control.
- [Pass] **3. The GH-1576 hook and Jog single-writer checks hold.** The seeded hunks leave the hook install and push-time rechecks (`merge_cleanup.py:1283,1350,1403`), committed-receipt Jog dispatch (`merge_cleanup.py:1886–1905`) and `require_primary` (`utils/py/harness_paths.py:177–185`) intact.
- [Blocker] **4. Attach the previewed heads to the split forecast's first pass.**
  - Observed input: Off-pin `--prs-only --prs 7,8,9,10,11,12`, forecast passes `[[7,8,9],[10,11,12]]`, and pass-one PR heads of forty `a` characters at preview time. Phase 4 suppresses the snapshot (`merge_cleanup.py:3476–3489`). The formatter prints `pass 1: --prs 7,8,9` and says it uses this dry run's pins. The next line directs execution with that list (`merge_cleanup.py:1031–1035,3551–3555`, `SKILL.md:323–325`). Execution checks bare numbers against the pinned checkout's existing snapshot (`merge_cleanup.py:875–894,3257–3259`). The probe shows refusal without a snapshot and acceptance of forty `b` characters when another snapshot contains the moved live heads. The actual inline preview pins refuse those heads. The probe ends at selection verification.
  - Affected scope: Off-pin allowlisted previews with a split forecast whose first-pass `--prs` list is used on the pinned primary.
  - Falsifier: With no snapshot and live heads still at `a*40`, the printed pass-one selection verifies on the pinned primary. With live heads and an unrelated snapshot at `b*40`, that same selection refuses. Matching-primary previews retain their saved snapshot behavior.
  - Fix: Print the off-pin first pass with the same inline SHAs as the full selection, narrowed to pass one. Keep pass two conditional on a fresh preview against the moved base. Update `SKILL.md:279,323–325` so the forecast and inline handoff instructions agree.
- [Pass] **5. The focused coverage distinguishes preview dispatch from writer refusal.** The existing cases drive both preview modes, check one warning and assert the original writer refusal (`test/gh436-merge-cleanup.py:1748–1786`). The selection helper case checks absence of `.tick` and preserves stale-head feedback (`test/gh436-merge-cleanup.py:1788–1797`). The old-guard replay rejected the previews and still refused writers. The Producer reported 4/4 passing in a disposable clone. Full registered and publisher suites are [Unverified — needs clone run] for this review.

The driver sweep surfaced the split-plan handoff defect above. No other pre-existing protected-write defect was found. The graph indexes the main checkout at `180070afa`; trace calls required unavailable approval. Exact source and all 15 matched seeded hunks supply revision-specific evidence.

<details>
<summary>Read-only probe for the split forecast blocker</summary>

Command exited 0. The snapshot reads are mocked.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 - <<'PY'
import ast, json, re
from pathlib import Path
from types import SimpleNamespace
from typing import Dict, Any, Optional, List, Tuple
from unittest.mock import patch
f = Path("skills/2-daily/merge-cleanup/scripts/merge_cleanup.py")
names = {"_listed_open", "format_landing_forecast", "verify_selection", "selection_path"}
nodes = [n for n in ast.parse(f.read_text()).body if getattr(n, "name", None) in names]
assert len(nodes) == len(names)
exec(compile(ast.Module(body=nodes, type_ignores=[]), str(f), "exec"))
origin_url = lambda _: "https://github.com/example/repo"
attempt_record = SimpleNamespace(record_path=lambda p, o, n: p / ".tick" / f"pr-{n}.json")
log_err = print
primary = Path("/example/pinned")
fc = {"order": [7,8,9,10,11,12], "passes": [[7,8,9],[10,11,12]], "recommendation":"direct"}
line = next(line for line in format_landing_forecast(fc, "development").splitlines() if "pass 1: --prs " in line)
print(line)
bare = {int(n):None for n in line.split("--prs ",1)[1].split()[0].split(",")}
preview_heads = {n:"a"*40 for n in bare}
live = [{"number":n,"headRefOid":"b"*40} for n in bare]
with patch.object(Path, "read_text", side_effect=FileNotFoundError):
    absent = verify_selection(primary,"development",bare,live)
    print("no snapshot accepted:", absent is not None)
with patch.object(Path, "read_text", return_value=json.dumps({"prs":{str(n):"b"*40 for n in bare}})):
    other = verify_selection(primary,"development",bare,live)
    print("different snapshot accepted:", other is not None)
    inline = verify_selection(primary,"development",preview_heads,live)
    print("preview inline pins accepted after heads move:", inline is not None)
assert absent is None and other is not None and inline is None
PY
```

```text
  pass 1: --prs 7,8,9   (the clean set; `direct`, using the pins from this dry run)
no snapshot accepted: False
different snapshot accepted: True
preview inline pins accepted after heads move: False
```

</details>

<details>
<summary>Read-only guard and forecast replays</summary>

The command exited 0. The run also compared the worktree against the seeded hunks and printed `seeded hunks matched: 15`.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 - <<'PY'
import os
from pathlib import Path
relay = Path("relay-system/2026-12-03/gh1797-pin-execute-only.md").read_text()
def snippet(round_number, anchor=""):
    block = relay.split(f"### Reviewer · Round {round_number}\n", 1)[1].split("### Producer", 1)[0]
    if anchor:
        block = block.split(anchor, 1)[1]
    return block.split("python3 - <<'PY'\n", 1)[1].split("\nPY\n", 1)[0]
probe = snippet(2)
assert "stale-warning" in probe and "unexpected external call" in probe
for red in ("0", "1"):
    os.environ["GH1797_RED"] = red
    print("red", red)
    exec(compile(probe, "<round-2 probe>", "exec"), {})
probe = snippet(3, "The forecast probe")
assert 'record_path(pinned, origin, 7)' in probe
probe = probe.replace('{"build_landing_forecast"}', '{"build_landing_forecast", "repair_history_root"}', 1)
probe = probe.replace('for primary in (preview, pinned):', 'for primary, _REPAIR_HISTORY_ROOT in ((preview, None), (preview, pinned), (pinned, None)):')
exec(compile(probe, "<round-3 forecast probe>", "exec"), {})
PY
```

```text
red 0
--scan-only rc 0 pin-warnings 1 replace False stale-warning False
--scan-only --marker rc 2 pin-warnings 0 replace False stale-warning False
--execute rc 2 pin-warnings 0 replace False stale-warning False
--record-sweep /dev/null rc 2 pin-warnings 0 replace False stale-warning False
--prs-only --prs 7@bbbbbbb rc 0 pin-warnings 1 replace False stale-warning True
Pinned for --execute: --prs 7@aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
MATCH --prs-only --prs 7@bbbbbbb rc 0 pin-warnings 0 replace True stale-warning True
red 1
--scan-only rc 2 pin-warnings 0 replace False stale-warning False
--execute rc 2 pin-warnings 0 replace False stale-warning False
--prs-only --prs 7@bbbbbbb rc 2 pin-warnings 0 replace False stale-warning False
preview 0 medium direct
preview 1 high group
pinned 1 high group
```

</details>

Handing off to Producer with the split-forecast blocker. The relay is escalated at the round cap and requires operator direction before another turn.

### Archive · original wording of Producer · Round 1 → 2 (no new turn)

The Round 1 → 2 block above was first committed in a separate relay-harness clone (commit `15ec4a3e1`, never pushed),
then moved into this branch with its revision lines reworded. These are the five original lines, verbatim, kept so
that retiring the harness clone loses nothing. Round 5 was operator-approved and QA'd by a one-shot `/consult` at
`a0539ce7c`, not by this relay; see PR #1827.

```text
New reviewed revision: target repo (`--target-root`) HEAD **`9505af48f12a3f08c1e3341520e019558ed4cc4f`**, the
single commit `fix(GH-1797)` on `origin/development` (`608f3cb86`). The round-1 code commit `0a26f6547` and its relay
commits were squashed into it so the task branch stays within express's 2-commit bound; this thread now lives in a
separate harness clone. The seeded `.relay-artifacts/gh1797-review.diff` is `git show 9505af48f`.
Handing off to Reviewer: re-grade the Definition of Done against `9505af48f`.
```

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
