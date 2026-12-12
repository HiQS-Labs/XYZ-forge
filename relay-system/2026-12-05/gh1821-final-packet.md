# GH-1821 final QA packet

Read-only. PR candidate: 17719dc72fa8edb631c7abc3f84251a6d6311012 on branch feat/XYZ-forge-gh1821-attempt-visibility-2026-12-05, base origin/development ab2fc9bee. Plan QA (Codex, 4 rounds incl. the final verification allowance) closed Approved and attested; thread: relay-system/2026-12-05/gh1821-plan-qa.md. Final QA round 1 findings and this round's dispositions are in relay-system/2026-12-05/gh1821-final-qa.md.

## Issue #1821 acceptance and non-goals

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

## Operator constraints (task brief)

Scope exactly: (1) read-only `attempt-status`, per-row lines on exhaustion with an UNPROVEN note, exit codes and counting unchanged; (2) one or two sentences each in start-task, workhorse (explicit last step after the final push; rejected or failed push stays consumed; checkpoint pushes keep the row open) and anti-stall row d (approved extra round finishing completed archives the whole record). Do not: change the default cap of 2 or counting/reserve/finish semantics; auto-settle at booking; add network I/O to rtl.py; touch Jog's GH-<n>-jog-publish key; add approval rows to the attempt file; edit or delete existing rows. No new test suites (GH-831): one recorded manual check under TESTS-RESULTS/<date>+GH-1821/ with provenance and pre-fix red controls; existing suites as regression only. Refs only, no closing keywords.

## Files changed (git diff --stat, excluding relay-system)

~~~
 PROJECT/2-WORKING/GH-1821-ATTEMPT-VISIBILITY.md    |  45 ++++++
 TESTS-RESULTS/2026-12-05+GH-1821/SUMMARY.md        |  19 +++
 .../concurrent-archive-probes.log                  | 169 +++++++++++++++++++++
 .../2026-12-05+GH-1821/manual-check-post-fix.log   | 137 +++++++++++++++++
 .../2026-12-05+GH-1821/manual-check-pre-fix.log    | 115 ++++++++++++++
 .../2026-12-05+GH-1821/probe-archive-only.py.txt   |  49 ++++++
 .../probe-concurrent-booking.py.txt                |  25 +++
 .../2026-12-05+GH-1821/probe-empty-start.py.txt    |  71 +++++++++
 .../2026-12-05+GH-1821/probe-promisor.sh.txt       |  36 +++++
 .../2026-12-05+GH-1821/probe-rebook-twice.py.txt   |  57 +++++++
 .../2026-12-05+GH-1821/probe-rebook.py.txt         |  54 +++++++
 TESTS-RESULTS/2026-12-05+GH-1821/provenance.jsonl  |   5 +
 .../2026-12-05+GH-1821/regression-suites.log       |   6 +
 releases.db                                        | Bin 2236416 -> 2240512 bytes
 releases.sql                                       |  11 +-
 skills/1-hourly/anti-stall/SKILL.md                |   4 +-
 skills/1-hourly/start-task/SKILL.md                |   8 +-
 skills/2-daily/workhorse/SKILL.md                  |   3 +-
 utils/py/gate_receipt.py                           |  90 ++++++++++-
 utils/py/rtl.py                                    |  12 +-
 20 files changed, 904 insertions(+), 12 deletions(-)
~~~

## Diff: code, skills, plan doc (git diff ab2fc9bee..17719dc72 -- utils skills PROJECT)

~~~~diff
diff --git a/PROJECT/2-WORKING/GH-1821-ATTEMPT-VISIBILITY.md b/PROJECT/2-WORKING/GH-1821-ATTEMPT-VISIBILITY.md
new file mode 100644
index 000000000..04195ff27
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
+`pri 60 / sev 55 / appeal 50 / effort 80`. Appeal is the neutral 50 (PROJECT/PDDA.md: neutral unless the operator supplies a value); an earlier draft of this row said 55 without an operator source and was corrected with `roadmap rate --force`. Consequence: a task that published successfully is refused its next booking and a human is interrupted for it; the 49 live attempt files hold about 31 `active` rows against 3 `failed` (measured in the issue). Recoverable by an approved extra round, so severity stays middling. The change is small and reversible.
+
+## Plan
+
+The plan is the "Final plan (consult-reconciled)" section of issue #1821; this doc does not copy it. Scope delivered here is steps 1, 2 and 4 of that plan:
+
+- `utils/py/rtl.py`: `lane_attempt_path` is the one place that turns a task name into its `.tick/attempts/<task>` path (extracted from `lane_attempt_reserve`, same behaviour). Counting, reserve and finish are unchanged; no network I/O.
+- `utils/py/gate_receipt.py`: new read-only `attempt-status --task T [--accounting-root R]`; on exhaustion `attempt-start` prints the same per-row lines to stderr after its existing line. Each structured row carries a local-only `tip=` reading (the row's branch tip in its recorded checkout compared with `start_sha`: at start, N commits past, or unavailable) labelled UNPROVEN, plus a closing note that a branch tip past `start_sha` is informational. The rows are printed only if they are the ones the refusal counted (a record that existed before the call is a byte prefix of the listing and the row count equals the refusal's count; with no record to anchor on, nothing is listed); if another process archived or replaced the record in between, the output says the record changed instead. Diagnostics read local Git only (`GIT_NO_LAZY_FETCH=1`), so a partial clone is never fetched into. Exit codes unchanged (3 for exhausted).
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
index dc08dfea9..fbef51773 100755
--- a/utils/py/gate_receipt.py
+++ b/utils/py/gate_receipt.py
@@ -21,7 +21,8 @@ import subprocess
 from pathlib import Path
 
 from rtl import (ATTEMPT_CONTEXT_ENV, attempt_git, attempt_origin, attempt_origin_url, archive_lane_attempts,
-                 lane_attempt_archives, lane_attempt_row, lane_attempt_reserve, lane_attempt_finish)
+                 lane_attempt_archives, lane_attempt_path, lane_attempt_row, lane_attempt_reserve,
+                 lane_attempt_finish)
 
 
 ADMIN_BRANCHES = {"main", "development", "master"}
@@ -206,6 +207,67 @@ def manual_attempt_finish(repo_root, context, outcome):
     return {"id": row["id"], "state": row["state"], "context": json.loads(os.environ[ATTEMPT_CONTEXT_ENV])}
 
 
+def _tip_git(root, *args):
+    """Local-only git for diagnostics: never lazily fetch missing objects from a promisor remote."""
+    return subprocess.check_output(["git", "-C", os.fspath(root), *args], text=True, stderr=subprocess.PIPE,
+                                   env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")).strip()
+
+
+def attempt_tip_note(row):
+    """Informational, local-only 'branch tip vs start_sha' reading for one row; proves nothing."""
+    try:
+        root, start = row["target_root"], row["start_sha"]
+        tip = _tip_git(root, "rev-parse", "--verify", "-q", "refs/heads/" + row["branch"])
+        if tip == start:
+            return f"tip={tip[:9]} at start (UNPROVEN)"
+        try:
+            _tip_git(root, "merge-base", "--is-ancestor", start, tip)
+        except subprocess.CalledProcessError as exc:
+            if exc.returncode != 1:
+                raise
+            return f"tip={tip[:9]} is not a descendant of start (rewound or rewritten) (UNPROVEN)"
+        past = int(_tip_git(root, "rev-list", "--count", f"{start}..{tip}"))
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
 
@@ -344,12 +406,15 @@ def main():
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
@@ -358,15 +423,36 @@ def main():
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
+                # Rows are shown only if they are the ones the refusal counted: a record that existed before the
+                # call is a byte prefix of what is listed now (a booking that landed first is fine) and the row
+                # count is the refusal's count. An archived or replaced record fails the prefix test; with no
+                # record to anchor on (absent or empty before the call) identity cannot be shown, so omit.
+                after = attempt_record_bytes(args.accounting_root or repo_root, args.task)
+                if rows and before and after is not None and after.startswith(before) and len(rows) == count:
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

## releases.sql diff (the roadmap row created and started through `releases_app.py roadmap pickup`, `roadmap rate --force` (appeal back to neutral 50) and `roadmap update --accepted-start`; releases.db is the binary twin)

~~~~diff
diff --git a/releases.sql b/releases.sql
index 74619e79d..5dfa397a5 100644
--- a/releases.sql
+++ b/releases.sql
@@ -1,6 +1,6 @@
 -- releases-app canonical dump (GH-32 grammar: GID-keyed rows, natural keys elsewhere,
 -- no integer PKs/FKs as values; rebuild renumbers deterministically)
--- generation: 3312
+-- generation: 3315
 -- table: schema_migrations
 INSERT INTO schema_migrations(version, applied_at) VALUES('1', '2026-08-19T01:32:22Z');
 INSERT INTO schema_migrations(version, applied_at) VALUES('2', '2026-08-19T18:55:40Z');
@@ -13,7 +13,7 @@ INSERT INTO schema_migrations(version, applied_at) VALUES('8', '2026-09-12T16:07
 INSERT INTO schema_migrations(version, applied_at) VALUES('9', '2026-09-23T01:01:18Z');
 -- table: settings
 INSERT INTO settings(key, value, updated_at) VALUES('enforcement', 'lenient', '2026-09-08T05:45:05Z');
-INSERT INTO settings(key, value, updated_at) VALUES('generation', '3312', '2026-12-05T02:49:12Z');
+INSERT INTO settings(key, value, updated_at) VALUES('generation', '3315', '2026-12-05T04:23:34Z');
 INSERT INTO settings(key, value, updated_at) VALUES('repo_slug', 'XYZ-forge', '2026-09-08T05:45:05Z');
 -- table: repos
 INSERT INTO repos(global_id, slug, updated_at) VALUES('repo-01M0BTBRJ0PZF51EK6PCRJ20FS', 'XYZ-forge', '2026-09-08T05:45:05Z');
@@ -1119,6 +1119,7 @@ INSERT INTO roadmap_items(global_id, repo_gid, gh_number, title, section, positi
 INSERT INTO roadmap_items(global_id, repo_gid, gh_number, title, section, position, status_marker, complexity, risk, effort, doc_path, issue_url, raw_text, first_seen, updated_at, rating_pri, rating_sev, rating_appeal, rating_effort, rating_ovr, status_label) VALUES('rmi-01M8ZCCK54SPQ2RYHA9MH2MYE4', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '1803', 'Flywheel work directory placement', 'In progress', '159', '🚧', NULL, NULL, NULL, 'PROJECT/2-WORKING/GH-1803-FLYWHEEL-DIR-PLACEMENT.md', 'https://github.com/HiQS-Labs/XYZ-forge/issues/1803', '- **GH-1803 · Flywheel work directory placement** 🆕 — [GH-1803-FLYWHEEL-DIR-PLACEMENT.md](PROJECT/2-WORKING/GH-1803-FLYWHEEL-DIR-PLACEMENT.md) · [#1803](https://github.com/HiQS-Labs/XYZ-forge/issues/1803) (rated 60/40/50/85)', '2026-12-04T01:58:32Z', '2026-12-04T01:58:34Z', '60', '40', '50', '85', NULL, 'in-progress');
 INSERT INTO roadmap_items(global_id, repo_gid, gh_number, title, section, position, status_marker, complexity, risk, effort, doc_path, issue_url, raw_text, first_seen, updated_at, rating_pri, rating_sev, rating_appeal, rating_effort, rating_ovr, status_label) VALUES('rmi-01M91WENSPHDJD6ZV9REJHNQ8G', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '1780', 'merge-cleanup --record-sweep requires --batch <id>', 'Queue / parked intake', '159', '🆕', NULL, NULL, NULL, 'PROJECT/2-WORKING/GH-1780-RECORD-SWEEP-REQUIRES-BATCH.md', 'https://github.com/HiQS-Labs/XYZ-forge/issues/1780', '- **GH-1780 · merge-cleanup --record-sweep requires --batch <id>** 🆕 — [GH-1780-RECORD-SWEEP-REQUIRES-BATCH.md](PROJECT/2-WORKING/GH-1780-RECORD-SWEEP-REQUIRES-BATCH.md) · [#1780](https://github.com/HiQS-Labs/XYZ-forge/issues/1780) (rated 55/55/50/70)', '2026-12-05T01:17:47Z', '2026-12-05T01:17:47Z', '55', '55', '50', '70', NULL, NULL);
 INSERT INTO roadmap_items(global_id, repo_gid, gh_number, title, section, position, status_marker, complexity, risk, effort, doc_path, issue_url, raw_text, first_seen, updated_at, rating_pri, rating_sev, rating_appeal, rating_effort, rating_ovr, status_label) VALUES('rmi-01M921NW95N5JES3TAYB2H2GAP', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '1786', 'New skill /review-merged-xyz: post-merge regression review', 'Queue / parked intake', '160', '🆕', NULL, NULL, NULL, 'PROJECT/2-WORKING/GH-1786-REVIEW-MERGED-XYZ.md', 'https://github.com/HiQS-Labs/XYZ-forge/issues/1786', '- **GH-1786 · New skill /review-merged-xyz: post-merge regression review** 🆕 — [GH-1786-REVIEW-MERGED-XYZ.md](PROJECT/2-WORKING/GH-1786-REVIEW-MERGED-XYZ.md) · [#1786](https://github.com/HiQS-Labs/XYZ-forge/issues/1786) (rated 55/45/50/45)', '2026-12-05T02:49:06Z', '2026-12-05T02:49:06Z', '55', '45', '50', '45', NULL, NULL);
+INSERT INTO roadmap_items(global_id, repo_gid, gh_number, title, section, position, status_marker, complexity, risk, effort, doc_path, issue_url, raw_text, first_seen, updated_at, rating_pri, rating_sev, rating_appeal, rating_effort, rating_ovr, status_label) VALUES('rmi-01M9242QCSG6NGTT7CPY61GGPQ', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '1821', 'Gate attempt cap: settle published-but-unfinished bookings so successes stop using up the budget', 'In progress', '161', '🚧', NULL, NULL, NULL, 'PROJECT/2-WORKING/GH-1821-ATTEMPT-VISIBILITY.md', 'https://github.com/HiQS-Labs/XYZ-forge/issues/1821', '- **GH-1821 · Gate attempt cap: settle published-but-unfinished bookings so successes stop using up the budget** 🆕 — [GH-1821-ATTEMPT-VISIBILITY.md](PROJECT/2-WORKING/GH-1821-ATTEMPT-VISIBILITY.md) · [#1821](https://github.com/HiQS-Labs/XYZ-forge/issues/1821) (rated 60/55/50/80)', '2026-12-05T03:31:04Z', '2026-12-05T04:23:34Z', '60', '55', '50', '80', NULL, 'in-progress');
 -- table: jog_queue
 INSERT INTO jog_queue(global_id, repo_gid, gh_number, position, status, created_at, updated_at, attempt_count, lease_pid, failure_reason) VALUES('jog-01M122D1G6F8AWEKQHKFPCFD37', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '275', '1', 'completed', '2026-08-27T16:56:10Z', '2026-08-27T18:11:04Z', '5', NULL, 'preflight: already-landed');
 INSERT INTO jog_queue(global_id, repo_gid, gh_number, position, status, created_at, updated_at, attempt_count, lease_pid, failure_reason) VALUES('jog-01M122D1WM4Z659A8N591AR0H8', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '269', '1', 'failed', '2026-08-27T16:56:10Z', '2026-08-27T18:39:22Z', '3', NULL, 'drive failed (exit 7)');
@@ -4846,6 +4847,9 @@ INSERT INTO op_receipts(op, target_gid, at, txn_id, session_id, state_digest_bef
 INSERT INTO op_receipts(op, target_gid, at, txn_id, session_id, state_digest_before, state_digest_after) VALUES('roadmap-rate', 'rmi-01M921NW95N5JES3TAYB2H2GAP', '2026-12-05T02:49:06Z', '9e88e11282e24796bb93eba0c834e552', 'default', 'a08882d1c5a30b28b4bc5de90acc799287918bc47d5366b9548d68549552aa06', 'ad3f3487e17d68499059cf4991f3f4e20a0647f095de7f9158477f3bf8c31e32');
 INSERT INTO op_receipts(op, target_gid, at, txn_id, session_id, state_digest_before, state_digest_after) VALUES('roadmap-update', 'rmi-01M921NW95N5JES3TAYB2H2GAP', '2026-12-05T02:49:06Z', 'a926a20fd368405aa5385b8729a04dfd', 'default', 'ad3f3487e17d68499059cf4991f3f4e20a0647f095de7f9158477f3bf8c31e32', 'ad3f3487e17d68499059cf4991f3f4e20a0647f095de7f9158477f3bf8c31e32');
 INSERT INTO op_receipts(op, target_gid, at, txn_id, session_id, state_digest_before, state_digest_after) VALUES('merge-rebuild', 'reanchor:356', '2026-12-05T02:49:12Z', 'd83fdf680292404ca18a68e9fb942ec5', 'default', 'c07e5ae53d3bb3f5cb224aef0247e411cb34f788fe511b70faf3cbd8fbb8dda2', 'ad3f3487e17d68499059cf4991f3f4e20a0647f095de7f9158477f3bf8c31e32');
+INSERT INTO op_receipts(op, target_gid, at, txn_id, session_id, state_digest_before, state_digest_after) VALUES('roadmap-pickup', 'rmi-01M9242QCSG6NGTT7CPY61GGPQ', '2026-12-05T03:31:04Z', '85df35e62faf468e835a583e3f09c868', 'default', 'ad3f3487e17d68499059cf4991f3f4e20a0647f095de7f9158477f3bf8c31e32', '99b664489943258c5c9de9d6951bba85b0372f95e5489c67569fda4f1551b405');
+INSERT INTO op_receipts(op, target_gid, at, txn_id, session_id, state_digest_before, state_digest_after) VALUES('roadmap-rate', 'rmi-01M9242QCSG6NGTT7CPY61GGPQ', '2026-12-05T04:23:32Z', '3cab1039c5204d40979e1eaf47d14604', 'default', '99b664489943258c5c9de9d6951bba85b0372f95e5489c67569fda4f1551b405', '8a5a1d0e1ad4be495587eb69e7d62b4019ef615bc94ad6d1b5f3989994b9f642');
+INSERT INTO op_receipts(op, target_gid, at, txn_id, session_id, state_digest_before, state_digest_after) VALUES('roadmap-update', 'rmi-01M9242QCSG6NGTT7CPY61GGPQ', '2026-12-05T04:23:34Z', 'a8f876a3eaf34e4da67de6d32377bb6e', 'default', '8a5a1d0e1ad4be495587eb69e7d62b4019ef615bc94ad6d1b5f3989994b9f642', 'b41515e9ce32f482ee5353d2aa67aa23ad167180f067375b9d33b8c542c11f61');
 -- table: work_events
 INSERT INTO work_events(global_id, repo_gid, gh_number, txn_id, event, payload, at) VALUES('wev-01M2CBC3C2HSWRSBY81TAZHYY0', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '568', 'df2ee890077d486dbe23311c5dd74d82', 'updated', '{"marker": "\u2705", "section": "Completed"}', '2026-09-13T03:01:02Z');
 INSERT INTO work_events(global_id, repo_gid, gh_number, txn_id, event, payload, at) VALUES('wev-01M2CGH1A7Z979TG5DQJHN8DX6', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '591', '6d3d7a7619c247b5a85a039ea98756bd', 'parked', '{"section": "Queue / parked intake"}', '2026-09-13T04:31:07Z');
@@ -6834,3 +6838,6 @@ INSERT INTO work_events(global_id, repo_gid, gh_number, txn_id, event, payload,
 INSERT INTO work_events(global_id, repo_gid, gh_number, txn_id, event, payload, at) VALUES('wev-01M921NWDQFY435BEWD5R01G3X', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '1786', 'e3d98b3b701949189d14dd53c9504af9', 'parked', '{"section": "Queue / parked intake"}', '2026-12-05T02:49:06Z');
 INSERT INTO work_events(global_id, repo_gid, gh_number, txn_id, event, payload, at) VALUES('wev-01M921NWKHM0FHX6HJ7V5J5QQS', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '1786', '9e88e11282e24796bb93eba0c834e552', 'rated', '{"rated": "55/45/50/45"}', '2026-12-05T02:49:06Z');
 INSERT INTO work_events(global_id, repo_gid, gh_number, txn_id, event, payload, at) VALUES('wev-01M921NWS3K5GBFVRTS0D6VMAW', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '1786', 'a926a20fd368405aa5385b8729a04dfd', 'updated', '{"marker": "\ud83c\udd95", "section": "Queue / parked intake", "source": "roadmap-update", "transition": false}', '2026-12-05T02:49:06Z');
+INSERT INTO work_events(global_id, repo_gid, gh_number, txn_id, event, payload, at) VALUES('wev-01M9242QEAD3FAB7C0CS97GQ86', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '1821', '85df35e62faf468e835a583e3f09c868', 'parked', '{"section": "Queue / parked intake"}', '2026-12-05T03:31:04Z');
+INSERT INTO work_events(global_id, repo_gid, gh_number, txn_id, event, payload, at) VALUES('wev-01M9272SQSRCGE78VQ3KXWCSEN', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '1821', '3cab1039c5204d40979e1eaf47d14604', 'rated', '{"rated": "60/55/50/80"}', '2026-12-05T04:23:32Z');
+INSERT INTO work_events(global_id, repo_gid, gh_number, txn_id, event, payload, at) VALUES('wev-01M9272VPX6GJX6ZKP9WFB1DRC', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '1821', 'a8f876a3eaf34e4da67de6d32377bb6e', 'in_flight', '{"accepted_start": true, "marker": "\ud83d\udea7", "section": "In progress", "source": "roadmap-update", "transition": true}', '2026-12-05T04:23:34Z');

~~~~

## Evidence directory TESTS-RESULTS/2026-12-05+GH-1821/ (read these files in the worktree)

# GH-1821 manual check: attempt-cap visibility and close-at-publish

Date: 2026-12-05. Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1821. Base: `ab2fc9bee` (origin/development). Candidate: see `provenance.jsonl` (`sha` column).

What was checked, against copies of live `.tick/attempts` files in a throwaway accounting root and local bare git origins (the live `.tick/attempts` was only read with `cp`; no network):

- Two `active` rows: `attempt-start` still exits 3, and now lists both rows (state, short start SHA, age, branch, kind, a local `tip=` reading labelled UNPROVEN).
- `[active, failed]`: still exits 3, nothing reset.
- Legacy timestamp rows: listed as legacy, no crash; `attempt-status` on a task with no file says so.
- `attempt-status` never writes: sha256 of the file is printed before and after each run (equal).
- Tip reading: at start, N commits past, rewound branch and sibling tip both "not a descendant", retired checkout "unavailable".
- Publish boundary against a local bare origin: accepted push then `attempt-finish completed` archives the record and the next booking is round 1; a receiver-rejected push with no finish leaves the row active, the next booking is round 2 and the third is refused (exit 3); control: finishing `completed` after the rejected push trips the no-archive assertion.
- Clone probes (reviewer-supplied, kept as `probe-*.txt`): archive-only, archive plus one rebooking, archive plus two rebookings, a booking that lands before the refusal's lock, an absent record at the preliminary read with a double replacement, and a partial (promisor) clone whose start commit is missing locally. The log runs each against the base, the two earlier candidate designs and the candidate: the base prints nothing useful or has no `attempt-status`; each earlier design fails exactly the probe it was built after (count-only guard exits 1 on the twice-rebooked probe; snapshot-before guard exits 1 on the concurrent-booking probe and still fetched into the promisor clone; the prefix guard without an anchor exits 1 on the empty-start probe); the candidate exits 0 on all six, exit code of the CLI stays 3, and a moved-on record is reported as "the attempt record changed after the refusal".

Pre-fix red controls: `manual-check-pre-fix.log` runs the same commands against `git archive origin/development utils/py`. The new behaviors fail there (`attempt-status` is an invalid choice, no rows listed, tip assertions FAIL); the existing accounting controls (refusal exit 3, finish then round 1, rejected push stays consumed) pass on both.

Regression only (not proof of the Python path): `test/lane-attempt-cap.sh` (Bash twins) and `test/gh280-jog-marathon-adapter.sh` (Jog). Publisher suites for the edited skill folders: see the PR body.

Limits: the `tip=` reading is a local-only hint and proves nothing about publication; no change to cap, counting, exit codes, Jog, or existing rows. Wrapper (issue step 3) deferred until a re-measure after two weeks.


### provenance.jsonl

~~~
{"kind": "manual_check_red_control", "command": "manual-check driver (every command is echoed in the log) run against `git archive origin/development utils/py`, the unchanged base", "sha": "ab2fc9bee", "platform": "macOS darwin", "result": "red on newly required behavior: attempt-status is an invalid choice (exit 2), exhaustion prints no row lines, all tip-comparison assertions FAIL; green controls: exit 3 refusal, finish completed archives and next booking is round 1, rejected push stays consumed, forced-completion control assertion trips", "log": "manual-check-pre-fix.log", "identity": "throwaway accounting root; fixtures are copies of live .tick/attempts files (read-only cp); live .tick/attempts never written; local bare origin, no network"}
{"kind": "manual_check", "command": "same driver against the candidate utils/py", "sha": "11467910e", "platform": "macOS darwin", "result": "10 ASSERT PASS plus 1 expected-FAIL control: two active rows and [active,failed] refused exit 3 with rows listed; attempt-status sha256 before==after per fixture; legacy rows listed without crash; tip at start / N past / not a descendant (rewind, sibling) / unavailable; accepted push then finish completed gives archive and next booking round 1; rejected push leaves row active, round 2, third refused exit 3; finishing after a rejected push trips the no-archive assertion", "log": "manual-check-post-fix.log", "identity": "same throwaway root and local bare origin; no network"}
{"kind": "clone_probe", "command": "reviewer-supplied probes (probe-archive-only.py.txt, probe-rebook.py.txt, probe-rebook-twice.py.txt, probe-concurrent-booking.py.txt, probe-empty-start.py.txt, probe-promisor.sh.txt), PYTHONPATH=utils/py, run against the base, 2afe84109 (count-only guard), cce3188ae (snapshot-before guard), 6f09755d2 (prefix guard without anchor) and the candidate", "sha": "11467910e", "platform": "macOS darwin", "result": "each earlier design fails exactly the probe it was built after (2afe84109: twice-rebooked, promisor; cce3188ae: concurrent-booking, promisor; 6f09755d2: empty-start); candidate exit 0 on all six with CLI exit 3", "log": "concurrent-archive-probes.log", "identity": "scratch temp dirs inside the working directory; no network"}
{"kind": "regression_suite", "command": "bash test/lane-attempt-cap.sh; bash test/gh280-jog-marathon-adapter.sh (un-sandboxed, disposable verify clone at the candidate)", "sha": "11467910e", "platform": "macOS darwin", "result": "lane-attempt-cap 26 pass 0 fail (rc 0); gh280-jog-marathon-adapter 270 pass 0 fail (rc 0)", "log": "regression-suites.log", "identity": "regression only: Bash twins and Jog, not proof of the new Python path"}
{"kind": "regression_suite", "command": "bash test/gh620-skills-army-mini-sync.sh; test/gh589-xyz-mini-sync.sh; test/gh589-consult-no-tick.sh; test/gh589-skill-viewer.sh (un-sandboxed, disposable verify clone)", "sha": "11467910e", "platform": "macOS darwin", "result": "gh620 28/0; gh589-xyz-mini-sync 39/0; gh589-consult-no-tick 6/0; gh589-skill-viewer 8/0 (all rc 0)", "log": "regression-suites.log", "identity": "publisher suites required for edited published skill folders; code unchanged since dacab6727"}
~~~

### regression-suites.log

~~~
lane-attempt-cap rc=0   lane-attempt-cap: 26 pass, 0 fail
gh280-jog-marathon-adapter rc=0   gh280-jog-marathon-adapter: 270 pass, 0 fail
gh620-skills-army-mini-sync rc=0 gh620-skills-army-mini-sync: 28 passed, 0 failed
gh589-xyz-mini-sync rc=0 gh589-xyz-mini-sync: 39 passed, 0 failed
gh589-consult-no-tick rc=0 gh589-consult-no-tick: 6 passed, 0 failed
gh589-skill-viewer rc=0 gh589-skill-viewer: 8 passed, 0 failed
~~~
