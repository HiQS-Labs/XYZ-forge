# RELAY · GH-1932 final QA: review full diff against merge-cleanup contract; no edits; verify acceptance only hands off exact selection, empty queue fail closed, holds and explicit closure consent preserved. Report Approved or concrete findings.
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-15.
-->

NEXT: Producer
STATUS: Open
ROUND: 1 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh-1932-final-qa-review-full-diff-against-merge-cleanup-contract-no-edits-verify-acceptance-only-hands-off-exact-selection-empty-queue-fail-closed-holds-and-explicit-closure-consent-preserved-report-approved-or-concrete-findings): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **gh1932-review.diff** (embedded below — read it here).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-15

### Artifact — gh1932-review.diff
```
diff --git a/PROJECT/1-INBOX/GH-1932-CLEANUP-OFFER.md b/PROJECT/1-INBOX/GH-1932-CLEANUP-OFFER.md
new file mode 100644
index 000000000..2a6e87d14
--- /dev/null
+++ b/PROJECT/1-INBOX/GH-1932-CLEANUP-OFFER.md
@@ -0,0 +1,14 @@
+# GH-1932 — merge-prepare cleanup offer
+
+Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1932
+
+Extend the existing skill after publication with an opt-in full merge-cleanup handoff.
+Preserve surviving issue identity, narrowed exact pins, holds, current-head reviews and explicit
+closure confirmation. No driver change, deployed-copy edit, new tests, merge or clone retirement.
+
+2026-12-15 rating rationale: rated 55/40/50/95; a missing handoff interrupts the requested workflow,
+with no observed data loss. Appeal neutral; skill-only fix is cheap. Recurrence trend unknown;
+current operator report is the evidence, no broader incident count inferred.
+
+Verification: manual scenario review including duplicate survivor, decline, empty/blocked selection,
+head movement and closure confirmation; independent relay QA. Revert the skill diff to roll back.
diff --git a/TESTS-RESULTS/2026-12-15+GH-1932/manual.md b/TESTS-RESULTS/2026-12-15+GH-1932/manual.md
new file mode 100644
index 000000000..1c4ba8dc7
--- /dev/null
+++ b/TESTS-RESULTS/2026-12-15+GH-1932/manual.md
@@ -0,0 +1,11 @@
+# Manual skill contract review
+
+PASS duplicate survivor: True; pre-change control: False
+PASS opt in: True; pre-change control: False
+PASS empty queue: True; pre-change control: False
+PASS issue identity: True; pre-change control: False
+PASS head freshness: True; pre-change control: False
+PASS closure consent: True; pre-change control: False
+PASS full sequence: True; pre-change control: False
+
+Reviewed against merge-cleanup closure, hold, current-head and primary rules. These are prose scenario checks, not executed GitHub merges. No mutation-heavy suites run in the linked checkout.
diff --git a/TESTS-RESULTS/2026-12-15+GH-1932/provenance.jsonl b/TESTS-RESULTS/2026-12-15+GH-1932/provenance.jsonl
new file mode 100644
index 000000000..340e5944d
--- /dev/null
+++ b/TESTS-RESULTS/2026-12-15+GH-1932/provenance.jsonl
@@ -0,0 +1 @@
+{"timestamp": "2026-12-15T18:51:54.506064+00:00", "kind": "manual", "command": "in-memory contract assertions on canonical skill and git show HEAD baseline", "result": "pass", "red_control": "all seven new handoff clauses absent from pre-change skill", "artifact": "TESTS-RESULTS/2026-12-15+GH-1932/manual.md"}
diff --git a/releases.db b/releases.db
index a5ecdbc63..4174abb3d 100644
Binary files a/releases.db and b/releases.db differ
diff --git a/releases.sql b/releases.sql
index 087a5285f..a3991a35d 100644
--- a/releases.sql
+++ b/releases.sql
@@ -1,6 +1,6 @@
 -- releases-app canonical dump (GH-32 grammar: GID-keyed rows, natural keys elsewhere,
 -- no integer PKs/FKs as values; rebuild renumbers deterministically)
--- generation: 3591
+-- generation: 3592
 -- table: schema_migrations
 INSERT INTO schema_migrations(version, applied_at) VALUES('1', '2026-08-19T01:32:22Z');
 INSERT INTO schema_migrations(version, applied_at) VALUES('2', '2026-08-19T18:55:40Z');
@@ -13,7 +13,7 @@ INSERT INTO schema_migrations(version, applied_at) VALUES('8', '2026-09-12T16:07
 INSERT INTO schema_migrations(version, applied_at) VALUES('9', '2026-09-23T01:01:18Z');
 -- table: settings
 INSERT INTO settings(key, value, updated_at) VALUES('enforcement', 'lenient', '2026-09-08T05:45:05Z');
-INSERT INTO settings(key, value, updated_at) VALUES('generation', '3591', '2026-12-15T18:14:59Z');
+INSERT INTO settings(key, value, updated_at) VALUES('generation', '3592', '2026-12-15T18:51:37Z');
 INSERT INTO settings(key, value, updated_at) VALUES('repo_slug', 'XYZ-forge', '2026-09-08T05:45:05Z');
 -- table: repos
 INSERT INTO repos(global_id, slug, updated_at) VALUES('repo-01M0BTBRJ0PZF51EK6PCRJ20FS', 'XYZ-forge', '2026-09-08T05:45:05Z');
@@ -1175,6 +1175,7 @@ INSERT INTO roadmap_items(global_id, repo_gid, gh_number, title, section, positi
 INSERT INTO roadmap_items(global_id, repo_gid, gh_number, title, section, position, status_marker, complexity, risk, effort, doc_path, issue_url, raw_text, first_seen, updated_at, rating_pri, rating_sev, rating_appeal, rating_effort, rating_ovr, status_label) VALUES('rmi-01M9XCTB527PCEWVT87H9S8G88', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '1922', 'GH-1922: Advance from recon to a reviewed PR', 'Completed', '179', '✅', NULL, NULL, NULL, 'PROJECT/3-COMPLETED/GH-1922-ADVANCE-START-TASK.md', 'https://github.com/HiQS-Labs/XYZ-forge/issues/1922', '- **GH-1922 · Advance from recon to a reviewed PR** ✅ **SHIPPED 2026-12-15 (PR #1923)** — [plan](PROJECT/3-COMPLETED/GH-1922-ADVANCE-START-TASK.md) (rated 61/40/50/87)', '2026-12-15T17:43:16Z', '2026-12-15T18:14:20Z', '61', '40', '50', '87', NULL, NULL);
 INSERT INTO roadmap_items(global_id, repo_gid, gh_number, title, section, position, status_marker, complexity, risk, effort, doc_path, issue_url, raw_text, first_seen, updated_at, rating_pri, rating_sev, rating_appeal, rating_effort, rating_ovr, status_label) VALUES('rmi-01M9XCTKJ4NZDMWYGHHMKZR96V', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '1927', 'GH-1927: Surface severe first incidents in Whack-a-Mole', 'Completed', '179', '✅', NULL, NULL, NULL, 'PROJECT/3-COMPLETED/GH-1927-INCIDENT-VISIBILITY.md', 'https://github.com/HiQS-Labs/XYZ-forge/issues/1927', '- **GH-1927 · GH-1927: Surface severe first incidents in Whack-a-Mole** ✅ **SHIPPED 2026-12-15 (PR #1928)** — [GH-1927-INCIDENT-VISIBILITY.md](PROJECT/3-COMPLETED/GH-1927-INCIDENT-VISIBILITY.md) · [#1927](https://github.com/HiQS-Labs/XYZ-forge/issues/1927) (rated 74/72/50/92)', '2026-12-15T17:43:25Z', '2026-12-15T18:14:21Z', '74', '72', '50', '92', NULL, NULL);
 INSERT INTO roadmap_items(global_id, repo_gid, gh_number, title, section, position, status_marker, complexity, risk, effort, doc_path, issue_url, raw_text, first_seen, updated_at, rating_pri, rating_sev, rating_appeal, rating_effort, rating_ovr, status_label) VALUES('rmi-01M9XCTZX68NR28WK4RAYJ607D', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '1929', 'Reversible follow-through in Advance', 'Completed', '179', '✅', NULL, NULL, NULL, 'PROJECT/3-COMPLETED/GH-1929-ADVANCE-INTAKE.md', 'https://github.com/HiQS-Labs/XYZ-forge/issues/1929', '- **GH-1929 · Reversible follow-through in Advance** ✅ **SHIPPED 2026-12-15 (PR #1930)** — [GH-1929-ADVANCE-INTAKE.md](PROJECT/3-COMPLETED/GH-1929-ADVANCE-INTAKE.md) · [#1929](https://github.com/HiQS-Labs/XYZ-forge/issues/1929) (rated 48/34/50/89)', '2026-12-15T17:43:37Z', '2026-12-15T18:14:22Z', '48', '34', '50', '89', NULL, NULL);
+INSERT INTO roadmap_items(global_id, repo_gid, gh_number, title, section, position, status_marker, complexity, risk, effort, doc_path, issue_url, raw_text, first_seen, updated_at, rating_pri, rating_sev, rating_appeal, rating_effort, rating_ovr, status_label) VALUES('rmi-01M9XGQG817Z6694ESSPFZ1HTB', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '1932', 'merge-prepare cleanup offer', 'Queue / parked intake', '179', '🆕', NULL, NULL, NULL, 'PROJECT/1-INBOX/GH-1932-CLEANUP-OFFER.md', 'https://github.com/HiQS-Labs/XYZ-forge/issues/1932', '- **GH-1932 · merge-prepare cleanup offer** 🆕 (rated 55/40/50/95) — [GH-1932-CLEANUP-OFFER.md](PROJECT/1-INBOX/GH-1932-CLEANUP-OFFER.md) · [#1932](https://github.com/HiQS-Labs/XYZ-forge/issues/1932)', '2026-12-15T18:51:37Z', '2026-12-15T18:51:37Z', '55', '40', '50', '95', NULL, NULL);
 -- table: jog_queue
 INSERT INTO jog_queue(global_id, repo_gid, gh_number, position, status, created_at, updated_at, attempt_count, lease_pid, failure_reason) VALUES('jog-01M122D1G6F8AWEKQHKFPCFD37', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '275', '1', 'completed', '2026-08-27T16:56:10Z', '2026-08-27T18:11:04Z', '5', NULL, 'preflight: already-landed');
 INSERT INTO jog_queue(global_id, repo_gid, gh_number, position, status, created_at, updated_at, attempt_count, lease_pid, failure_reason) VALUES('jog-01M122D1WM4Z659A8N591AR0H8', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '269', '1', 'failed', '2026-08-27T16:56:10Z', '2026-08-27T18:39:22Z', '3', NULL, 'drive failed (exit 7)');
@@ -5206,6 +5207,7 @@ INSERT INTO op_receipts(op, target_gid, at, txn_id, session_id, state_digest_bef
 INSERT INTO op_receipts(op, target_gid, at, txn_id, session_id, state_digest_before, state_digest_after) VALUES('work-emit', NULL, '2026-12-15T18:14:59Z', '82df80d68563419d86d24b4e91d566d3', 'default', 'c4ff539dbead21b596a9fdea4334078dd8713ba0be0a861f9ab05a30c33a0e1f', 'c4ff539dbead21b596a9fdea4334078dd8713ba0be0a861f9ab05a30c33a0e1f');
 INSERT INTO op_receipts(op, target_gid, at, txn_id, session_id, state_digest_before, state_digest_after) VALUES('work-emit', NULL, '2026-12-15T18:14:59Z', '5328a8446aa8452eb3fe0c47ca42a698', 'default', 'c4ff539dbead21b596a9fdea4334078dd8713ba0be0a861f9ab05a30c33a0e1f', 'c4ff539dbead21b596a9fdea4334078dd8713ba0be0a861f9ab05a30c33a0e1f');
 INSERT INTO op_receipts(op, target_gid, at, txn_id, session_id, state_digest_before, state_digest_after) VALUES('work-emit', NULL, '2026-12-15T18:14:59Z', 'f59190d68de14ee7b3510bab72e0c5c0', 'default', 'c4ff539dbead21b596a9fdea4334078dd8713ba0be0a861f9ab05a30c33a0e1f', 'c4ff539dbead21b596a9fdea4334078dd8713ba0be0a861f9ab05a30c33a0e1f');
+INSERT INTO op_receipts(op, target_gid, at, txn_id, session_id, state_digest_before, state_digest_after) VALUES('roadmap-pickup', 'rmi-01M9XGQG817Z6694ESSPFZ1HTB', '2026-12-15T18:51:37Z', '9a16539e960847a29fe8e218e4f969c5', 'default', 'c4ff539dbead21b596a9fdea4334078dd8713ba0be0a861f9ab05a30c33a0e1f', 'd969aae3637ce65efac24344882a03030d355789f79321a73d1d3df62101152a');
 -- table: work_events
 INSERT INTO work_events(global_id, repo_gid, gh_number, txn_id, event, payload, at) VALUES('wev-01M2CBC3C2HSWRSBY81TAZHYY0', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '568', 'df2ee890077d486dbe23311c5dd74d82', 'updated', '{"marker": "\u2705", "section": "Completed"}', '2026-09-13T03:01:02Z');
 INSERT INTO work_events(global_id, repo_gid, gh_number, txn_id, event, payload, at) VALUES('wev-01M2CGH1A7Z979TG5DQJHN8DX6', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '591', '6d3d7a7619c247b5a85a039ea98756bd', 'parked', '{"section": "Queue / parked intake"}', '2026-09-13T04:31:07Z');
@@ -7392,3 +7394,4 @@ INSERT INTO work_events(global_id, repo_gid, gh_number, txn_id, event, payload,
 INSERT INTO work_events(global_id, repo_gid, gh_number, txn_id, event, payload, at) VALUES('wev-01M9XEMDP8FS0R8M1XQAEYC2VE', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '1922', '82df80d68563419d86d24b4e91d566d3', 'pr_merged', '{"base": "development", "pr": 1923}', '2026-12-15T18:14:59Z');
 INSERT INTO work_events(global_id, repo_gid, gh_number, txn_id, event, payload, at) VALUES('wev-01M9XEMDS4RR7H32VD0GRYCR8B', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '1927', '5328a8446aa8452eb3fe0c47ca42a698', 'pr_merged', '{"base": "development", "pr": 1928}', '2026-12-15T18:14:59Z');
 INSERT INTO work_events(global_id, repo_gid, gh_number, txn_id, event, payload, at) VALUES('wev-01M9XEMDW108DCSPA7DTBJ8ED9', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '1929', 'f59190d68de14ee7b3510bab72e0c5c0', 'pr_merged', '{"base": "development", "pr": 1930}', '2026-12-15T18:14:59Z');
+INSERT INTO work_events(global_id, repo_gid, gh_number, txn_id, event, payload, at) VALUES('wev-01M9XGQG90Q6H67SBEM2RC3S6Q', 'repo-01M0BTBRJ0PZF51EK6PCRJ20FS', '1932', '9a16539e960847a29fe8e218e4f969c5', 'parked', '{"section": "Queue / parked intake"}', '2026-12-15T18:51:37Z');
diff --git a/skills/2-daily/merge-prepare/SKILL.md b/skills/2-daily/merge-prepare/SKILL.md
index b21329001..f458eda87 100644
--- a/skills/2-daily/merge-prepare/SKILL.md
+++ b/skills/2-daily/merge-prepare/SKILL.md
@@ -8,7 +8,7 @@ description: >-
   the merge-plan label, and closing other open plan issues as superseded after the operator picks the
   active one; it never merges, pushes, creates or retargets branches or PRs, or starts reviews. Trigger on /merge-prepare,
   "prepare the merge plan", "which PRs are ready", "daily merge plan", or "what can we land today".
-  To land the plan, use merge-cleanup.
+  After publication, offer to hand the safe pinned selection to merge-cleanup; landing requires acceptance.
 metadata:
   argument-hint: "(none: uses the repository it runs in)"
 ---
@@ -18,7 +18,8 @@ metadata:
 `merge-prepare` is the planning front door. The facts come from one command,
 `merge_cleanup.py --plan`, which shares its PR discovery, sort, forecast and grouping code with
 [`/merge-cleanup`](../merge-cleanup/SKILL.md). This skill holds only the steps that need judgment.
-Landing a plan is `/merge-cleanup`'s job and is never done here.
+Landing a plan is `/merge-cleanup`'s job: offer that handoff after publishing, and enter it only
+after the operator accepts. Preparing a plan alone never authorizes execution.
 
 ## What the script decides, and what you decide
 
@@ -112,6 +113,36 @@ never a criterion: ledger and changelog edits make every PR conflict.
     unknowns in the sections **below** the markers, using this run's output. Edit a section only when its
     text actually changes, so an unchanged day stays quiet. Never add the `merge-batch` label.
 
+11. **Offer the actual cleanup sequence.** After successful publication and the caller sections above
+    (including a successful `--plan-issue N` rerun after the operator picks a duplicate survivor),
+    name the surviving issue by **repository, number and URL**. Ask: "Run `/merge-cleanup` using
+    merge-plan issue <URL> and this safe selection: `--prs <exact ordered pins>`?" This offers the
+    full skill sequence, not another plan refresh. A decline, no answer or an unattended run leaves
+    the published plan in place and performs no cleanup.
+    - Hand off the exact step 7 selection, its full head SHAs, dependency order, caller-cleared
+      rulings and review evidence, retained holds/ASKs, integration branch and standalone setting.
+      Caller-cleared additions require the operator's explicit selection under step 7; do not
+      silently add them to the printed pins. Never pass the plan issue number as a PR selector or
+      use `--plan-issue` as a landing flag.
+    - **Empty or blocked selection:** say "Nothing can land" and explain the actual reasons
+      (no open PRs, holds, missing current-head reviews/checks, unresolved rulings or dependencies).
+      Name the next decision or evidence needed; do not produce an empty `--prs` command that could
+      fall back to discovering all PRs. Offer to continue `/merge-cleanup` for an explicitly scoped
+      audit/cleanup if useful, explaining that no PR landing is currently eligible.
+    - **On acceptance, enter [`/merge-cleanup`](../merge-cleanup/SKILL.md)** with that issue identity
+      and selection as context. Follow its discipline and full drive loop: resolve the real primary
+      (the disposable plan clone is not automatically the landing primary), verify it, dry-run the
+      exact selection, then perform authorized merges, reconciliation, batch documentation/sweeps,
+      post-merge review and safe teardown within the accepted scope. Preserve holds and Slow Path
+      opt-in rules, required current-head independent review and landing-strategy review. If heads
+      or the integration branch changed, refresh the plan and rulings before proceeding; never
+      silently adopt new pins or widen the selection.
+    - Acceptance of the cleanup offer does **not** confirm issue closures. Read the selected PRs'
+      live `closingIssuesReferences`, present the exact qualified closure set, and obtain explicit
+      operator confirmation for `--closes <confirmed-set|none>` under merge-cleanup's rules. Do not
+      infer it from links, the plan issue identity or acceptance of this offer; do not close the
+      surviving plan issue merely because it was prepared or cleanup was accepted.
+
 ## Stops (closed list)
 
 - The driver has no `--plan`: stop at step 1.
```
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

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

### Reviewer · Round 1

VERDICT: PASS
Basis: Reviewed the entire embedded diff and the full canonical merge-prepare skill against merge-cleanup's handoff, landing and closure contract. No concrete blocking or pre-existing defect found in the touched skill. Approval covers the proposed skill contract, not executed merges or deployment.
swept file: yes

- [Pass] Acceptance is a separate execution boundary; successful duplicate-survivor publication precedes the offer, and decline/no answer/unattended operation performs no cleanup (`skills/2-daily/merge-prepare/SKILL.md:116-121`).
- [Pass] Exact ordered full-SHA pins, caller-cleared selection, retained holds/ASKs and branch/mode context survive the handoff; changed heads/base require refreshed rulings (`skills/2-daily/merge-prepare/SKILL.md:82-105`, `:122-139`). Empty/blocked selection explicitly forbids an empty `--prs` command (`:127-131`).
- [Pass] Full cleanup enters the canonical skill with real-primary verification, dry run, reconciliation, sweeps, post-merge review and scoped safe teardown (`skills/2-daily/merge-prepare/SKILL.md:132-139`; `skills/2-daily/merge-cleanup/SKILL.md:570`). Closure confirmation remains separate and uses live qualified references (`merge-prepare/SKILL.md:140-144`; `merge-cleanup/SKILL.md:336`).
- [Pass] Narrow non-mutating probe: `python3 -B` read the skill, folded its description with `' '.join(x.strip() for x in description.splitlines())`, asserted character/word limits, and checked every added skill line extracted from the embedded diff occurs in the canonical skill. Exit 0; decisive output: `description: 825 characters, 127 words`; `embedded skill diff: all 33 added lines present in canonical skill`. Description limits match `LESSONS-LEARNED.md:309`.
- Verification limits: retained manual evidence explicitly describes prose scenario checks, not GitHub merge execution (`TESTS-RESULTS/2026-12-15+GH-1932/manual.md:11`). No forbidden suite, executable fixture, Git command, external-service mutation or later-gate assumption used. The embedded ledger change is limited to GH-1932 pickup and its generation/receipt/event companions; no source driver or deployed-copy change appears in the diff.

Relay closed (Approved), no further turn needed.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->

### System · relay-drive — 2026-12-15T18:53:13Z
terminal STATUS Approved written by FAILED reviewer turn (codex; shim returned non-zero) — reverted
