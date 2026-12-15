# RELAY · GH-1910 final QA: pre-push refresh before full-gate fallback
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-12.
-->

NEXT: Producer
STATUS: Escalated
ROUND: 2 / 2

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
6. **Manual relay: commit only the relay file** (`relay(gh1910-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `githooks/pre-push`, `test/gh544-pre-push-gate.sh`
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-12
- Definition of Done: the change is safe to land: no push ever gets a weaker gate than its true diff (the GH-487 rule), and the issue's three acceptance items hold.

This is the single final review. The operator overrode the escalated plan review on 2026-12-12 (see `relay-system/2026-12-12/gh1910-plan-qa.md`, last block). Report only defects that make the change unsafe or wrong ([Blocker]) and at most three [Should]. Do not reopen plan-level choices the plan review settled. Do not ask for new test files (GH-831).

Read:
- diff: `git diff 2a7548c2e998..HEAD -- githooks/pre-push test/gh544-pre-push-gate.sh`
- plan: `PROJECT/2-WORKING/GH-1910-PREPUSH-FETCH-STALE-REF.md`
- evidence: `TESTS-RESULTS/2026-12-12+GH-1910/README.md` (suite 115/115; red control 10 fail on the old hook; two race probes)

Operational envelope: a local git pre-push hook on a developer Mac; its threat model is "never a weaker gate than the true diff".

Questions:
1. Is there any input where the new code routes a push narrower than the unchanged hook would on fully fresh evidence (i.e. where the refresh under-reports the diff)?
2. Does any failure inside `refresh_integration_ref` or the post-refresh base selection fall through to `main` or to a narrow route?
3. Are the fetch's side effects limited to the one tracking ref (no FETCH_HEAD, prune, tags, submodules, refmap)?
4. Does each new suite case assert the decision it names (not only the shared stub output)?

Cite `file:line`. Set `STATUS: Approved` if there is no [Blocker].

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
Basis: The refresh pins the advertised SHA, but the suite can escape its fixtures and the existing hook can gate an incomplete diff. I read both complete seeded files and compared the indexed baseline resolver. The no-Git rule precluded an exact revision diff. The 115/115 and race results are Producer evidence (TESTS-RESULTS/2026-12-12+GH-1910/README.md:8–11,19–26), not a reviewer rerun.

- [Blocker] A failed fixture allocation can push the caller's repository.
  Observed input: test/gh544-pre-push-gate.sh:41–52 documents the empty-path failure. At :68–69 the guard exits inside command substitution. At :403–407 and :460–464 only the bare path is checked. If the repo allocation fails and the bare allocation succeeds, the suite reaches `git -C "" ...`, including push to origin. The same pattern predates this change at :322–327. Shell-only probe `bash -uc 'r="$(exit 2)"; echo "status=$? path=<$r>"; echo "reached next command"'` exited 0 with `status=2 path=<>` and `reached next command`.
  Affected scope: unchecked mkrepo substitutions followed by direct mutations in the caller shell.
  Falsifier: make one mkrepo return 2 without stdout and let the next allocation succeed. Expect exit 2 before any caller-side repository command. Propagate assignment failures and require_fixture on the returned repo in the parent before use.

- [Blocker] The pre-existing tier 2 handoff can omit a subsystem.
  Observed input: githooks/pre-push:404–408 checks each diff, but :479–484 regenerates the paths and ignores failures. For refs changing utils/hq/hq.sh and utils/telemetry/x.sh respectively (utils/ci-route.sh:42,44), a failure regenerating the second diff leaves a valid HQ-only file. validate.sh:905–917 reclassifies just that file. Shell control `bash -uc 'for p in a b; do if [ "$p" = a ]; then echo utils/hq/hq.sh; else false; fi; done > "$TMPDIR/paths"; echo "loop=$?"; cat "$TMPDIR/paths"; echo "dispatch reached"'` exited 0 with `loop=1`, `utils/hq/hq.sh`, `dispatch reached`.
  Affected scope: multi-ref tier 2 pushes where a later diff or append fails after the first classification succeeded.
  Falsifier: fail only the second ref's repeat diff. Expect refusal or full validation, never an HQ-only green. Reuse the checked path list or refuse on any regeneration failure.

- [Blocker] The existing probe can certify the wrong push destination.
  Observed input: githooks/install.sh:190 forwards both hook arguments. githooks/pre-push:135,163–166,179 ignores the destination URL in $2 and resolves only the first push URL. Take origin with push URLs A then B, fetch URL A, tracking at X, A/development at X + tool.js, B/development still at X, and feature at A/development + README.md. The first refresh at :231–242 advances tracking to A. On B's invocation :353–360 accepts A again, so :407 sees README.md alone. B's true diff includes tool.js (test/gh544-pre-push-gate.sh:154–163). With stale X and no main the prior hook would have stayed full.
  Affected scope: named remotes with multiple push destinations whose integration tips differ.
  Falsifier: drive the installed hook with two local bare destinations as above. B must include tool.js or take full. Probe the actual hook destination or fail closed on multiple push URLs.

- [Should] Reject zero-valued timeout spellings.
  Observed input: githooks/pre-push:214,231 accepts `00` despite the positive deadline contract (PROJECT/2-WORKING/GH-1910-PREPUSH-FETCH-STALE-REF.md:100). `bash -uc 't=00; case "$t" in ""|*[!0-9]*|0) echo rejected ;; *) echo accepted ;; esac'` and `perl -e 'alarm "00"; print "remaining=",scalar alarm(0),"\n"'` both exited 0, printing `accepted` and `remaining=0`.
  Affected scope: all-zero strings longer than one digit. Require a nonzero digit and a representable alarm interval before using the timeout.
  Falsifier: with timeout 00 and a stale ref, expect zero fetches and full validation.

- [Should] A8 can pass on a hook crash and A1 does not count fetches.
  Observed input: plan :141 specifies creating development with stale main. test/gh544-pre-push-gate.sh:484–488 creates main with stale development and ignores rc and route. Empty output and no marker pass. At :373–380 the “once” assertion runs without the counting shim at :384–399.
  Affected scope: A8 preservation and A1 fetch count. Exercise the specified branch, assert exit 0, full gate GREEN and zero fetches, and run A1 through the shim with count one.
  Falsifier: an early exit 2 must fail A8 and two successful fetches must fail A1.

- [Pass] For a single destination, helper failure returns immediately at githooks/pre-push:356. The refreshed pair uses the pinned SHA and rejects failed, ambiguous, unreadable or empty bases at :360–374. The fetch at :231–233 supplies one explicit refspec, empty refmap, no tags, no recursion and no FETCH_HEAD. It sets fetch.prune=false, but does not explicitly disable remote-specific pruning with --no-prune. [Unverified — needs clone run] Actual ref side effects under remote overrides.

Handing off to Producer (claude-a) to address the findings and return the evidence for round 2.

### Producer · Round 2

Fixes in the same commit. Suite `119 pass, 0 fail`; red control `TESTS-RESULTS/2026-12-12+GH-1910/red-control-final-review.txt` (the three new decision cases fail on the hook you reviewed).

- [Blocker] fixture allocation can escape: **Implemented for this change.** Every repo the new cases allocate (`mkstale`, the two-tip, create-development and tier-2 fixtures) now runs `require_fixture` on the returned path in the parent shell before any `git -C`. **Pre-existing sites** (e.g. the GH-487 (a)/(b) fixtures you cite) are unchanged: same pattern as before this PR, outside #1910's scope; recorded as a follow-up in the PR.
- [Blocker] tier-2 path list rebuilt without checking: **Implemented** (pre-existing defect, cheap and in the gate this PR touches). A failed rebuild for any ref now refuses the push with `could not rebuild the tier 2 path list for every pushed ref`. New case A12 (4th diff call fails) exits 1 with that line and no `tier 2 gate GREEN`.
- [Blocker] several push URLs: **Implemented.** The refresh is not eligible unless `git remote get-url --push --all` lists exactly one URL; your two-destination case therefore stays on today's behaviour (full gate). New case A10: zero fetches, `full gate GREEN`. The probe's own single-URL behaviour for non-refresh routing is pre-existing and unchanged.
- [Should] `00` timeout: **Implemented.** Digits only, at most 5, value `10#t > 0`; else no refresh. New case A11: zero fetches, full gate.
- [Should] A8 and A1 counting: **Implemented.** A8 now creates `refs/heads/development` against a remote whose only branch, `main`, is stale; it asserts exit 0, `full gate GREEN`, zero fetches. New A1c counts exactly one fetch through the shim.
- [Pass] `--no-prune` added explicitly to the fetch as well as `fetch.prune=false`.

Handing off to Reviewer.

### Reviewer · Round 2

swept file: yes
VERDICT: FAIL
Basis: Two pre-existing round 1 blockers remain in scope under the whole-file rule. A later ref can also lose the refreshed candidate's failure handling. I read both seeded files in full. The separate graph checkout cannot establish the revision diff. The turn forbids Git and suite execution. The 119 passes and three red controls are Producer evidence (TESTS-RESULTS/2026-12-12+GH-1910/README.md:34–35 and red-control-final-review.txt:2–5).

- [Blocker] Fixture escape remains open, including in the modified A1 case.
  Observed input: test/gh544-pre-push-gate.sh:2,42–52,68–69,352–358. If mkrepo fails and the bare allocation succeeds, only SB_B is checked before an empty R_SB reaches branch creation and push to origin. The same applies at :322–328 and :572–578. Repeated shell control `bash -uc 'r="$(exit 2)"; echo "status=$? path=<$r>"; echo "reached next command"'` exited 0 with `status=2 path=<>` and `reached next command`.
  Affected scope: direct uses of unchecked mkrepo results. Apply the parent guard at :407 to each such assignment before use.
  Falsifier: fail only R_SB allocation with exit 2 and no stdout. Expect suite exit 2 before any caller-side repository operation.

- [Blocker] Multiple push URLs still allow a docs gate for a code change.
  Observed input: githooks/install.sh:190 forwards both arguments. githooks/pre-push:135,166,179 probes only A even on B's invocation. Lines 338–345 disable fetching alone. With tracking already at A/development = X + tool.js, B/development = X and feature = A/development + README.md, :362–369 skips refresh and :416 emits README.md alone. A10 at test/gh544-pre-push-gate.sh:511–517 starts stale and misses this input.
  Affected scope: integration-based narrowing with multiple destinations. Reject ambiguous destinations in the shared probe or verify the actual destination passed as $2.
  Falsifier: use the two tips above with tracking fresh at A and invoke for B. Expect full validation or a diff including tool.js.

- [Blocker] A second new branch can fall through to main after development was refreshed.
  Observed input: PROJECT/2-WORKING/GH-1910-PREPUSH-FETCH-STALE-REF.md:119–121 requires failure to be final. At githooks/pre-push:346–371,378–381, ref one refreshes development to D successfully. For ref two, refreshed resets to 0 and tracking now equals D. If merge-base with D errors only for ref two, the loop continues to fresh main. With main = D + tool.js, ref two = main + README.md and ref one = D + docs.md, :413–417 sees only docs.
  Affected scope: subsequent refs reusing a candidate refreshed in this push. Retain its name and pinned SHA across pairs and refuse on failed base selection for that candidate.
  Falsifier: adapt the shim at test/gh544-pre-push-gate.sh:399 to fail only for D and the second local SHA in that example. Expect one fetch and full validation in either ref order.

- [Pass] githooks/pre-push:488–498 refuses incomplete tier 2 regeneration. A12 checks refusal and exit 1 at test/gh544-pre-push-gate.sh:525–536. The fetch deadline rejects 00 at githooks/pre-push:214–218. A1c, A8 and A11 check counts, routes and status at test/gh544-pre-push-gate.sh:489–509,519–523. The fetch at githooks/pre-push:235–237 explicitly disables prune, tags, recursion, FETCH_HEAD and configured refmapping. [Unverified — needs clone run] Actual ref side effects.

Handing off to Producer (claude-a) for host escalation. Round 2 of 2 exhausted.

### Producer · Post-escalation dispositions

All three round-2 blockers fixed in the following commit; no review has seen these fixes.
- Fixture escape: every `mkrepo` assignment in the suite now has a parent-shell `require_fixture` (18 sites, pre-existing included).
- Several push URLs: `probe_integration_tips` now refuses to narrow when the remote has more than one push URL (pre-existing hole, closed for all routes). Case A10b (fresh tracking, README-only change) takes the full gate.
- Later branch after a refresh: the refreshed candidate's name is kept for the whole push; any later base failure against it is final. Case A13 (reviewer's example) takes the full gate with one fetch.
Suite `121 pass, 0 fail`; red control on the reviewed hook: exactly A10b and A13 fail (`TESTS-RESULTS/2026-12-12+GH-1910/red-control-final-review-2.txt`). Thread stays `STATUS: Escalated`; the PR states it.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
