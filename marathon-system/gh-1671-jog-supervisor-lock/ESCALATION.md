# ESCALATION — Marathon Phase gh-1671-jog-supervisor-lock

phase: gh-1671-jog-supervisor-lock
task: MARATHON-GH-1671-JOG-SUPERVISOR-LOCK-TURN
relay-drive-exit: 5
reason: relay-failed-before-gate
gate: not-run
relay-file: marathon-system/gh-1671-jog-supervisor-lock/RELAY.md

turn-log: /Users/noelsaw/flywheel-runD2-clones/exec/relay-system/logs/2026-11-29/codex-turn-MARATHON-GH-1671-JOG-SUPERVISOR-LOCK-TURN-MARATHON-GH-1671-JOG-SUPERVISOR-LOCK-TURN-59559-1795990326634-r2-f391cdd2.log

<details>
<summary>Last 40 lines of failing turn log</summary>

```text
                 print(
                     f"jog: another driver is active in this repo (pid {holder}, lock: {self.lock_label}).\n"
@@ -1807,20 +1824,24 @@
             os.mkdir(self.lock_dir)
 
         try:
-            with open(os.path.join(self.lock_dir, "pid"), "w") as f:
+            with open(self.pid_file, "w") as f:
                 f.write(f"{os.getpid()}\n")
-        except OSError:
+        except BaseException:
             shutil.rmtree(self.lock_dir, ignore_errors=True)
             raise
 
     def release(self):
         if self.acquired:
             try:
-                if os.path.exists(self.lock_dir):
-                    shutil.rmtree(self.lock_dir)
-            except Exception:
+                with self._owner_fence():
+                    with open(self.pid_file, "r") as f:
+                        holder = f.read().strip()
+                    if holder == str(os.getpid()):
+                        shutil.rmtree(self.lock_dir)
+            except (OSError, UnicodeError):
                 pass
-            self.acquired = False
+            finally:
+                self.acquired = False
 
 
 def lint_probe(root, probe_cmd):

ERROR: This content was flagged for possible cybersecurity risk. If this seems wrong, try rephrasing your request. If you’re doing authorized security work that requires more cyber permissive safeguards, apply for Daybreak access via https://platform.openai.com/settings/organization/status-and-access before retrying.
ERROR: This content was flagged for possible cybersecurity risk. If this seems wrong, try rephrasing your request. If you’re doing authorized security work that requires more cyber permissive safeguards, apply for Daybreak access via https://platform.openai.com/settings/organization/status-and-access before retrying.
tokens used
75,687
[trace] rtl_enforce: COMMIT eb231e571 agent=codex
[trace] rtl_enforce: token-handoff branch=release-to-peer peer=agy task=MARATHON-GH-1671-JOG-SUPERVISOR-LOCK-TURN
```
</details>
