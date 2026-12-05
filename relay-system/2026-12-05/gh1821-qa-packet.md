# GH-1821 QA packet (issue plan + the change under review)

Read-only packet. Base: origin/development ab2fc9bee. Frozen candidate for the final verification review: ef0e69e599952eb0296781502cdc83c46b1ea5e1 (source last changed in dacab6727; evidence and provenance under TESTS-RESULTS/2026-12-05+GH-1821/).

## Issue #1821 (title: Gate attempt cap: settle published-but-unfinished bookings so successes stop using up the budget)

## 1. Context and operator alignment

**In plain words.** Every task has an attempt counter (default cap 2, `LANE_MAX_ATTEMPTS`). The cap exists to stop an AI from looping on a task that keeps failing (AGENTS.md "Commit to the QUEUE", GH-45). On Dec 4 2026 it stopped PR #1792's fix (task `GH-1786-start-task`) with `gate-attempt: budget exhausted after 2 consumed rounds`, and the operator had to authorize an extra round by hand. Nothing had failed twice: both counted bookings were earlier episodes that **published successfully** and were never closed out.

**Measured, not guessed (primary `.tick/attempts`, Dec 4 2026).** 49 task files. Rows by state: 31 `active`, 30 legacy, **3 `failed`**. 13 tasks hold two or more unfinished rows, including `GH-1764-start-task`, `GH-1770-policy` and `gh1785-commit-message-closers`. The last one is PR #1809's task: both rows are `active`, and the second booked at `b61669247`, which is PR #1809's pinned head, so its "gate budget spent (2 of 2)" is two unclosed publications, not two failed rounds. Real failures are about 5% of what the cap counts.

**Why it matters.** A booking that publishes but is never finished (session ended, caller forgot `attempt-finish`) counts forever, so a human is interrupted for tasks that were succeeding and the cap stops measuring failure. Only a `completed` finish archives the whole record and resets the budget, so one missed closeout compounds.

**What the operator wants.** A durable fix so the counter reflects real failures, without removing the rail, raising the default, or hand-editing counters.

## 2. Recon and code seams (development@f7f1d7169)

- `utils/py/rtl.py:70` `lane_attempt_reserve`: count = lines in `.tick/attempts/<task>`; any live row counts; refuses at `count >= cap`. `rtl.py:150` `lane_attempt_finish` works only on the **last** row and, with `archive=True`, archives the whole file. A non-last `active` row cannot be finished (superseded); a booking is also refused while a `completed` row awaits archival (`rtl.py:95-98`). `rtl.py` is deliberately network-free.
- `utils/py/gate_receipt.py` `manual_attempt_start` (cap from `LANE_MAX_ATTEMPTS`) and the exhausted message (~363), which prints no per-row detail. `manual_attempt_finish` re-checks the live `target_root` HEAD, so it fails if the booking clone was retired.
- `utils/py/jog_run.py` `jog_settle_publication_attempt` / `_jog_publish_under_attempt`: Jog already books, pushes, and finishes only on push success, with exact-ref proof. This is the proven pattern.
- Driven lanes reset via their own success paths (`relay_drive.py:449`, `marathon_drive.py:1324`).
- Manual callers (workhorse Rung 6, start-task) are told in prose to run `attempt-finish` after the final publication; nothing enforces or recovers it. start-task keeps one reservation across several checkpoint pushes (`start-task/SKILL.md:~298`).
- Prior art: #1734 (closed: the cap leaked into the gate env, so it is set on the booking command only), GH-136, GH-1653. No open issue tracks this.

## 3. Final plan (consult-reconciled, least mechanism first)

The first draft proposed settling "each `active` row when the branch has advanced" at booking time. Both advisors rejected it (see the consult comment): branch movement does not prove the booked episode published, the writer cannot finish a non-last row, and a live second session could be archived out from under. The reconciled plan closes at the success boundary and keeps ambiguous rows consumed.

1. **Diagnostics first (read-only, no counting change).** On exhaustion print one line per row: state, short `start_sha`, age, branch, and an informational "branch tip vs start" note labelled *unproven*. Add `gate_receipt.py attempt-status --task T` (read-only listing). A human can then tell "2 unclosed publications" from "2 failures" in seconds. Handle legacy timestamp rows.
2. **Close at the publisher's success boundary (text, then measure).** Make `attempt-finish --outcome completed` an explicit last step, immediately after the final intended push succeeds, in start-task and workhorse (a sentence or two each, no new authority). A rejected push leaves the row consumed. Document in anti-stall row d that an approved extra round that finishes `completed` archives the whole record, which clears older stuck rows.
3. **Re-measure after two weeks of normal use.** Re-run the row-state count. Only if unclosed publications persist, add the small wrapper: generalize Jog's book, push, finish-on-success pattern into one `gate_receipt.py` command (with a checkpoint mode that leaves the row open for multi-push tasks). No wrapper before the data says it is needed.
4. **Verify under GH-831 (no new suites).** A recorded manual check under `TESTS-RESULTS/<date>+GH-1821/` with provenance and **pre-fix red controls**, plus the existing `test/lane-attempt-cap.sh` (Bash twins only) and `test/gh280-jog-marathon-adapter.sh` as regression checks, not as proof of the new Python path.

## 4. Acceptance and non-goals

- [ ] Two `active` rows: booking is still refused with exit 3, and stderr lists both rows (state, short SHA, age, branch, unproven note); legacy rows do not crash it.
- [ ] `[active (pushed), failed]`: still refused, nothing reset.
- [ ] After a successful final push and the documented `attempt-finish`, the next booking is round 1 of a fresh budget.
- [ ] A push the remote rejects leaves the row consumed.
- [ ] `attempt-status` is read-only (file bytes unchanged, falsifier: hash before and after).
- [ ] Skill text changes narrow nothing and widen no authority; each SKILL.md edit gets the usual independent review.

**What it is not.** Not auto-settling at booking time from branch ancestry (rejected: a failed episode could reset the cap, and a live session could be archived mid-episode). Not network calls inside `rtl.py`. Not any change to Jog's `GH-<n>-jog-publish` key. Not approval rows inside the attempt file (breaks the one-line-per-fire count; `LANE_MAX_ATTEMPTS` on the booking command stays the approved override). Not changing the default of 2, removing the cap, or "same failure twice" counting (deferred idea). Not editing or deleting existing rows.

Recon: f7f1d7169 · base: development@f7f1d7169 · review: consult done (Codex + agy, dispositions in the first comment)

Refs #1734, #1792, #1809

## Issue comment (consult dispositions)

**Consult dispositions (Codex gpt-6.2-sol and agy, one round, EGM comprehension lens first; both understood the proposal and its non-goals correctly from the draft alone).**

Deciding criterion for the one real disagreement: claims checked against the source. Where to fix: booking-time settle with a tightened proof (agy) vs closing at the publisher success boundary and leaving ambiguous rows consumed (Codex). Adopted Codex's seam. The runner-up's defect: even with `remote_start_sha`, a booking-time settle resets the budget in the unsafe direction after another clone's push, a `--no-verify` push, or a GitHub "Update branch" merge, and it can archive a live session's reservation. Adopted from agy: touch only the last row, keep `rtl.py` network-free, leave Jog alone, and verify with a recorded manual check with red controls.

Agreed by both: diagnosis is right (an unfinished `active` row counts forever; only a `completed` finish archives); skip optional step 3; `test/lane-attempt-cap.sh` tests only the Bash twins.

| Finding | Severity | Disposition |
|---|---|---|
| "Finish each active row" is impossible: the writer finishes only the last row and archives the whole file; `manual_attempt_finish` fails if the booking clone is retired | Blocker | Accepted. Plan no longer settles rows; it closes at the publisher |
| Branch-advance proof has false positives (behind-origin booking, other clone, `--no-verify`) and false negatives (rebase, same-SHA publication) | Blocker | Accepted. Dropped as proof |
| Booking-time settle leaks the weaker rule into Jog's key and puts network I/O in `rtl.py` | Blocker | Accepted. Non-goals |
| Live-session race: another session's booking archives a session holding a checkpoint reservation | Should (agy) / Blocker (Codex) | Accepted as a reason to not settle at booking |
| Step 3 (record extra-round approval in the attempt file) | Should | Dropped: wrong approval type (`relay-drive/attest@1`), breaks one-line-per-fire |
| Acceptance relied on `test/lane-attempt-cap.sh` and lacked falsifiers | Should | Accepted: GH-831 manual check with red controls; existing suites as regression only |
| Line-number nits (`jog_run.py:1330` vs ~1470) | Nit | Fixed in the body |

Not adjudicated by the advisors: neither ran the suites; both read the source only. The measurement in section 1 was taken by the author from the live `.tick/attempts` files.

## Change under review: git diff ab2fc9bee..ef0e69e59 -- utils skills PROJECT/2-WORKING

~~~~diff
diff --git a/PROJECT/2-WORKING/GH-1821-ATTEMPT-VISIBILITY.md b/PROJECT/2-WORKING/GH-1821-ATTEMPT-VISIBILITY.md
new file mode 100644
index 000000000..97b1b8afe
--- /dev/null
+++ b/PROJECT/2-WORKING/GH-1821-ATTEMPT-VISIBILITY.md
@@ -0,0 +1,45 @@
+---
+gh_issue: 1821
+source: https://github.com/HiQS-Labs/XYZ-forge/issues/1821
+title: "Gate attempt cap: settle published-but-unfinished bookings so successes stop using up the budget"
+status: "Active (2-WORKING)"
+created: 2026-12-05
+updated: 2026-12-05
+owner: start-task
+doc_type: bugfix
+effort: 1
+complexity: 1
+risk: 1
+phases: 1
+goal: "A human can tell unclosed publications from failures when the attempt cap refuses, and the publisher skills close the booking right after the final push."
+---
+
+# GH-1821 · Attempt-cap visibility and close-at-publish
+
+## Status
+
+| What was just completed | What's next |
+|---|---|
+| `gate_receipt.py attempt-status` lists a task's attempt rows read-only; `attempt-start` prints the same rows when the budget is exhausted; start-task, workhorse and anti-stall row d say to finish `completed` right after the final push. | Independent Codex plan and final QA, then a ready PR. Re-measure unclosed rows after two weeks of normal use before considering the issue's step 3 wrapper. |
+
+## Rating (2026-12-05, existing `rated` vocabulary)
+
+`pri 60 / sev 55 / appeal 55 / effort 80`. Consequence: a task that published successfully is refused its next booking and a human is interrupted for it; the 49 live attempt files hold about 31 `active` rows against 3 `failed` (measured in the issue). Recoverable by an approved extra round, so severity stays middling. The change is small and reversible.
+
+## Plan
+
+The plan is the "Final plan (consult-reconciled)" section of issue #1821; this doc does not copy it. Scope delivered here is steps 1, 2 and 4 of that plan:
+
+- `utils/py/rtl.py`: `lane_attempt_path` is the one place that turns a task name into its `.tick/attempts/<task>` path (extracted from `lane_attempt_reserve`, same behaviour). Counting, reserve and finish are unchanged; no network I/O.
+- `utils/py/gate_receipt.py`: new read-only `attempt-status --task T [--accounting-root R]`; on exhaustion `attempt-start` prints the same per-row lines to stderr after its existing line. Each structured row carries a local-only `tip=` reading (the row's branch tip in its recorded checkout compared with `start_sha`: at start, N commits past, or unavailable) labelled UNPROVEN, plus a closing note that a branch tip past `start_sha` is informational. The rows are printed only if the attempt file is byte-identical to what it was just before the refusal; if another process archived or rebooked it in between, the output says the record changed instead. Exit codes unchanged (3 for exhausted).
+- Skill text (no new authority): start-task and workhorse make `attempt-finish --outcome completed` the explicit last step right after the final intended push succeeds; anti-stall row d says an approved extra round that finishes `completed` archives the whole record.
+
+Non-goals (from the issue): no auto-settle at booking, no change to the default cap of 2 or to counting, no approval rows in the attempt file, no edit of existing rows, no change to Jog's `GH-<n>-jog-publish` key, no wrapper yet (step 3 waits for data).
+
+## Verification
+
+- Existing suites as regression checks only: `test/lane-attempt-cap.sh` (Bash twins) and `test/gh280-jog-marathon-adapter.sh` (Jog).
+- `TESTS-RESULTS/2026-12-05+GH-1821/`: one recorded manual check on copies of attempt files in a throwaway accounting root, with pre-fix red controls (the same commands against `origin/development`): two active rows refused with exit 3 and the rows listed; `[active, failed]` still refused; after `attempt-finish completed` the next booking is round 1; unfinished bookings stay consumed; `attempt-status` leaves the file hash unchanged; legacy timestamp rows do not crash; tip comparison distinguishes at-start from past-start and reports unavailable for a retired checkout; the publish boundary against a local bare origin (accepted push then finish gives round 1, rejected push then no finish stays consumed, with a control showing the assertion trips if a rejected push is finished); and clone probes for the archive, archive-and-rebook and archive-and-rebook-twice races.
+- Skill edits get independent Codex plan QA and final QA; the published skill folders also run the gh620 and gh589 publisher suites.
+
+Reversibility: Easy (revert the commit). Refs #1734.
diff --git a/skills/1-hourly/anti-stall/SKILL.md b/skills/1-hourly/anti-stall/SKILL.md
index 1a74bd6d0..b86e64090 100644
--- a/skills/1-hourly/anti-stall/SKILL.md
+++ b/skills/1-hourly/anti-stall/SKILL.md
@@ -99,7 +99,9 @@ only at the owner's booking step. For the publish cap that is the `attempt-start
 which reads `LANE_MAX_ATTEMPTS` when it books. The workflow owner sets the approved value on that
 command alone, never in the environment of the gate, test or push commands: a cap that leaks into
 the gate breaks the gate (#1734). The operator or the owning orchestrator records the approval and
-its bound in the run record or the issue; this router books nothing. Re-firing a parked lane is an
+its bound in the run record or the issue; this router books nothing. An approved extra round
+that finishes `completed` archives the whole record, which clears older stuck rows
+(`gate_receipt.py attempt-status --task T --accounting-root PRIMARY` lists them). Re-firing a parked lane is an
 explicit operator override under the "Commit to the QUEUE" rail in
 [AGENTS.md](https://github.com/HiQS-Labs/XYZ-forge/blob/development/AGENTS.md).
 
diff --git a/skills/1-hourly/start-task/SKILL.md b/skills/1-hourly/start-task/SKILL.md
index 37d837cca..b5957e489 100644
--- a/skills/1-hourly/start-task/SKILL.md
+++ b/skills/1-hourly/start-task/SKILL.md
@@ -295,9 +295,13 @@ in Step 1. Apply it during clone provisioning, final verification and every push
    to disposable full qualification clones. If a parent already supplied a valid lane or
    merge-repair context, reuse/admit it instead of booking a second budget. Missing or
    exhausted accounting is a refusal, never permission to rename the task or reset history.
-   After all intended publication checkpoints, finish a standalone manual reservation with
+   Make the finish the explicit last step, run immediately after the final intended push
+   succeeds (checkpoint pushes keep the reservation open; a rejected or failed push stays
+   consumed): finish a standalone manual reservation with
    `gate_receipt.py attempt-finish --repo TASK --outcome completed`; a stopped failed episode
-   uses `--outcome failed` and retains its consumed count. Clear only the completed owned
+   uses `--outcome failed` and retains its consumed count. A published but unfinished row
+   keeps counting against the budget (list rows: `gate_receipt.py attempt-status --task T
+   --accounting-root PRIMARY`). Clear only the completed owned
    `XYZ_ATTEMPT_CONTEXT` from the caller environment before unrelated administrative work.
    Standard harnesses own their own
    reservation/completion lifecycle; do not manually finish a parent's record. Read-only
diff --git a/skills/2-daily/workhorse/SKILL.md b/skills/2-daily/workhorse/SKILL.md
index 3e743c517..a4ef4886e 100644
--- a/skills/2-daily/workhorse/SKILL.md
+++ b/skills/2-daily/workhorse/SKILL.md
@@ -338,7 +338,8 @@ PRIMARY --task GH-N-workhorse --env` command and retain the returned context. Re
 from the run's maintained checkout, not the disposable gate clone. Pass the same reference to
 full verification clones; do not copy/reset counters. A parent-supplied lane or
 `MERGE_CLEANUP_RECORD` reservation is reused and validated, never double-booked. Finish only
-an owned manual reservation after intended publication (`attempt-finish --outcome completed`),
+an owned manual reservation as the explicit last step right after the final intended push
+succeeds (`attempt-finish --outcome completed`; a rejected or failed push stays consumed),
 or mark a stopped failed episode failed without clearing its budget. Diagnosis/review alone
 is not a build fire. Missing/exhausted context stops qualification and points to the existing
 booking command; it does not authorize a new identity, silent reset or bypass.
diff --git a/utils/py/gate_receipt.py b/utils/py/gate_receipt.py
index dc08dfea9..c8de44d58 100755
--- a/utils/py/gate_receipt.py
+++ b/utils/py/gate_receipt.py
@@ -21,7 +21,8 @@ import subprocess
 from pathlib import Path
 
 from rtl import (ATTEMPT_CONTEXT_ENV, attempt_git, attempt_origin, attempt_origin_url, archive_lane_attempts,
-                 lane_attempt_archives, lane_attempt_row, lane_attempt_reserve, lane_attempt_finish)
+                 lane_attempt_archives, lane_attempt_path, lane_attempt_row, lane_attempt_reserve,
+                 lane_attempt_finish)
 
 
 ADMIN_BRANCHES = {"main", "development", "master"}
@@ -206,6 +207,61 @@ def manual_attempt_finish(repo_root, context, outcome):
     return {"id": row["id"], "state": row["state"], "context": json.loads(os.environ[ATTEMPT_CONTEXT_ENV])}
 
 
+def attempt_tip_note(row):
+    """Informational, local-only 'branch tip vs start_sha' reading for one row; proves nothing."""
+    try:
+        root, start = row["target_root"], row["start_sha"]
+        tip = attempt_git(root, "rev-parse", "--verify", "-q", "refs/heads/" + row["branch"])
+        if tip == start:
+            return f"tip={tip[:9]} at start (UNPROVEN)"
+        try:
+            attempt_git(root, "merge-base", "--is-ancestor", start, tip)
+        except subprocess.CalledProcessError as exc:
+            if exc.returncode != 1:
+                raise
+            return f"tip={tip[:9]} is not a descendant of start (rewound or rewritten) (UNPROVEN)"
+        past = int(attempt_git(root, "rev-list", "--count", f"{start}..{tip}"))
+    except (KeyError, TypeError, ValueError, OSError, subprocess.CalledProcessError):
+        return "tip=unavailable (local ref or checkout not resolvable)"
+    return f"tip={tip[:9]} {past} commit(s) past start (UNPROVEN)"
+
+
+def attempt_record_bytes(accounting_root, task):
+    """The attempt file's bytes, or None; read-only. Used to tell a refusal's rows from a moved-on record."""
+    try:
+        with open(lane_attempt_path(accounting_root, task), "rb") as f:
+            return f.read()
+    except (OSError, ValueError):
+        return None
+
+
+def attempt_status_lines(accounting_root, task, now=None):
+    """Read-only one-line-per-row listing of .tick/attempts/<task> (GH-1821); never writes."""
+    path = lane_attempt_path(accounting_root, task)
+    now = now or datetime.datetime.now(datetime.timezone.utc)
+    try:
+        with open(path) as f:
+            rows = [line.rstrip("\n") for line in f.readlines()]  # same line unit the reserve counts
+    except FileNotFoundError:
+        return []
+    lines = []
+    for n, text in enumerate(rows, 1):
+        try:
+            row = json.loads(text)
+        except ValueError:
+            row = None
+        if not isinstance(row, dict):
+            lines.append(f"  row {n}: legacy (timestamp row, no state)  {text.strip()[:40]}")
+            continue
+        try:
+            age = f"{(now - datetime.datetime.fromisoformat(row['started'])).total_seconds() / 3600:.1f}h"
+        except (KeyError, TypeError, ValueError):
+            age = "?"
+        lines.append(f"  row {n}: state={row.get('state', '?')} start_sha={str(row.get('start_sha', '?'))[:9]}"
+                     f" age={age} branch={row.get('branch') or '?'} kind={row.get('kind', '?')} {attempt_tip_note(row)}")
+    return lines
+
+
 def get_receipt_dir(repo_root):
     return os.path.join(repo_root, ".xyz", "receipts")
 
@@ -344,12 +400,15 @@ def main():
     start_p.add_argument("--task", required=True)
     start_p.add_argument("--accounting-root", help="maintained coordinator root; survives task checkout retirement")
     start_p.add_argument("--env", action="store_true")
+    status_p = subparsers.add_parser("attempt-status", help="list a task's attempt rows (read-only)")
+    status_p.add_argument("--task", required=True)
+    status_p.add_argument("--accounting-root", default=".")
     finish_p = subparsers.add_parser("attempt-finish", help="finish the current manual reservation")
     finish_p.add_argument("--repo", default=".")
     finish_p.add_argument("--outcome", choices=("completed", "failed"), required=True)
 
     args = parser.parse_args()
-    repo_root = os.path.abspath(args.repo)
+    repo_root = os.path.abspath(getattr(args, "repo", "."))  # attempt-status takes no --repo
 
     try:
         if args.action == "write" and args.exit_code == 0:
@@ -358,15 +417,32 @@ def main():
             print(json.dumps(attempt_admission(repo_root, args.sha, args.ref, destination_ref=args.destination_ref)))
             return
         if args.action == "attempt-start":
+            before = attempt_record_bytes(args.accounting_root or repo_root, args.task)
             count, context = manual_attempt_start(repo_root, args.task, args.accounting_root)
             if context is None:
                 print(f"gate-attempt: budget exhausted after {count} consumed rounds", file=sys.stderr)
+                try:
+                    rows = attempt_status_lines(args.accounting_root or repo_root, args.task)
+                except Exception:  # Diagnostics only: never change the exit code.
+                    rows = []
+                # Rows are shown only if the record is byte-identical to what it was before the refusal.
+                if rows and before is not None and before == attempt_record_bytes(args.accounting_root or repo_root, args.task):
+                    print("\n".join(rows), file=sys.stderr)
+                    print("gate-attempt: a branch tip past start_sha is informational and UNPROVEN; "
+                          "rows stay consumed until a completed finish archives the record", file=sys.stderr)
+                else:
+                    print("gate-attempt: the attempt record changed after the refusal; "
+                          "re-run attempt-status to see current rows", file=sys.stderr)
                 sys.exit(3)
             if args.env:
                 print("export " + ATTEMPT_CONTEXT_ENV + "=" + shlex.quote(json.dumps(context)))
             else:
                 print(json.dumps(context))
             return
+        if args.action == "attempt-status":
+            rows = attempt_status_lines(args.accounting_root, args.task)
+            print("\n".join(rows) if rows else f"gate-attempt: no attempt rows for {args.task}")
+            return
         if args.action == "attempt-finish":
             context = json.loads(os.environ.get(ATTEMPT_CONTEXT_ENV, ""))
             print(json.dumps(manual_attempt_finish(repo_root, context, args.outcome)))
diff --git a/utils/py/rtl.py b/utils/py/rtl.py
index e394ab926..cfb7ae441 100644
--- a/utils/py/rtl.py
+++ b/utils/py/rtl.py
@@ -67,13 +67,17 @@ def lane_attempt_lock(record):
         yield
 
 
-def lane_attempt_reserve(root, raw, target_root, cap=2, force=False, check_only=False,
-                         kind="lane"):
+def lane_attempt_path(root, raw):
     key = re.sub(r"[^A-Za-z0-9._-]", "_", raw)
     if not key or key in (".", ".."):
         raise ValueError("attempt task identity is empty or invalid")
-    root, target_root = os.path.realpath(root), os.path.realpath(target_root)
-    path = os.path.join(root, ".tick", "attempts", key)
+    return os.path.join(os.path.realpath(root), ".tick", "attempts", key)
+
+
+def lane_attempt_reserve(root, raw, target_root, cap=2, force=False, check_only=False,
+                         kind="lane"):
+    path = lane_attempt_path(root, raw)
+    target_root = os.path.realpath(target_root)
     if check_only:
         try:
             with open(path) as f:

~~~~
