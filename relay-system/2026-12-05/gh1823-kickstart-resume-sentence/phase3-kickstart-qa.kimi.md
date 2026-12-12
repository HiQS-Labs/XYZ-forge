**NO FIRSTHAND VERIFICATION CITED** — treat conclusions as conditional (kimi's answer carries an unsupported [Pass]/verified/confirmed-style claim with no quoted span or file:line citation nearby, despite the consult PREAMBLE asking advisors to cite evidence.)

kimi version 2.6.3
• Let me analyze the question. I need to review a documentation edit against actual code in `utils/py/jog_run.py`, specifically the `_jog_resume_locked` function and the `_event is not None` path. Let me read the relevant files.

  Let me start by looking at the SKILL.md change and the jog_run.py code.

• I'll review the doc edit against the actual code. Let me read both the skill file and the relevant code.f0008a478 docs(GH-1823): document the OL-15 resume duplicate-refusal recovery in Kickstart Step 7
f10379fcf Merge pull request #1835 from HiQS-Labs/fix/XYZ-forge-gh1826-exit4-footer-2026-12-05
b015216c9 docs(GH-1826): exit-4 footer checks coverage before re-sweeping or re-recording
72a429d6e Merge pull request #1832 from HiQS-Labs/fix/XYZ-forge-gh1825-unpinned-match-2026-12-05
0b65b9944 fix(GH-1825): an unpinned patch-id match is UNKNOWN, not a confirmed rebase
 skills/1-hourly/kickstart/SKILL.md | 1 +
 1 file changed, 1 insertion(+)


• Now let me look at the code in `utils/py/jog_run.py`, specifically `_jog_resume_locked` and the `_event is not None` path.

• Now let me examine the code in `utils/py/jog_run.py`.

• Let me read further to see what happens after the accepted event path — the reconciliation part (post line 999) and where the function returns. Also I need to see the failure modes after admission.

• Let me read the rest of `_jog_resume_locked` to see the reconciliation path after admission.

• Now I have the full `_jog_resume_locked` function. Let me analyze the claims in the sentence:

  The added sentence (line 876 of SKILL.md):
  "If reconciliation after an admitted event fails, the event is still saved as accepted before reconciliation runs, so replaying it is refused as `duplicate_event` (exit `3`), and the recovery is the unchanged bare `releases jog resume <GH>`, which reconciles durable state and spends no build turn."

  Claims to verify:

  **Claim 1: "the event is still saved as accepted before reconciliation runs"**

  Code: In `_jog_resume_locked`, lines 926-934:
  ```python
  resume_events.append({
      "event_id": event_id,
      "head_sha": head_sha,
      "live_head_sha": live_head_sha,
      "decision": "accepted",
      "reason": "admitted",
      "recorded_at": recorded_at,
  })
  _jog_save_resume_events(root, gid, events_doc)
  print(f"jog: resume GH-{gh_num} admitted event {event_id} at {head_sha[:12]}")
  ```

  This happens BEFORE line 942 onward where reconciliation begins (`executions = state.get("executions") or []`). So yes — the accepted event is appended and saved to resume-events.json at lines 926-934, before reconciliation runs (line 942+). CONFIRMED.

  But wait — one nuance: between the duplicate check (line 900-906) and the save (line 934), there's a check at line 922-924:
  ```python
  _, state_path = _jog_state_paths(root, gid)
  if os.path.lexists(state_path) and not os.path.isfile(state_path):
      raise ContractError(f"invalid execution state at {state_path}; preserve it before recovery")
  state = jog_load_state(root, gid)
  ```

  So the save happens after the state path validity check and `jog_load_state`. If `jog_load_state` raises (ContractError for invalid state?), the event is NOT saved. Hmm, but the claim is about "reconciliation fails" — does the state load count as part of reconciliation? The claim says "saved as accepted before reconciliation runs". The save at line 934 is before the reconciliation code (line 942+). But note: `state = jog_load_state(root, gid)` happens at line 925 BEFORE the save. So if the state file is corrupt and `jog_load_state` raises ContractError, the event is NOT saved as accepted — the whole thing raises. Is that a failure mode the sentence misdescribes?

  Let me think about what "reconciliation fails" means. After admission:
  - Line 942-947: no executions → early return 0 with a message (not really a "failure", exit 0). The event IS saved. Replaying the same event would be refused as duplicate_event. OK.
  - Lines 950-960: gate_retries with invalid result → "resume held" park, return 1. Event saved. Replaying refused. OK.
  - Lines 963-999: re-projection path → could raise ContractError from `_jog_result_identity` (line 964), `load_marathon_invocation` (970), `publish_jog_receipt` (972), `_git` (975)... These exceptions would propagate out of `jog_resume` — after the event was saved. So replay is refused as duplicate_event. The sentence's claim holds here.
  - Lines 1000-1019: dispatched with no valid result → park, return 1.
  - Line 1020-1022: nothing to reconcile, return 0.

  Also note in the event-admission branch, before the save: `jog_load_state` at line 925 — let me check whether jog_load_state can raise. Let me check.

  Also the `no-marathon-execution-state early return` (lines 943-947): the sentence says "the recovery is the unchanged bare `releases jog resume <GH>`". But in the no-execution-state case, the bare resume would print "has no marathon execution state — run `releases jog run ...` or `jog retry-build` to dispatch" and return 0. So for that failure mode, the bare resume doesn't really recover anything — it just reports there's nothing to reconcile. Is that a problem for the sentence? The sentence says the bare resume "reconciles durable state and spends no build turn" — which is accurate as a description of what bare resume does (it's the reconciliation-only path). It doesn't claim bare resume fixes every failure mode. The sentence's logic: after admission + failed reconciliation, replay is refused as duplicate, so recovery = bare resume (which reconciles without needing a fresh event). That's accurate for the modes where reconciliation has something to do.

  **Claim 2: "replaying it is refused as `duplicate_event` (exit `3`)"**

  Code lines 900-906: the duplicate check requires `e.get("decision") == "accepted"` AND `e.get("head_sha") == head_sha` AND `e.get("event_id") == event_id`. So a replay of the SAME head_sha + event_id → refusal_reason = "duplicate_event" → return 3 (line 921). CONFIRMED.

  But note: the duplicate check only matches if the same head_sha AND same event_id. If the replay has the same event_id but a DIFFERENT head_sha... hmm, head_sha != live_head_sha check comes first (line 898). Actually the replay scenario: same head_sha, same live_head_sha, same event_id. First, stale check: head_sha == live_head_sha (assuming not stale) → pass. Then duplicate check matches → duplicate_event, exit 3. CONFIRMED.

  Edge: what if the first event was admitted when head==live, and the replay has same event_id but head_sha now != live_head_sha? Then refusal_reason = "stale_head", not duplicate_event, still exit 3. The sentence says "replaying it is refused as duplicate_event" — replaying "it" means the identical event (same head_sha + event_id), so the stale check would pass identically (live_head_sha is supplied by the caller as a flag, not fetched live... wait, is it?).

  Hmm, interesting — `--live-head-sha` is a caller-supplied flag, not fetched live by jog_resume itself. The caller (per the neighboring bullet at line 875) observes the live PR head independently via `gh pr view` and passes it. So "replaying it" with the same flags → same stale check outcome → duplicate_event. CONFIRMED for a true replay.

  **Claim 3: "the recovery is the unchanged bare `releases jog resume <GH>`, which reconciles durable state and spends no build turn"**

  Code: `jog_resume` docstring (lines 856-863): "`jog resume <GH>` — reconcile existing durable state; spends no build turn." CONFIRMED — "spends no build turn" matches the docstring verbatim, and "reconciles durable state" matches "reconcile existing durable state".

  "unchanged bare" — meaning the bare invocation without event flags (`_parse_resume_event_args` returns None when all three flags absent, lines 790-791), which goes to the `else` branch at line 936. CONFIRMED — no new command, no flags needed.

  Does the bare resume path avoid the duplicate check? Yes — the `else` branch (line 936-941) resolves gid from the ledger and loads state, never touching resume-events.json. So the bare resume reconciles regardless of the duplicate-event refusal. CONFIRMED.

  Also "spends no build turn" — bare resume never fires Marathon: docstring line 861-862: "Resume never fires Marathon on its own — a new fire is always the explicit retry-build decision." CONFIRMED.

  **Claim 4 (question 2 in the consult): "Does 'reconciliation fails' match the code's actual failure modes after admission?"**

  Failure modes after admission (after line 934 save):
  1. No executions → return 0 (line 947) with message — not a failure per se, exit 0. Event saved. But is bare resume "the recovery" here? Bare resume would print the same message. The recovery here is actually `jog run` or `retry-build`, not bare resume. Hmm. The sentence's scope is "if reconciliation after an admitted event fails" — the no-execution-state case isn't exactly a reconciliation failure; it's a nothing-to-reconcile report with exit 0. So arguably out of scope of the sentence.
  2. Resume-held park (gate retry invalid result) → return 1, row parked. Bare resume after this? The row is parked — is parked eligible for bare resume? Bare resume path: `jog_resolve_ledger_gid` — need to check if it requires active status. Let me check. Actually for the bare resume, there's no eligibility check on status visible in the code I read — `jog_resolve_ledger_gid(root, gh_num)` then `jog_load_state`. Let me verify jog_resolve_ledger_gid.
  3. Re-projection raising ContractError (e.g. `_jog_result_identity` failure at line 964, invocation load failure at 970, publish failure at 972) → exception propagates → non-zero exit (ContractError presumably caught at CLI top level with some exit code). Event saved. Bare resume replay: would hit the same reconciliation path and could fail again the same way — but the sentence doesn't claim bare resume succeeds, only that it's "the recovery" (i.e., the sanctioned way to retry reconciliation without a new event). Accurate enough: the point is the refused duplicate doesn't lock you out of reconciliation.
  4. Dispatched with no valid result → park, return 1.
  5. Nothing to reconcile → return 0.

  One subtlety: in the failure modes that PARK the row (resume-held at line 958, dispatched-no-receipt at line 1012), the row becomes "parked". For the EVENT-admission path, parked is still in `_RESUME_ELIGIBLE_STATUSES` (line 780: pending, running, parked). For bare resume, `jog_resolve_ledger_gid` — need to check it resolves parked rows. Let me check that function.

  Also: is there a scenario where the event is saved as accepted but then the reconciliation SUCCEEDS? Yes — then replay refused as duplicate is fine and expected. The sentence only speaks to the failure case.

  Another subtlety: the sentence says "the event is still saved as accepted before reconciliation runs". Strictly, the save (line 934) happens before reconciliation code (line 942+), but AFTER `jog_load_state` (line 925) and the state-path validity check (923-924). If `jog_load_state` raises ContractError (corrupt state file), the event is NOT saved, and the command fails before reconciliation. In that scenario, replaying would NOT be refused as duplicate (nothing was saved). Is that within "reconciliation fails"? The state load is arguably part of reconciliation prep, not reconciliation itself. This is a nuance — the sentence's claim "saved before reconciliation runs" is literally true of the code ordering (save at 934 precedes reconciliation at 942+), but a failure in `jog_load_state` (line 925) occurs after admission decision but before the save. Hmm — actually wait, the admission decision (print at 935) also comes after. So if jog_load_state raises, the event is never admitted. The sentence's antecedent is "an admitted event" — and admission (the save + print) only completes at lines 926-935. So "reconciliation after an admitted event" correctly scopes to post-line-935 failures. The jog_load_state raise happens BEFORE admission completes, so it's outside the sentence's scope. Good — the sentence is precisely scoped.

  Let me check jog_load_state to be sure it can raise before the save... Actually it doesn't matter much for the verdict: the sentence's antecedent "an admitted event" means the save already happened. Fine.

  Now the exceptions during reconciliation (post-save): ContractError from _jog_result_identity etc. — these propagate up through jog_resume, past the finally (lock release), to the CLI handler. The event remains saved. Replay → duplicate_event, exit 3. Bare resume → reconciles. Sentence accurate.

  **Question 3: Authority**

  Does the sentence grant/imply/instruct new capability? It documents: (a) a refusal behavior (duplicate_event, exit 3), (b) a recovery via an EXISTING command (`releases jog resume <GH>` bare, which is the documented default reconciliation path). "unchanged bare" explicitly signals no new command. It doesn't instruct a bypass of the duplicate refusal — the refusal stands; the recovery is the sanctioned no-event path. No new dispatch. The neighbor bullet (line 875) already documents the event-admission flags and exit 3. The new sentence only adds the post-admission failure semantics. PASS on authority.

  One check: does bare `jog resume` require any eligibility that a parked row fails? If reconciliation parked the row, can bare resume still run on a parked row? Let me check `jog_resolve_ledger_gid`.

  **Question 4: Placement/style**

  The sentence is a new bullet at line 876, directly after the PR-check-watch bullet (875) that documents the event-admission invocation. Step 7 — let me confirm the section heading. The grep showed line 878 is "### Step 8. Resume under the original deadline", so line 875-876 are the tail of Step 7. Let me look at Step 7's heading and the surrounding bullets for style consistency. The neighbor bullet is a long single-sentence bullet with inline code and exit-code semantics; the new bullet matches that style (single sentence, backticks, exit code). Placement directly after the bullet that introduces `--event-id` and exit 3 is correct — it elaborates the post-admission semantics of that same mechanism.

  Let me verify a few things:
  1. `jog_resolve_ledger_gid` — does it work for parked rows?
  2. The Step 7 heading.
  3. Whether there's a `releases jog resume` CLI mapping (the command name used in docs vs actual CLI).
  4. Check the exit code for ContractError at CLI level (not strictly needed).
  5. Check `_jog_state_paths` and whether resume-events.json path matches `<root>/.tick/jog/<gid>/resume-events.json` — confirmed at lines 808-811.

  Also check: does anything else call `_jog_resume_locked` with `_event` (line 3338 calls it without _event — supervised recovery). Fine.

  Let me also double check the claim in question 1: "confirm the accepted event is appended and saved to .tick/jog/<gid>/resume-events.json BEFORE reconciliation runs". Lines 926-934 (append + save) precede line 942 (reconciliation start). CONFIRMED. One caveat: `jog_load_state` at line 925 runs before the save — but that's load, not reconciliation. And the state-path check at 923-924. These are pre-admission guards.

  Wait, actually there's an ordering subtlety worth noting: the duplicate check happens BEFORE the state load. If state load fails, event not saved — fine, as discussed.

  Also: is the save atomic? `_jog_save_resume_events` uses tmp + os.replace (lines 840-846) under the supervisor lock (jog_resume acquires it at 866-867). Good.

  Let me check `jog_resolve_ledger_gid` and the Step 7 heading, and the CLI exit code mapping for ContractError (to confirm exit 3 claim is from the return 3, and that return 3 from _jog_resume_locked propagates as process exit 3).

• I have the core function. Now let me verify the supporting details: `jog_resolve_ledger_gid` (does bare resume work on a parked row?), the CLI exit-code path, and the Step 7 context in the SKILL file.

• `jog_resolve_ledger_gid` doesn't filter by status — it resolves the gid from the queue row or scans ledgers. So bare resume works on a parked row (no status eligibility gate in the bare path). Good.

  Now, where is `jog_resume` invoked from the CLI? Let me search in the releases app or wherever the CLI dispatch lives.Interesting placement note: the PR-check-watch sentence at line 875 is a *continuation of the "Bounded native waits" bullet* (lines 868-875), not its own bullet. The new sentence at line 876 IS its own bullet (starts with `- `). So the claim in the consult question — "one bullet added... directly after the existing PR-check-watch bullet" — is slightly off: the PR-check-watch text is the tail of the "Bounded native waits" bullet, and the new line 876 is a new top-level bullet immediately after that bullet. That's fine placement-wise (directly after the bullet containing the PR-check-watch sentence), but the new bullet's style differs from the neighboring top-level bullets: Step 7's bullets are bold-labeled ("**Subscription routes.**", "**Observer ownership and delegation.**", "**Bounded native waits.**"), while the new bullet at 876 is an unlabeled plain sentence. That's a minor style inconsistency — a [Nit].

  Also: is the new sentence a sub-point of bounded waits? The event-admission semantics only arise from the PR/check watch wake path described in the Bounded-native-waits bullet. As a standalone unlabeled bullet, it reads as a general Step 7 statement. Acceptable, but arguably it belongs as a continuation of the bounded-waits bullet (like line 875 is) or with a bold label. Nit-level.

  Now the CLI dispatch: `cmd_jog_resume` at releases_app.py:5256. Let me look at that and `_jog_verb_dispatch` to confirm exit code propagation (return 3 → process exit 3) and that the flags --head-sha/--live-head-sha/--event-id are wired. Also check ContractError handling exit code.

• Placement detail noted: line 875 is the tail of the "Bounded native waits" bullet, and the new line 876 is a standalone unlabeled bullet. Let me confirm the CLI exit-code propagation in `releases_app.py`.

• CLI dispatch confirmed: `sys.exit(result)` — the `return 3` from `_jog_resume_locked` becomes process exit 3. ContractError → exit 2.

  Now let me double-check one accuracy nuance for claim 2 of the question: "Does 'reconciliation fails' match the code's actual failure modes after admission?"

  Post-admission (post-save at line 934) failure modes:
  1. **No marathon execution state** (lines 942-947): prints message, `return 0` — exit 0, not a failure. Event saved. The sentence's antecedent "if reconciliation... fails" doesn't cover this (it's not a failure, exit 0). But note: the early-return path is the one the question explicitly asks about. The sentence doesn't misdescribe it — it's just out of the sentence's scope. And bare resume in that state prints the same guidance (run/retry-build). So no false claim.
  2. **Resume-held park** (lines 950-960): gate_retries latest invalid → parked, return 1. Event saved. Replay → duplicate_event exit 3. Bare resume → reconciles (the row is parked; bare resume has no status eligibility gate — `jog_resolve_ledger_gid` resolves via queue row or ledger scan regardless of status; confirmed lines 285-300). Accurate.
  3. **Re-projection exceptions** (lines 963-999): `_jog_result_identity` (line 964), `load_marathon_invocation` (970), `publish_jog_receipt` (972), `_git` (975) can raise ContractError → propagates → CLI exit 2. Event saved. Replay refused duplicate. Bare resume retries reconciliation. Accurate.
  4. **Dispatched, no valid result** (lines 1000-1019): parked, return 1. Accurate.
  5. **Nothing to reconcile** (lines 1020-1022): return 0.

  So "reconciliation fails" is a fair umbrella for modes 2-4 (return 1 / exception). The sentence's mechanism claim — save-before-reconcile (926-934 before 942+) and duplicate-refusal-on-replay (900-906, return 3 at 921) — is exactly what the code does.

  One more nuance: the duplicate check requires the SAME head_sha AND event_id with decision "accepted". A replay with the same event_id but a different head_sha would NOT be duplicate_event — it would either be stale_head (if head != live) or accepted again (if head == live but different from the first). But "replaying it" naturally means the identical event tuple. Fine.

  Another nuance worth checking for overstatement: the sentence says "the recovery is the unchanged bare `releases jog resume <GH>`". In failure mode 2/4, the row is PARKED. Bare resume reconciles, but does it UNPARK? In mode 2 (resume-held), the row was just parked by this very resume; a bare resume would hit the same gate_retries check (line 950) and re-park with the same reason — deterministic. In mode 4 (dispatched, no receipt), bare resume re-parks. So bare resume doesn't always "recover" in the sense of fixing; it re-runs reconciliation safely without a new event and without a build turn. The sentence says "the recovery is the unchanged bare `releases jog resume <GH>`, which reconciles durable state and spends no build turn" — the relative clause precisely defines what "recovery" means here (reconcile durable state, no build turn), not "fixes the park". The actual fixes (retry-build etc.) remain separate explicit decisions. I'd call this accurate, maybe borderline on the word "recovery" for the parked modes — but the clause right after defines it, so it doesn't overstate. Could flag as a nit at most. Actually — hmm, let me think about whether "the recovery is the bare resume" could mislead an operator into thinking bare resume will unpark a resume-held row. In the resume-held case (invalid gate-retry result), bare resume will hold again deterministically. The sentence's point is narrower and correct: you don't need (and can't use) a replayed event to re-run reconciliation; the bare command is the way. I judge it accurate; the neighbor bullet already says "take no action" on exit 3, and this sentence covers the "reconciliation itself failed" case. Fine.

  Also check claim: "saved as accepted before reconciliation runs" — save at line 934, reconciliation begins line 942. CONFIRMED. Note the print "admitted" at 935 also before. And the atomic write under the supervisor lock (835-852, lock acquired 866-867). Good.

  One more check for the authority question: does the sentence instruct anything beyond documenting? "the recovery is the unchanged bare `releases jog resume <GH>`" — it names an existing command with no new flags. "unchanged" explicitly disclaims novelty. It doesn't tell the operator to bypass the duplicate refusal; the refusal stands and the recovery path is the sanctioned no-event reconciliation. It doesn't grant dispatch authority — bare resume never fires a build (docstring 861-862: "Resume never fires Marathon on its own — a new fire is always the explicit retry-build decision"). PASS.

  Also verify the sentence's exit-code claim in context of the neighbor: neighbor says exit 3 = "stale or duplicate event refused". New sentence says replay refused as duplicate_event (exit 3). Consistent.

  Style check: Step 7 bullets are bold-labeled; the new bullet is unlabeled and is a continuation-style sentence like line 875's tail (which is unlabeled continuation of the Bounded-native-waits bullet). The new sentence logically belongs to the bounded-waits/watch topic (event admission only happens via that wake path). As a separate top-level unlabeled bullet it slightly breaks the bold-label pattern of Step 7's bullets. Options: make it a continuation of the bounded-waits bullet (indent, like 875) or give it a bold label. [Nit].

  Also one factual framing nit: the consult prompt says "one bullet added... directly after the existing PR-check-watch bullet" — line 875 isn't itself a bullet; it's the tail of the Bounded-native-waits bullet. The new line IS a bullet. Placement is still directly after the watch guidance. Immaterial.

  Now, is there anything WRONG (Blocker/Should)? Let me stress-test the strongest candidate claims:

  (a) "the event is still saved as accepted before reconciliation runs" — TRUE per lines 926-934 vs 942+. One caveat: `jog_load_state` at line 925 runs BEFORE the save; if the state file is corrupt, `jog_load_state` raises ContractError → exit 2 → event NOT saved, and no admission print. But that's pre-admission (the sentence's antecedent is "an admitted event"), so the sentence doesn't cover it and doesn't misdescribe it. Also line 923-924 check. Both are admission-time guards, not reconciliation. OK.

  Wait — actually, let me double-check `jog_load_state` behavior. If it raises on missing file, then for a fresh row with no state... line 812-813 of the load-events shows missing events file → empty doc. For state: `jog_load_state(root, gid)` — in the bare path line 941 it's called too, and line 942-947 handles `state.get("executions") or []` being empty, so jog_load_state must return {} or similar for missing state rather than raising. Let me quickly verify to be thorough — if jog_load_state raised on missing state, the no-execution-state early return would be dead code. It presumably returns {} when missing. Fine.

  (b) "replaying it is refused as duplicate_event (exit 3)" — TRUE per lines 900-906, 907-921, and CLI sys.exit(result) at releases_app.py:5252. The refusal is also recorded (decision "refused") and persisted. TRUE.

  (c) "the recovery is the unchanged bare releases jog resume <GH>" — the bare form exists (no flags → `_parse_resume_event_args` returns None, lines 790-791), skips the entire event branch, reconciles via lines 936-1022. "Unchanged" — no new command introduced; the doc sentence introduces nothing. TRUE.

  (d) "reconciles durable state and spends no build turn" — docstring lines 856, 861-862 verbatim support. TRUE.

  So no Blockers, no Shoulds on accuracy. Two nits at most:
  1. Style: Step 7's bullets carry bold labels; the new bullet is unlabeled. Could be a continuation of the bounded-waits bullet (whose tail at line 875 it elaborates) or carry a label.
  2. Borderline wording: "the recovery is the unchanged bare resume" — in the two park modes (jog_run.py:958, 1012) bare resume deterministically re-parks rather than advancing; the sentence's own clause ("reconciles durable state and spends no build turn") defines the limited sense, so it doesn't overstate, but an operator in the resume-held state should expect the hold to re-assert. This is at most a nit; arguably fine as-is.

  Also worth a [Pass] note on authority: documents refusal + existing recovery only; no new capability, no bypass, no dispatch. And a [Pass] on placement relative to the mechanism it describes.

  One more consideration: the question asks "confirm a replay of the same head_sha + event_id is refused as duplicate_event with exit 3". Precisely: the check at lines 900-906 requires a prior ACCEPTED entry with same head_sha and event_id. Note it does NOT require same live_head_sha. So a replay with same head+event but a different live sha: first stale check head==live must pass... if the caller passes head==live (same head as before, live moved? then head != live → stale_head). If caller passes the original stale live value, head==live passes, duplicate check matches → duplicate_event. Either way exit 3. The sentence's claim holds.

  Edge: what if between the failed reconciliation and the replay, the row's status changed to something not in _RESUME_ELIGIBLE_STATUSES (e.g. completed or dropped)? Then the event-admission path raises ContractError at 889-892 → exit 2, not duplicate_event/3. But that's not "replaying it" in any meaningful sense — the row is no longer active. Not a misdescription. Also note the park modes leave the row "parked", which IS in _RESUME_ELIGIBLE_STATUSES (line 780), so the replay-refusal claim holds exactly in the failure modes the sentence addresses. Good — that's actually a nice consistency point worth citing: parked ∈ eligible statuses (line 780), so after a resume-held park the replay really does reach the duplicate check and exit 3.

  Also verify: `_RESUME_ELIGIBLE_STATUSES = ("pending", "running", "parked")` at line 780 — yes.

  And the ledger dirtying: bare resume "can also re-project a saved result or park the row, which dirties the ledger" (SKILL.md:904) — consistent with the new sentence; no contradiction. The new sentence doesn't claim bare resume is side-effect-free; it says it reconciles durable state and spends no build turn. Consistent with step 8's description at line 904.

  I think the verdict is SHIP, with two nits. Let me also double check the diff itself to make sure only that one line was added.

• All claims verified. Let me confirm the exact diff of the candidate commit to close the review.diff --git a/skills/1-hourly/kickstart/SKILL.md b/skills/1-hourly/kickstart/SKILL.md
index 062ad9ab7..50c3230e4 100644
--- a/skills/1-hourly/kickstart/SKILL.md
+++ b/skills/1-hourly/kickstart/SKILL.md
@@ -873,6 +873,7 @@ or finishes a matching active reservation when the clone's current head is alrea
   with a completion notification that survives the limit. A timer alone cannot establish completion.
   If the host lacks that capability, halt under Transition 3 (Shared Unsafe Stop).
   When a PR/check watch wakes the owner, filter third-party bot checks (e.g. CodeRabbit or Blacksmith) to the watched GitHub Actions check, observe the live PR head independently (e.g. `gh pr view <pr> --json headRefOid`), and call `releases jog resume <GH> --head-sha <event-sha> --live-head-sha <live-sha> --event-id check_run:<id>` (exit `3` means stale or duplicate event refused — take no action and keep holds/deadlines intact).
+- If reconciliation after an admitted event fails, the event is still saved as accepted before reconciliation runs, so replaying it is refused as `duplicate_event` (exit `3`), and the recovery is the unchanged bare `releases jog resume <GH>`, which reconciles durable state and spends no build turn.
 
 ### Step 8. Resume under the original deadline
 


• The diff is exactly one added bullet. All verification done. Let me compose the review.

  Summary of verification:

  1. **Save-before-reconcile**: `_jog_resume_locked`, event branch: accepted entry appended at utils/py/jog_run.py:926-933, persisted via `_jog_save_resume_events` at :934 (atomic tmp+replace, :835-852, under supervisor lock acquired at :866-867). Reconciliation begins at :942 (`executions = state.get("executions")...`). CONFIRMED.

  2. **Replay → duplicate_event, exit 3**: duplicate scan at :900-906 (decision=="accepted" ∧ same head_sha ∧ same event_id) → refusal_reason="duplicate_event" → refusal recorded and saved (:907-916) → `return 3` (:921) → `sys.exit(result)` at releases_app.py:5252. CONFIRMED. Also: parked rows remain eligible (`_RESUME_ELIGIBLE_STATUSES` includes "parked", :780), so in the post-failure park modes the replay genuinely reaches this check.

  3. **Bare resume reconciles, no build turn**: no flags → `_parse_resume_event_args` returns None (:790-791) → else branch :936-941 → same reconciliation body :942-1022; docstring :856-862 "reconcile existing durable state; spends no build turn... Resume never fires Marathon on its own". CONFIRMED. Bare path has no status eligibility gate (`jog_resolve_ledger_gid`, :285-300), so it runs on parked rows too.

  4. **Failure modes after admission**: 
     - no executions → exit 0 report (:942-947) — not a failure, outside the sentence's antecedent, not misdescribed;
     - resume-held park → parked, return 1 (:956-960);
     - dispatched-without-valid-receipt park → return 1 (:1000-1019);
     - exceptions in re-projection (:963-999: `_jog_result_identity` :964, `load_marathon_invocation` :970, `publish_jog_receipt` :972) → ContractError → CLI exit 2 (releases_app.py:5249-5251).
     In all post-save modes the event persists and replay is refused. "Reconciliation fails" fairly covers these. CONFIRMED accurate.

  5. **Authority**: documents refusal semantics + existing recovery command; "unchanged bare" explicitly disclaims novelty; no new flags/commands/bypass/dispatch; bare resume cannot fire a build (:861-862). PASS.

  6. **Placement/style**: diff is exactly one bullet at SKILL.md:876, directly after the PR-check-watch guidance (:875, which is the tail of the "Bounded native waits" bullet :868-875). Style nit: Step 7's bullets carry bold labels ("**Subscription routes.**" :861, "**Observer ownership and delegation.**" :865, "**Bounded native waits.**" :868); the new bullet is unlabeled. Could be an indented continuation of the bounded-waits bullet or carry a label. Nit only.

  Second nit (borderline): in the two park modes (:958, :1012) the bare resume deterministically re-parks rather than advancing; the sentence's own trailing clause ("reconciles durable state and spends no build turn") defines "recovery" in the limited correct sense, so it doesn't overstate — but I can mention it as a nit or fold into pass. I'll mention briefly.

  Verdict: SHIP.

• ## (1) ANSWER

  **Ship.** Every load-bearing claim in the sentence is confirmed by the code: the accepted event is persisted before reconciliation, a replay is refused as `duplicate_event` with exit 3, and the bare `releases jog resume <GH>` is the pre-existing, no-build-turn reconciliation path. The sentence documents refusal/recovery semantics only and grants no new authority.

  ## (2) FINDINGS

  **[Pass] Save-before-reconcile ordering.** In `_jog_resume_locked`'s event branch, the accepted entry is appended at `utils/py/jog_run.py:926-933` and persisted at `:934` via `_jog_save_resume_events` (atomic tmp+`os.replace`, `:835-852`), all under the supervisor lock acquired at `:866-867`. Reconciliation does not begin until `:942` (`executions = state.get("executions") or []`). The only code between admission decision and save is pre-admission guarding (`:922-925`), so "saved as accepted before reconciliation runs" is literally correct.

  **[Pass] Replay refused as `duplicate_event`, exit 3.** The duplicate scan at `:900-906` matches a prior `accepted` entry on same `head_sha` + `event_id`; refusal is itself recorded and saved (`:907-916`), then `return 3` (`:921`), propagated by `sys.exit(result)` at `utils/py/releases_app.py:5252`. Notably, the failure modes that park the row still leave it event-eligible — `_RESUME_ELIGIBLE_STATUSES` includes `"parked"` (`:780`) — so the replay genuinely reaches this check rather than the `:889` eligibility error.

  **[Pass] Bare resume semantics.** With no event flags, `_parse_resume_event_args` returns `None` (`:790-791`) and the `else` branch (`:936-941`) runs the identical reconciliation body (`:942-1022`) with no status gate (`jog_resolve_ledger_gid`, `:285-300`), so it works on a parked row. "Reconciles durable state and spends no build turn" matches the docstring near-verbatim (`:856`, `:861-862`: "Resume never fires Marathon on its own").

  **[Pass] "Reconciliation fails" coverage.** Post-admission failure modes: resume-held park (`:956-960`, return 1), dispatched-without-valid-receipt park (`:1000-1019`, return 1), and re-projection exceptions (`:964`, `:970`, `:972` → ContractError → CLI exit 2 at `releases_app.py:5249-5251`). In all of them the event persists and replay is refused — the sentence's mechanism holds. The no-execution-state early return (`:942-947`) exits 0 and is not a "failure," so it sits outside the sentence's antecedent without being misdescribed.

  **[Pass] Authority.** The sentence names no new command, flag, bypass, or dispatch; "unchanged bare" explicitly disclaims novelty, the duplicate refusal stands un-bypassed, and the recovery verb is incapable of firing a build (`:861-862`). It documents refusal and recovery semantics only.

  **[Nit] Bullet style.** Step 7's bullets carry bold labels (`**Subscription routes.**` SKILL.md:861, `**Observer ownership and delegation.**` :865, `**Bounded native waits.**` :868); the new bullet (:876) is unlabeled. Since it elaborates the watch wake path whose guidance ends at :875 (itself the tail of the bounded-waits bullet), it could either be an indented continuation of that bullet or carry a bold label. Cosmetic only.

  **[Nit] "Recovery" in the park modes.** Where reconciliation parked the row (`:958`, `:1012`), the bare resume deterministically re-parks rather than advances; the sentence's own trailing clause ("reconciles durable state and spends no build turn") defines recovery in exactly that limited sense, so it does not overstate — an operator in the resume-held state should just expect the hold to re-assert.

  ## (3) RECOMMENDATION

  Ship as-is; optionally fold the sentence into the bounded-waits bullet as a continuation (or add a bold label) to match Step 7's bullet style.

To resume this session: kimi -r session_60555b21-c18b-4850-886e-8be7271d6bbe
