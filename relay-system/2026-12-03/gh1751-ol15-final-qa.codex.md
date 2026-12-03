# Final Implementation QA — GH-1751 OL-15 Event-Identity Admission (Option B)

STATUS: Needs Changes
NEXT: gemini

- **Issue:** Refs #1751 (never close `#1751`)
- **Approved Plan Spec:** `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md` (Plan QA attested `Approved` in `relay-system/2026-12-03/gh1751-ol15-optb-plan-qa.codex.md`, commit `c54c98359`)
- **Reviewed Implementation HEAD:** `1aa406e15aeaf018d4bc0ed50674a4c80108916c` (diff base: `4bf47e7c7`, post `--accepted-start`)
- **Role:** Producer (`gemini`) -> Reviewer (`codex`), 3-round cap

## Round 1 — Producer Handoff

### Review Scope (Strictly Bounded)
Review ONLY the implementation diff (`4bf47e7c7..1aa406e15aeaf018d4bc0ed50674a4c80108916c`) and verification evidence (`TESTS-RESULTS/2026-12-03+GH-1751/`) against the approved Option B spec (`PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md`).

Settled non-goals (operator-decided `/ponytail` — do not reopen):
- No app/check-name filtering in `jog resume` (caller filters third-party checks).
- No pre-existing `cold-start-paused` hold repair.
- No `jog drop`/`jog clear` cross-lock redesign.
- No five-way exit-code matrix or fault-injection matrix.
- No new test files or `validate.sh` entries (`AGENTS.md` GH-831).
- `state.json`, `jog_load_state`, `jog_save_state`, and `jog_resolve_ledger_gid` stay 100% untouched.

### Verification Evidence Committed (`TESTS-RESULTS/2026-12-03+GH-1751/`)
- `existing-suites.txt`: `test/jog-queue.sh`, `test/gh280-jog-marathon-adapter.sh`, `test/gh291-contract-goldens.sh` all exit `0` in disposable `-verify` clone; `test/gh308-frozen-twin-guard.sh` 38/38 pass; `utils/pdda/pdda.sh run` exit `0` (0 errors).
- `offline-proof.txt`: 3/3 witnessed red controls (base `608f3cb86` argparse exit `2`; bypassed `stale_head` FAIL; bypassed `duplicate_event` FAIL) and 8/8 candidate matrix checks PASS (pre-lock validation, eligibility/orphan isolation, admit/duplicate/uppercase/stale, reconcile-sensitive refusal, malformed sidecar isolation, corrupt `state.json` ordering before `accepted` write, legacy `mtime` + GH-292 sidecar-only fallback pair, corrupt `releases.db` `sqlite3.Error`).
- `testbed-proof.txt`: Real controlled proof on private `HiQS-Labs/xyz-forge-testbed` PR #3 (Ubuntu `vendored smoke gate` only, macOS/canary skipped, 0 spend, CodeRabbit/Blacksmith observed and filtered by caller): H1 admit (`check_run:144451454943`, exit `0`) -> H1 duplicate (exit `3`, queue intact) -> push H2 -> stale H1 vs live H2 (exit `3`, queue intact) -> H2 admit (`check_run:144452515567`, exit `0`) -> H2 duplicate (exit `3`, queue intact); `state.json` byte-identical; PR #3 closed unmerged & remote branch deleted (verified).
- `provenance.jsonl`: Structured receipts for all three verification stages.

### Code & Docs Diff (`4bf47e7c7..1aa406e15aeaf018d4bc0ed50674a4c80108916c`)
```diff
diff --git a/skills/1-hourly/kickstart/SKILL.md b/skills/1-hourly/kickstart/SKILL.md
index 6f6ea18a5..57e065b92 100644
--- a/skills/1-hourly/kickstart/SKILL.md
+++ b/skills/1-hourly/kickstart/SKILL.md
@@ -864,6 +864,7 @@ or finishes a matching active reservation when the clone's current head is alrea
   If the host's background command tool kills jobs after 600 seconds, use a host-native detached operation
   with a completion notification that survives the limit. A timer alone cannot establish completion.
   If the host lacks that capability, halt under Transition 3 (Shared Unsafe Stop).
+  When a PR/check watch wakes the owner, filter third-party bot checks (e.g. CodeRabbit or Blacksmith) to the watched GitHub Actions check, observe the live PR head independently (e.g. `gh pr view <pr> --json headRefOid`), and call `releases jog resume <GH> --head-sha <event-sha> --live-head-sha <live-sha> --event-id check_run:<id>` (exit `3` means stale or duplicate event refused — take no action and keep holds/deadlines intact).
 
 ### Step 8. Resume under the original deadline
 
diff --git a/utils/py/jog_run.py b/utils/py/jog_run.py
index 2aad0a2fc..f0fcf7ce9 100755
--- a/utils/py/jog_run.py
+++ b/utils/py/jog_run.py
@@ -775,6 +775,83 @@ def _jog_exec_dir(root, gid, record):
         os.path.join(_jog_state_paths(root, gid)[0], record.get("execution_id", "exec"))
 
 
+_RESUME_SHA_RE = re.compile(r"^[0-9a-fA-F]{40}$")
+_RESUME_EVENT_ID_RE = re.compile(r"^check_run:[1-9][0-9]*$")
+_RESUME_ELIGIBLE_STATUSES = ("pending", "running", "parked")
+
+
+def _parse_resume_event_args(args):
+    """GH-1751 (OL-15): validate optional event-admission flags before acquiring lock."""
+    if args is None:
+        return None
+    raw_head = getattr(args, "head_sha", None)
+    raw_live = getattr(args, "live_head_sha", None)
+    raw_event = getattr(args, "event_id", None)
+    if raw_head is None and raw_live is None and raw_event is None:
+        return None
+    if raw_head is None or raw_live is None or raw_event is None:
+        raise ContractError(
+            "event admission requires all three flags: --head-sha, --live-head-sha, --event-id"
+        )
+    head_sha = raw_head.strip() if isinstance(raw_head, str) else ""
+    live_head_sha = raw_live.strip() if isinstance(raw_live, str) else ""
+    event_id = raw_event.strip() if isinstance(raw_event, str) else ""
+    if not _RESUME_SHA_RE.match(head_sha):
+        raise ContractError(f"invalid --head-sha {raw_head!r}: expected 40-hex commit SHA")
+    if not _RESUME_SHA_RE.match(live_head_sha):
+        raise ContractError(f"invalid --live-head-sha {raw_live!r}: expected 40-hex commit SHA")
+    if not _RESUME_EVENT_ID_RE.match(event_id):
+        raise ContractError(f"invalid --event-id {raw_event!r}: expected check_run:<positive-int>")
+    return (head_sha.lower(), live_head_sha.lower(), event_id)
+
+
+def _jog_load_resume_events(root, gid):
+    """GH-1751 (OL-15): load and validate <root>/.tick/jog/<gid>/resume-events.json."""
+    base, _ = _jog_state_paths(root, gid)
+    path = os.path.join(base, "resume-events.json")
+    if not os.path.exists(path):
+        return {"resume_events": []}
+    try:
+        with open(path, "r", encoding="utf-8") as f:
+            doc = json.load(f)
+    except (OSError, ValueError) as exc:
+        raise ContractError(f"resume events unreadable at {path}: {exc}") from exc
+    if not isinstance(doc, dict) or not isinstance(doc.get("resume_events"), list):
+        raise ContractError(f"invalid resume events at {path}; expected object with resume_events list")
+    for entry in doc["resume_events"]:
+        if (not isinstance(entry, dict)
+                or not isinstance(entry.get("event_id"), str)
+                or not _RESUME_EVENT_ID_RE.match(entry["event_id"])
+                or not isinstance(entry.get("head_sha"), str)
+                or not _RESUME_SHA_RE.match(entry["head_sha"])
+                or entry["head_sha"] != entry["head_sha"].lower()
+                or entry.get("decision") not in ("accepted", "refused")
+                or not isinstance(entry.get("reason"), str)
+                or not entry["reason"].strip()):
+            raise ContractError(f"invalid resume_events entry at {path}; preserve it before recovery")
+    return doc
+
+
+def _jog_save_resume_events(root, gid, doc):
+    """GH-1751 (OL-15): atomic write of <root>/.tick/jog/<gid>/resume-events.json under lock."""
+    _require_jog_primary(root)
+    base, _ = _jog_state_paths(root, gid)
+    path = os.path.join(base, "resume-events.json")
+    tmp = path + f".tmp.{os.getpid()}"
+    try:
+        os.makedirs(base, exist_ok=True)
+        with open(tmp, "w", encoding="utf-8") as f:
+            json.dump(doc, f, indent=2)
+            f.write("\n")
+        os.replace(tmp, path)
+    except OSError as exc:
+        try:
+            os.unlink(tmp)
+        except OSError:
+            pass
+        raise ContractError(f"failed to persist resume events at {path}: {exc}") from exc
+
+
 def jog_resume(root, gh_num, args=None):
     """`jog resume <GH>` — reconcile existing durable state; spends no build turn.
 
@@ -785,21 +862,80 @@ def jog_resume(root, gh_num, args=None):
     a new fire is always the explicit retry-build decision. Holds the supervisor lock like the
     retry verbs (GH-1653); supervised recovery, which already holds it, calls the locked body."""
     _require_jog_primary(root)
+    event = _parse_resume_event_args(args)
     supervisor_lock = JogSupervisorLock(root, conservative=True)
     supervisor_lock.acquire()
     try:
-        return _jog_resume_locked(root, gh_num, args)
+        return _jog_resume_locked(root, gh_num, args, _event=event)
     finally:
         supervisor_lock.release()
 
 
-def _jog_resume_locked(root, gh_num, args=None):
+def _jog_resume_locked(root, gh_num, args=None, _event=None):
     _require_jog_primary(root)
-    gid = jog_resolve_ledger_gid(root, gh_num)
-    if not gid:
-        print(f"jog: GH-{gh_num} is not in the jog queue")
-        sys.exit(2)
-    state = jog_load_state(root, gid)
+    if _event is not None:
+        head_sha, live_head_sha, event_id = _event
+        try:
+            conn = connect(os.path.join(root, "releases.db"), readonly=True)
+            try:
+                rows = conn.execute(
+                    "SELECT global_id, status FROM jog_queue WHERE gh_number = ? LIMIT 2",
+                    (gh_num,),
+                ).fetchall()
+            finally:
+                conn.close()
+        except (sqlite3.Error, OSError) as exc:
+            raise ContractError(f"cannot read jog queue for GH-{gh_num}: {exc}") from exc
+        if len(rows) != 1 or rows[0]["status"] not in _RESUME_ELIGIBLE_STATUSES:
+            raise ContractError(
+                f"GH-{gh_num} has no unique active jog queue row eligible for event admission"
+            )
+        gid = rows[0]["global_id"]
+        events_doc = _jog_load_resume_events(root, gid)
+        resume_events = events_doc["resume_events"]
+        recorded_at = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
+        refusal_reason = None
+        if head_sha != live_head_sha:
+            refusal_reason = "stale_head"
+        elif any(
+            e.get("decision") == "accepted"
+            and e.get("head_sha") == head_sha
+            and e.get("event_id") == event_id
+            for e in resume_events
+        ):
+            refusal_reason = "duplicate_event"
+        if refusal_reason is not None:
+            resume_events.append({
+                "event_id": event_id,
+                "head_sha": head_sha,
+                "live_head_sha": live_head_sha,
+                "decision": "refused",
+                "reason": refusal_reason,
+                "recorded_at": recorded_at,
+            })
+            _jog_save_resume_events(root, gid, events_doc)
+            print(
+                f"jog: resume GH-{gh_num} refused ({refusal_reason}): "
+                f"event {event_id} head {head_sha[:12]} live {live_head_sha[:12]}"
+            )
+            return 3
+        state = jog_load_state(root, gid)
+        resume_events.append({
+            "event_id": event_id,
+            "head_sha": head_sha,
+            "live_head_sha": live_head_sha,
+            "decision": "accepted",
+            "reason": "admitted",
+            "recorded_at": recorded_at,
+        })
+        _jog_save_resume_events(root, gid, events_doc)
+        print(f"jog: resume GH-{gh_num} admitted event {event_id} at {head_sha[:12]}")
+    else:
+        gid = jog_resolve_ledger_gid(root, gh_num)
+        if not gid:
+            print(f"jog: GH-{gh_num} is not in the jog queue")
+            sys.exit(2)
+        state = jog_load_state(root, gid)
     executions = state.get("executions") or []
     if not executions:
         print(f"jog: GH-{gh_num} has no marathon execution state — run `releases jog run "
diff --git a/utils/py/releases_app.py b/utils/py/releases_app.py
index f0dba14a7..0def330ab 100644
--- a/utils/py/releases_app.py
+++ b/utils/py/releases_app.py
@@ -7134,6 +7134,9 @@ def build_parser():
 
     sp_jres = jsub.add_parser("resume", help="reconcile durable Marathon state for an item (spends no token)")
     sp_jres.add_argument("target", help="issue number (e.g. 123 or GH-123)")
+    sp_jres.add_argument("--head-sha", default=None, help="40-hex commit SHA of the triggering check-run event")
+    sp_jres.add_argument("--live-head-sha", default=None, help="40-hex live PR head SHA observed independently by caller")
+    sp_jres.add_argument("--event-id", default=None, help="canonical GitHub check-run identity (check_run:<id>)")
     sp_jres.add_argument("--root", default=argparse.SUPPRESS, help="repository root path")
 
     sp_jrg = jsub.add_parser("retry-gate", help="re-run ONLY the gate against the same head SHA (no builder turn)")
```

### Questions for Reviewer
1. Does the implementation match every normative requirement of the approved Option B spec (`PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md`)?
2. Does the changed code introduce any defect, atomicity/locking issue, or regression inside the changed lines?
3. Are the verification receipts in `TESTS-RESULTS/2026-12-03+GH-1751/` complete and honest against the spec?

Please reply with `VERDICT: PASS` and `STATUS: Approved` if all three hold with no Major findings, or list specific defects inside the diff.

### Review — Round 1 (Codex)

1. **Major — Malformed sidecar keys pass validation and miss duplicate detection.** In `utils/py/jog_run.py:824-827`, `.match()` with `$` accepts an otherwise valid key ending in a newline. The loader preserves that newline, so the exact comparisons at `:900-904` miss the stored accepted record when the canonical event is replayed. For a live-head match and empty execution state, the path appends another acceptance and exits 0 (`:922-944`). The plan requires exit 2 with the malformed sidecar preserved (`PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md:43`). Use full-string validation for both stored keys. The same canonical-input correction should drop `.strip()` for `event_id` at `:798` and use full-string validation at `:803`. The spec explicitly strips the SHAs and requires the event identity itself to be canonical (`:35-39`). Witness the malformed sidecar refusal with a focused offline check.

   Read-only probe, exit 0. It evaluates the patterns extracted from the seeded source and compares the stored value with the canonical replay key.

   ```sh
   PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
   import ast
   import re
   from pathlib import Path

   tree = ast.parse(Path("utils/py/jog_run.py").read_text())
   values = {"_RESUME_EVENT_ID_RE": "check_run:1001", "_RESUME_SHA_RE": "a" * 40}
   for node in tree.body:
       if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
           name = node.targets[0].id
           if name in values:
               pattern = re.compile(ast.literal_eval(node.value.args[0]))
               key = values[name]
               stored = key + "\n"
               print(name, "valid_match", bool(pattern.match(key)),
                     "malformed_match", bool(pattern.match(stored)),
                     "malformed_fullmatch", bool(pattern.fullmatch(stored)),
                     "duplicate_equal", stored == key)
   PY
   ```

   ```text
   _RESUME_SHA_RE valid_match True malformed_match True malformed_fullmatch False duplicate_equal False
   _RESUME_EVENT_ID_RE valid_match True malformed_match True malformed_fullmatch False duplicate_equal False
   ```

2. **Major — A directory in place of `state.json` consumes the event before repair.** The new acceptance path at `utils/py/jog_run.py:922-944` treats every successful `jog_load_state` return as evidence that the state was absent or readable. The legacy loader returns empty executions when `isfile` is false (`:319-320,335`), including when the ledger path exists as a directory. The call then persists `accepted` and returns 0. After repairing the ledger, the same event is refused as a duplicate at `:900-921`. The plan requires an unreadable execution ledger to produce exit 2 before a sidecar write, preserving the ability to replay (`PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md:49`). Distinguish a present non-file from a missing ledger in the flagged acceptance path while preserving the legacy loader. Extend the existing corrupt-ledger manual proof with this case.

   Read-only source-slice probe, exit 0. It points the unchanged loader at an existing directory and performs no CLI or fixture execution.

   ```sh
   PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
   import ast
   from pathlib import Path
   from types import SimpleNamespace

   source = ast.parse(Path("utils/py/jog_run.py").read_text())
   loader = next(node for node in source.body if isinstance(node, ast.FunctionDef) and node.name == "jog_load_state")
   env = {
       "_jog_state_paths": lambda root, gid: ("utils", "utils/py"),
       "JOG_EXECUTION_STATE_SCHEMA": "probe",
       "os": SimpleNamespace(path=SimpleNamespace(isfile=lambda p: Path(p).is_file())),
   }
   exec(compile(ast.Module(body=[loader], type_ignores=[]), "<loader>", "exec"), env)
   print("existing_path_is_dir", Path("utils/py").is_dir(),
         "jog_load_state_executions", env["jog_load_state"](".", "gid")["executions"])
   PY
   ```

   ```text
   existing_path_is_dir True jog_load_state_executions []
   ```

3. **Verification gap — [Unverified — needs clone run or retained receipt].** The three Jog suite logs, witnessed red controls, offline matrix, and five reported live-check cases all identify candidate `6780eaa02fa3a4bb7f8147284ade177b695241e4`. The handoff names `1aa406e15aeaf018d4bc0ed50674a4c80108916c`. Supply the path-scoped delta or equivalence evidence for the revisions behind the receipts. The command `rg -n 'mypy|pdda\.sh run|gh308-frozen' TESTS-RESULTS/2026-12-03+GH-1751` exited 0 with one match, the frozen-twin 38/38 summary in `provenance.jsonl:1`. Attach the required mypy and PDDA command results, including a durable PDDA receipt for the exit 0 reported in the handoff (`PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md:63,75`). The live-check receipt discloses a post-assertion harness error and records cleanup. Its five CLI observations are producer evidence. For the independently observed live heads and preserved hold/deadline, show the observation command and snapshot fields in the retained receipt or point to the existing trace.

The seeded code otherwise follows the approved flow through pre-lock SHA validation, conservative supervisor locking, a read-only unique-row lookup, stale-before-duplicate ordering, and sidecar replacement under the lock. The refusal branches return before reconciliation. Bare CLI resume and supervisor recovery follow the legacy selector. Kickstart Step 7 documents the caller's check selection and live-head lookup. The graph indexes a separate checkout, and its call trace required unavailable approval. The call-path conclusions use the seeded source and supplied diff. No phase gate was declared or run in this turn.

Basis: Seeded implementation diff and files, Option B spec lines 33–50 and 63–77, `utils/py/jog_run.py:317-335,778-944,3335`, `utils/py/releases_app.py:5241-5257,7135-7140`, Kickstart Step 7, four retained evidence files, and the read-only probes above.
VERDICT: FAIL
