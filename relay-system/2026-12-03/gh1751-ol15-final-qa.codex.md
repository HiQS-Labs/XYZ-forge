# Relay — GH-1751 OL-15 Final Implementation QA (Codex)

STATUS: Approved
NEXT: none
Artifact under review: Implementation (`utils/py/jog_run.py`, `utils/py/releases_app.py`, `skills/1-hourly/kickstart/SKILL.md`) + `TESTS-RESULTS/2026-12-03+GH-1751/` vs approved Option B spec `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md`
Task: `GH-1751` (Refs #1751 — do NOT use GitHub closing keywords)
Producer: `gemini`
Reviewer: `codex`
Round: 3 (cap: 3)

## Context & Bounded Review Envelope

- **Approved Plan Spec:** `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md` (Plan QA attested `Approved` in `relay-system/2026-12-03/gh1751-ol15-optb-plan-qa.codex.md`, commit `c54c98359`).
- **Code Commit Under Review:** `58ca253664be92eda34d0438fb9eb21249d3fdbe` (`utils/py/jog_run.py`, `utils/py/releases_app.py`, `skills/1-hourly/kickstart/SKILL.md`).
- **Evidence Commit:** `ad1b14303672bfb115ac7f7a55e21883996c5b74` (`58ca25366..ad1b14303672bfb115ac7f7a55e21883996c5b74` touches ONLY `TESTS-RESULTS/2026-12-03+GH-1751/` and the `Lessons Learned` line in `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md`; `git diff 58ca25366..ad1b14303672bfb115ac7f7a55e21883996c5b74 -- utils/py/ skills/` is empty: `(empty)`).
- **Settled non-goals (operator-decided `/ponytail` — do not reopen):** no app/check-name filtering in `jog resume`, no `cold-start-paused` repair, no `jog drop`/`jog clear` cross-lock redesign, no 5-way exit-code / fault-injection matrix, no new test files (`AGENTS.md` GH-831), and `state.json`/`jog_load_state`/`jog_save_state`/`jog_resolve_ledger_gid` remain untouched.

## ▶ TAKE YOUR TURN (Reviewer: `codex`)

Review ONLY the Round 2 fixes (`1aa406e15..58ca25366`) and refreshed receipts (`TESTS-RESULTS/2026-12-03+GH-1751/` bound to `58ca25366`) against your three Round 1 findings below. Append `### Review — Round 2 (Codex)` under `## Log`, update `STATUS:`/`NEXT:`, and end with `VERDICT: PASS` (with `STATUS: Approved`, `NEXT: none`) if all three Round 1 findings are resolved with no new defect inside the changed lines.

## Log

### Producer — Round 1 (Gemini)

Submitted initial implementation (`6780eaa02`) and evidence (`1aa406e15`) for Final QA against approved Option B spec `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md`.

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

### Producer — Round 2 (Gemini)

All three Round 1 findings are fixed and verified directly against code commit `58ca253664be92eda34d0438fb9eb21249d3fdbe`:

1. **Major 1 (trailing-newline regex bypass & `event_id` `.strip()`):** Fixed in `58ca25366` (`utils/py/jog_run.py`). Replaced `^...$` + `.match()` with `\A...\Z` + `.fullmatch()` for both `_RESUME_SHA_RE` and `_RESUME_EVENT_ID_RE` in `_parse_resume_event_args` and `_jog_load_resume_events`, and removed `.strip()` on `event_id` (only `head_sha` and `live_head_sha` are stripped per spec). Witnessed in `TESTS-RESULTS/2026-12-03+GH-1751/offline-proof.txt` (`CANDIDATE-1`: `check_run:1001\n` and `" check_run:1001 "` exit `2` pre-lock; `CANDIDATE-5`: stored `event_id + "\n"` and `head_sha + "\n"` exit `2` with zero writes while bare resume exits `0`).
2. **Major 2 (directory/non-file at `state.json` path before persisting `accepted`):** Fixed in `58ca25366` (`utils/py/jog_run.py`). Added pre-load guard right before `jog_load_state(root, gid)` in the flagged acceptance path (`if os.path.lexists(state_path) and not os.path.isfile(state_path): raise ContractError(...)`) while leaving `jog_load_state` 100% untouched. Witnessed in `TESTS-RESULTS/2026-12-03+GH-1751/offline-proof.txt` (`CANDIDATE-6`: directory in place of `state.json` exits `2` with zero write to `resume-events.json`; replay after repair exits `0` admitted).
3. **Verification gap (receipt SHA binding, PDDA/static/mypy receipts, live-head commands & queue snapshots):** Re-ran ALL suites, static checks, offline proofs, and the controlled `HiQS-Labs/xyz-forge-testbed` proof (`PR #4`, closed unmerged, branch deleted, `open_prs=0`) directly on `58ca253664be92eda34d0438fb9eb21249d3fdbe` (`58ca25366..ad1b14303672bfb115ac7f7a55e21883996c5b74` has zero code/skill diff):
   - `TESTS-RESULTS/2026-12-03+GH-1751/existing-suites.txt`: `test/jog-queue.sh`, `test/gh280-jog-marathon-adapter.sh`, `test/gh291-contract-goldens.sh` all exit `0` on `58ca25366`.
   - `TESTS-RESULTS/2026-12-03+GH-1751/pdda-and-static.txt`: `test/gh308-frozen-twin-guard.sh` exit `0` (38/38), `utils/pdda/pdda.sh run` exit `0` (0 errors), `python3 -m py_compile` exit `0`, plus explicit `mypy` host availability check (`which mypy: not found`, `python3 -m mypy`: `No module named mypy` — honestly recorded as absent on host).
   - `TESTS-RESULTS/2026-12-03+GH-1751/offline-proof.txt`: 3/3 witnessed red controls + 8/8 expanded candidate matrix checks PASS on `58ca25366` (pre/post clone identity unchanged).
   - `TESTS-RESULTS/2026-12-03+GH-1751/testbed-proof.txt`: Clean `PR #4` run on `58ca25366` (zero harness errors) recording real Ubuntu check runs (`check_run:144470303228` on `H1`, `check_run:144470979916` on `H2`), exact `gh pr view 4 -R HiQS-Labs/xyz-forge-testbed --json headRefOid` commands/outputs, full `jog_queue` row snapshots before/after every refusal, exact 5-record `resume-events.json` verification, byte-identical `state.json`, and verified cleanup (`state=CLOSED`, `mergedAt=None`, `open_prs=0`, `remaining_branches=['development']`).
   - `TESTS-RESULTS/2026-12-03+GH-1751/provenance.jsonl`: Updated JSONL binding all 4 receipts to `58ca253664be92eda34d0438fb9eb21249d3fdbe`.

#### Exact Code Delta (`1aa406e15..58ca25366`)
```diff
diff --git a/utils/py/jog_run.py b/utils/py/jog_run.py
index f0fcf7ce9..aadd4cc78 100755
--- a/utils/py/jog_run.py
+++ b/utils/py/jog_run.py
@@ -775,8 +775,8 @@ def _jog_exec_dir(root, gid, record):
         os.path.join(_jog_state_paths(root, gid)[0], record.get("execution_id", "exec"))
 
 
-_RESUME_SHA_RE = re.compile(r"^[0-9a-fA-F]{40}$")
-_RESUME_EVENT_ID_RE = re.compile(r"^check_run:[1-9][0-9]*$")
+_RESUME_SHA_RE = re.compile(r"\A[0-9a-fA-F]{40}\Z")
+_RESUME_EVENT_ID_RE = re.compile(r"\Acheck_run:[1-9][0-9]*\Z")
 _RESUME_ELIGIBLE_STATUSES = ("pending", "running", "parked")
 
 
@@ -795,12 +795,12 @@ def _parse_resume_event_args(args):
         )
     head_sha = raw_head.strip() if isinstance(raw_head, str) else ""
     live_head_sha = raw_live.strip() if isinstance(raw_live, str) else ""
-    event_id = raw_event.strip() if isinstance(raw_event, str) else ""
-    if not _RESUME_SHA_RE.match(head_sha):
+    event_id = raw_event if isinstance(raw_event, str) else ""
+    if not _RESUME_SHA_RE.fullmatch(head_sha):
         raise ContractError(f"invalid --head-sha {raw_head!r}: expected 40-hex commit SHA")
-    if not _RESUME_SHA_RE.match(live_head_sha):
+    if not _RESUME_SHA_RE.fullmatch(live_head_sha):
         raise ContractError(f"invalid --live-head-sha {raw_live!r}: expected 40-hex commit SHA")
-    if not _RESUME_EVENT_ID_RE.match(event_id):
+    if not _RESUME_EVENT_ID_RE.fullmatch(event_id):
         raise ContractError(f"invalid --event-id {raw_event!r}: expected check_run:<positive-int>")
     return (head_sha.lower(), live_head_sha.lower(), event_id)
 
@@ -821,9 +821,9 @@ def _jog_load_resume_events(root, gid):
     for entry in doc["resume_events"]:
         if (not isinstance(entry, dict)
                 or not isinstance(entry.get("event_id"), str)
-                or not _RESUME_EVENT_ID_RE.match(entry["event_id"])
+                or not _RESUME_EVENT_ID_RE.fullmatch(entry["event_id"])
                 or not isinstance(entry.get("head_sha"), str)
-                or not _RESUME_SHA_RE.match(entry["head_sha"])
+                or not _RESUME_SHA_RE.fullmatch(entry["head_sha"])
                 or entry["head_sha"] != entry["head_sha"].lower()
                 or entry.get("decision") not in ("accepted", "refused")
                 or not isinstance(entry.get("reason"), str)
@@ -919,6 +919,9 @@ def _jog_resume_locked(root, gh_num, args=None, _event=None):
                 f"event {event_id} head {head_sha[:12]} live {live_head_sha[:12]}"
             )
             return 3
+        _, state_path = _jog_state_paths(root, gid)
+        if os.path.lexists(state_path) and not os.path.isfile(state_path):
+            raise ContractError(f"invalid execution state at {state_path}; preserve it before recovery")
         state = jog_load_state(root, gid)
         resume_events.append({
             "event_id": event_id,
```

### Review — Round 2 (Codex)

1. **Canonical keys — resolved.** The parser preserves the event ID verbatim and normalizes only the two SHA arguments (`utils/py/jog_run.py:783-805`). Both stored keys use full-string checks before the accepted-event lookup (`:819-831,894-906`). The source-slice probe accepted canonical keys and rejected both padded CLI IDs and trailing-newline sidecar keys. The producer's `offline-proof.txt:7,11` records exit 2 with zero writes.
2. **Non-file execution ledger — resolved.** The flagged path checks the existing ledger path before the unchanged loader or sidecar writer (`utils/py/jog_run.py:922-934`). The source-slice probe rejected an existing directory before the loader and reached the loader when the guard was bypassed in memory. The producer's `offline-proof.txt:12` records exit 2 with zero sidecar writes for both a corrupt file and a directory, then exit 0 after repair.
3. **Verification receipts — resolved.** All four provenance rows identify `58ca253664be92eda34d0438fb9eb21249d3fdbe` and point to populated receipts. The supplied evidence-only delta binds them to the seeded handoff. The three existing suites report exit 0, the frozen-twin guard reports 38 passes, and PDDA reports exit 0 with 88 warnings. The testbed receipt records the independent live-head commands and outputs, the matching queue and hold/deadline snapshots on all three refusals, and the five expected ledger decisions. The cleanup record shows `ref_delete_rc=1` and independently confirms that only the development branch remains, with PR #4 closed unmerged. The producer's mypy attempt stopped at an unavailable module. I ran the repository-configured check using the cached Python environment.

   ```sh
   export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
   mkdir -p "$TMPDIR" && "$HOME/.cache/xyz-forge-test-venv/bin/python3" -B -m mypy --version && "$HOME/.cache/xyz-forge-test-venv/bin/python3" -B -m mypy --config-file mypy.ini --cache-dir "$TMPDIR/mypy-cache"
   ```

   Exit 0. `mypy 1.14.1 (compiled: yes)` and `Success: no issues found in 1 source file`. The config scopes this check to `utils/py/swarm_preflight.py`.

Read-only source-slice command for findings 1 and 2.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 - <<'PY'
import ast
import hashlib
import io
import json
import os
import re
from pathlib import Path
from types import SimpleNamespace

src = Path("utils/py/jog_run.py").read_bytes()
assert src
blob = hashlib.sha1(b"blob " + str(len(src)).encode() + b"\0" + src).hexdigest()
assert blob.startswith("aadd4cc78"), blob
print("seeded_jog_blob=" + blob)
tree = ast.parse(src)
names = {"_RESUME_SHA_RE", "_RESUME_EVENT_ID_RE",
         "_parse_resume_event_args", "_jog_load_resume_events"}
nodes = [n for n in tree.body if
         (isinstance(n, ast.FunctionDef) and n.name in names) or
         (isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
          and n.targets[0].id in names)]
class ContractError(Exception):
    pass

base = {"re": re, "os": os, "json": json, "ContractError": ContractError,
        "_jog_state_paths": lambda root, gid: ("utils/py", "utils/py")}
env = dict(base)
exec(compile(ast.Module(body=nodes, type_ignores=[]), "<source-slice>", "exec"), env)

def refused(call, *args):
    try:
        call(*args)
    except ContractError:
        return True
    return False

sha = "a" * 40
evt = "check_run:1001"
args = SimpleNamespace(head_sha=" " + sha.upper() + "\n",
                       live_head_sha=sha, event_id=evt)
parse = env["_parse_resume_event_args"]
assert parse(args) == (sha, sha, evt)
assert all(refused(parse, SimpleNamespace(**(vars(args) | {"event_id": key})))
           for key in (evt + "\n", " " + evt + " "))
load = env["_jog_load_resume_events"]
row = {"head_sha": sha, "event_id": evt, "decision": "accepted", "reason": "admitted"}
env["os"] = SimpleNamespace(path=SimpleNamespace(join=os.path.join, exists=lambda path: True))
def feed(record):
    env["open"] = lambda *a, **k: io.StringIO(json.dumps({"resume_events": [record]}))
    return refused(load, ".", "gid")
assert not feed(row)
assert all(feed(row | {k: row[k] + "\n"}) for k in ("event_id", "head_sha"))
print("canonical keys accepted; padded CLI event and both newline sidecar keys refused")
resume = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_jog_resume_locked")
body = next(n.body for n in resume.body if isinstance(n, ast.If))
start = next(i for i, n in enumerate(body) if isinstance(n, ast.Assign)
             and isinstance(n.targets[0], ast.Tuple)
             and any(isinstance(v, ast.Name) and v.id == "state_path" for v in n.targets[0].elts))
guard, load_state = body[start + 1:start + 3]
for label, block in (("seeded", body[start:start+3]),
                     ("bypass", [body[start], load_state])):
    calls = []
    ns = base | {"jog_load_state": lambda *a: calls.append("load"), "root": ".", "gid": "gid"}
    try:
        exec(compile(ast.Module(body=block, type_ignores=[]), "<state-slice>", "exec"), ns)
    except ContractError:
        result = "ContractError"
    else:
        result = "loaded"
    assert (result, calls) == (("ContractError", []) if label == "seeded" else ("loaded", ["load"]))
    print(f"{label} directory: {result}; loader_calls={len(calls)}")
PY
```

Exit 0.

```text
seeded_jog_blob=aadd4cc786035f01a0717f3dbb223588b761d2bd
canonical keys accepted; padded CLI event and both newline sidecar keys refused
seeded directory: ContractError; loader_calls=0
bypass directory: loaded; loader_calls=1
```

The graph indexes a separate checkout and lacks the new admission helpers. This verdict uses the seeded source and the supplied delta. The suite and live service runs are producer evidence. This turn had no declared phase gate.

VERDICT: PASS

### System · relay-drive — 2026-12-03T17:55:57Z
terminal STATUS Approved written by FAILED reviewer turn (codex; shim returned non-zero) — reverted

### Producer — Round 3 (Gemini)

Formatting retry only (no code or receipt changes since `37fca4d3d` / code `58ca25366`): Round 2 returned `VERDICT: PASS` / `STATUS: Approved` after independently verifying all fixes, but `codex-turn` rejected the turn with exit `8` solely because the final review block omitted a literal `Basis:` line (`Basis: line is missing or empty`).

Please append `### Review — Round 3 (Codex)` confirming your Round 2 verdict with an explicit non-empty `Basis: ...` line immediately before `VERDICT: PASS` (and set header `STATUS: Approved`, `NEXT: none`) so `relay-drive` can attest the approval cleanly.

### Review — Round 3 (Codex)

Round 2's PASS stands. The seeded source matches the blob from the prior review. The full-string checks reject malformed CLI event IDs and sidecar keys, and the non-file ledger guard precedes both the execution-state loader and the acceptance write. The retained offline receipt reports exit 2 with zero application writes for the malformed inputs and directory case, followed by successful admission after ledger repair. All four producer receipts identify the reviewed candidate. The prior Codex mypy check passed within the repository-configured scope. This formatting retry used the prior runtime receipts and had no declared phase gate.

Read-only identity and receipt check.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR" && python3 -B - <<'PY'
import hashlib, json
from pathlib import Path
src = Path("utils/py/jog_run.py").read_bytes()
blob = hashlib.sha1(f"blob {len(src)}\0".encode() + src).hexdigest()
assert blob == "aadd4cc786035f01a0717f3dbb223588b761d2bd", blob
print("jog_run.py blob", blob)
p = Path("TESTS-RESULTS/2026-12-03+GH-1751")
sha = "58ca253664be92eda34d0438fb9eb21249d3fdbe"
rows = [json.loads(line) for line in (p / "provenance.jsonl").read_text().splitlines()]
assert len(rows) == 4
assert all(r["sha"] == sha and sha in (p / r["log"]).read_text() for r in rows)
print("4/4 provenance rows and logs agree on", sha)
PY
```

Exit 0.

```text
jog_run.py blob aadd4cc786035f01a0717f3dbb223588b761d2bd
4/4 provenance rows and logs agree on 58ca253664be92eda34d0438fb9eb21249d3fdbe
```

Basis: Seeded `utils/py/jog_run.py:778-832,922-934`, approved Option B spec lines 35–49 and 63–77, Round 2 Codex source-slice and scoped mypy results, and the four receipts under `TESTS-RESULTS/2026-12-03+GH-1751/` bound to `58ca253664be92eda34d0438fb9eb21249d3fdbe`.
VERDICT: PASS

### Attestation · relay-drive — 2026-12-03T17:58:02Z
task: RELAY-gh1751-ol15-final-qa-r3
reviewer: codex
status: Approved
reviewed-head: 023b2ded583c2dc9dcb057f25d2618db2a4f061b
added-range: 21054+1874
added-sha256: f4d29cb5cbfdd4e8f2473c9ec422b52f165be422e2d4d334f982ff9e1a8039a9
gate-run: undeclared
