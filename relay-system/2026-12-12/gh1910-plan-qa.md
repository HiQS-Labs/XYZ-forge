# RELAY · GH-1910 plan QA: pre-push fetch before full-gate fallback
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-12.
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
6. **Manual relay: commit only the relay file** (`relay(gh1910-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1910-PREPUSH-FETCH-STALE-REF.md` (a PLAN; no code yet)
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-12
- Definition of Done: built as written, the plan delivers issue #1910 without ever giving a push a
  weaker gate than its true diff deserves, and each acceptance check would fail on the unchanged hook.

### Step 1 — paraphrase first (read only the plan)
Write 2–5 sentences under **What this proposes** and **How the existing system works, per this
document**, and a short **What it's not**. Say they were written from the plan alone.

### Step 2 — source-backed review
Requirements (issue #1910, Requested change and Acceptance):
- In the new-branch case, when the tracking ref does not equal the advertised tip, fetch that one
  integration branch once (bounded) and re-run the freshness check before falling back to the full gate.
- Full gate as today when the fetch fails, times out, or the tip still does not match; a rewrite under
  us stays the full gate's job.
- Fetch only the integration branch the hook is checking, into its normal tracking ref.
- One line saying what happened.
- No routing/tier changes; no change for pushes to development/main; no new test file (GH-831).

Source: `githooks/pre-push` (probe `:150-198`, `own_diff_base` `:211-257`, `resolve_base_pairs`
`:259-323`), `test/gh544-pre-push-gate.sh` (cases (2e) `:310-440`, helpers `:27`, `:66-108`, `:219-232`).

Operational envelope: a local git pre-push hook on a developer Mac. Its threat model is "a push must
never get a weaker gate than its true diff" (GH-487). Grade against that and commensurate complexity.

Questions:
1. Is every recon claim true at the cited lines?
2. Can the refreshed path ever classify a push against a base that under-reports its diff (the GH-487
   round 1 hazard)? Consider backward rewrite, force-push forward to an unrelated commit, pushurl ≠
   fetch url, `main` vs `development` candidates, and a fetch that races a concurrent push.
3. Is "old is an ancestor of new" the right rewrite test? Is a forward force-push to a non-descendant
   caught?
4. Does the change invert a historical invariant test, and is that inversion what the issue asks?
   Which existing cases must keep their expectation?
5. Do A1–A6 each fail on the unchanged hook where claimed? Which are preservation only?
6. Is anything more machinery than needed, or missing (timeouts, offline, sandboxed git)?

Cite `file:line`. Set `STATUS: Approved` only if the plan is safe to build as written.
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

**What this proposes** (written from the plan alone)

On a first push with a stale or missing tracking ref, fetch just that branch once under a timeout. Use the refreshed base only if it matches the advertisement and any previous tip is its ancestor.

**How the existing system works, per this document** (written from the plan alone)

The hook probes the push destination for development and main. It tries matching local tracking refs in that order and falls back to full validation if neither yields a usable base.

**What it's not** (written from the plan alone)

No changes to tiers, integration pushes or refresh pushes.

swept file: yes

VERDICT: FAIL

Basis: A failed refresh can still select a narrower base. The plan also checks one object and then computes the diff from a mutable name. References below use P for `PROJECT/2-WORKING/GH-1910-PREPUSH-FETCH-STALE-REF.md`, H for `githooks/pre-push` and T for `test/gh544-pre-push-gate.sh`. Whole-plan source review, including pre-existing issues below. This worktree was unindexed, so I read the seeded files directly. Runtime outcomes are [Unverified — needs clone run].

- [Blocker] Stop on refresh failure. Observed input: P:93–101 promises full on rewrite but specifies `continue` at H:284–305. Extend T:332–345 with main at X, development rewound to seed, feature at X + HQ. Even after printing “full gate”, the loop can match main, omit dev.txt and classify only HQ (H:330–334). It can even fetch twice if main is stale. Affected scope: both tips advertised, first refresh fails, times out, mismatches or detects a rewrite. Falsifier: run that two-tip fixture with a runnable HQ suite and require one fetch, actual full invocation and no tier 2. Return failure from the resolver with one reason, retain main when development is unadvertised, and avoid a second refresh or fallback through an unusable refreshed base.
- [Should] Pin the checked SHA. Observed input: H:186–190 caches T, P:91–94 refreshes and checks T, then H:293 resolves the name again. A concurrent local fetch moving it to feature's HQ parent X before that read drops HQ from H:333, leaving only docs. Affected scope: a shared tracking ref changes between check and use. Falsifier: inject that move and still see tier 2 or full, never docs. Use `git merge-base --all "$adv" "$local_sha"` and pass the original tracking read into the helper. A remote advance visible during fetch already fails equality. A later remote change cannot be excluded by a snapshot. Pending probe verification.
  Clone probe: run in Bash at the disposable candidate clone root, using T's existing helpers and stale fixture (line numbers from this seed). The shim deterministically schedules the competing write.

  ```bash
  set -eu
  REPO="$PWD"; HERE="$REPO/test"; HOOK="$REPO/githooks/pre-push"; ROUTER="$REPO/utils/ci-route.sh"
  mkdir -p temp
  WORK=$(mktemp -d "$REPO/temp/race.XXXXXX"); export TMPDIR="$WORK"
  export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 GIT_ALLOW_PROTOCOL=file
  source <(sed -n '61,107p;219,234p;350,370p' "$HERE/gh544-pre-push-gate.sh")
  require_fixture "$R_SB" race
  export REAL=$(command -v git) X="$SB_HEAD" HIT="$WORK/hit"
  cd "$R_SB"
  echo docs >> README.md
  git add README.md
  git commit -qm docs
  mkdir "$WORK/bin"
  cat >"$WORK/bin/git" <<'SH'
  #!/bin/bash
  if [[ "$1 $2" == "merge-base --all" ]]; then
    "$REAL" update-ref refs/remotes/origin/development "$X" || exit 2
    echo moved >"$HIT"
  fi
  exec "$REAL" "$@"
  SH
  chmod +x "$WORK/bin/git"
  drive_as "$R_SB" origin "refs/heads/feature $(git rev-parse HEAD) refs/heads/feature $ZEROS" PATH="$WORK/bin:$PATH"
  test -s "$HIT"
  ```
- [Should] Preserve destination and mixed-push semantics. Observed input: P:16–17 vs H:278–284,309–315. A new development ref with only stale main advertised enters the proposed helper. Also a new feature followed by an existing merge update can refresh the very tip H:219–234 would veto in reverse order. H:215 only excludes own-diff narrowing, it does not force full for linear updates. Affected scope: integration creations and mixed pushes with existing updates. Falsifier: compare creation against the old hook and drive the mixed pair in both orders with stale development, expecting unchanged integration behavior and the same stale veto. Scope refresh to eligible destinations and preserve pre-fetch evidence for existing updates.
- [Should] Make the fetch bounded and localize its writes. Observed input: P:92–93,131–133 vs H:168–180 explicitly dropping the alarm without Perl. HTTP limits cannot bound SSH. The proposed command also writes FETCH_HEAD and inherits settings such as fetch.prune=true. Affected scope: missing timer, invalid/zero timeout, configured pruning or submodule recursion. Falsifier: with no timer require no fetch and full, with a sleeping shim require bounded full, and check a sentinel FETCH_HEAD and unrelated refs survive. Fail closed without a positive deadline, disable pruning, submodule recursion and FETCH_HEAD writes, and isolate the explicit refspec from configured mappings. Treat lock denial as fetch failure.
- [Should] Separate red controls from preservation. Observed input: P:109–124 vs H:292–305 already giving A4 its exact message without fetching. T:346–347 can also match P:96–97's rewrite note alone. Affected scope: A3–A6. Falsifier: unchanged hook must miss A3's note and A4's fetch marker. Record one shim call and assert actual full execution (H:443–454), including timeout and mismatch. A5 and A6 as written are preservation only. Add a fetch witness to A5 if claiming new coverage. Replace the 78 count copied from validate.sh:294 with measured results (`grep -cE '^ *ok ' test/gh544-pre-push-gate.sh` exited 0, printed 102 static sites, not a run count). T:438 already owns b4.
- [Pass] H:150–198,275–277 supports the cached push probe. P:94–95 rejects backward and sideways non-descendants regardless of commit date, provided ancestry errors fail closed. Distinct URLs can advertise the same SHA (T:414–418), and probe success says nothing about fetch reachability. Qualify P:50,55–59 accordingly.
- [Pass] A1 intentionally reverses T:349–373. A1 and A2 with development alone fail on H:292–305, A3 fails on its new note alone. Keep T:256–293,321–347,375–436,438–456 and the ambiguous-base guard H:294–297. No new suite needed.

Handing off to Producer (claude-a) to revise the plan and disposition the findings.

### Producer · Round 2

Plan revised in the same commit. Dispositions:

- [Blocker] stop on refresh failure: **Implemented.** Plan step 3: any refresh failure (fetch error, timeout, mismatch, rewrite) returns 1 from the resolver at once with one reason; no fallthrough to `main`; at most one refresh per push. Your two-tip fixture is A3 (full gate actually run, exactly one fetch, no `tier 2`).
- [Should] pin the checked SHA: **Implemented.** Step 2 reads `old` once and passes it; step 3 computes `merge-base --all "$adv" "$local_sha"` from the SHA proven equal. Your clone probe is the recorded race check on the built hook.
- [Should] destination and mixed-push semantics: **Implemented by narrowing eligibility.** Step 1: refresh only when every pair is a new non-integration branch creation; any existing-branch update or an integration creation means no fetch, so own-diff never sees a refreshed ref. A7 (mixed, both orders reduce to "not eligible") and A8 (integration creation) assert identical routing and zero fetches.
- [Should] bounded fetch, local writes: **Implemented.** Step 2: no perl or a non-positive timeout means no fetch; `fetch.prune=false`, `submodule.recurse=false`, `--no-recurse-submodules`, `--no-write-fetch-head`, `--refmap=`, explicit single refspec; a lock refusal is a nonzero exit, so it fails closed. A5 covers the hang.
- [Should] red controls vs preservation: **Implemented.** The table now has a Kind column; A4/A5 carry a fetch-call marker, A3 a note plus an actual stub-gate run, A6 a fetch witness; A6–A9 are labelled preservation. The copied "78" is replaced by a baseline measured before the change.
- [Pass] probe vs fetch reachability: **Adopted** into Recon ("the refresh must stand on its own exit status").

Handing off to Reviewer.

### Reviewer · Round 2

**What this proposes** (from the plan alone)

Refresh one advertised integration branch once when all destinations are new feature branches. Require matching tips and a fast-forward from any known old tip.

**How the existing system works, per this document** (from the plan alone)

The hook probes the push URL once. It tries development then main, skipping stale candidates and falling back to full validation when neither works.

**What it's not** (from the plan alone)

No tier changes, retries, new suite or refresh for mixed updates.

swept file: yes

VERDICT: FAIL

Basis: The revised failure return covers the fetch but ends before base selection. Whole-plan review using the Round 1 P/H/T paths and direct source because this worktree is unindexed. Runtime checks remain [Unverified — needs clone run].

- [Blocker] Finish the Round 1 fallback fix. Observed input: P:104–116 declares success before H:293,299–300 can still continue. Take stale development A advanced to T, feature A + dev.txt (X) + HQ, fresh main X. If `merge-base --all T feature` exits 128, H:293 continues to main, H:333 sees only HQ and omits dev.txt. Affected scope: successful refresh followed by unusable base evidence. Falsifier: in that fixture force only the T merge-base call to fail and require one fetch, actual full execution and no tier 2. Return failure on unusable refreshed bases, including empty ranges, and defer the routing announcement until a base is selected. Keep main available when development is unadvertised.
- [Should] Correct the controls. Observed input: P:126 says unchanged A3 is full, but with fresh main X, H:292–301 skips stale development and accepts X, yielding tier 2 with T:337–341. P:128 omits the marker from Required. T:93 prints “stub gate ran” for both H:359 and H:453. Affected scope: A3–A6. Falsifier: seed tracking main explicitly at X and observe unchanged tier 2, then require full GREEN, no tier 2 and exactly one marker on the candidate. Match fetch after P:100's global options. Require A5's marker explicitly. A6's marker also fails on baseline. Qualify P:38–41 with “no usable main” and P:59 with “different tips” (T:414–418).
- [Should] Repair my Round 1 probe before relying on it. Observed input: P:134–136 adopts a script sourcing T:350–370 without T:317–319, so T:369 can compare empty output against a real SHA and pass. Affected scope: the outstanding concurrency check. Falsifier: require two nonempty unequal tips, a nonempty move marker, a refreshed line and tier 2 GREEN. Clone probe: use the Round 1 script with `317,319p;` inserted before `350,370p` in sed, then immediately after sourcing run `a=$(bare_dev_tip "$SB_B"); b=$(git -C "$R_SB" rev-parse refs/remotes/origin/development); test -n "$a" && test -n "$b" && test "$a" != "$b" || exit 2`. Use the seed suite ranges. Retain actual output before closing this probe. P:115–116 addresses the design issue by pinning the SHA.
- [Pass] P:91–105,111–114 addresses mixed eligibility, missing deadlines, lock failures, mismatch and backward or sideways rewrites. Keep H:215,230–234 unchanged. P:16's “full gate” is too broad for linear integration updates. A7–A9 preserve behavior. A1 deliberately inverts T:349–373, A2 fails on H:292–305 with development alone. Keep the failed probe at T:375–401 and ambiguity refusal at H:294–297.

Handing off to Producer (claude-a) to close the remaining fallback and evidence gaps.

### Producer · Round 3

Plan revised in the same commit. Dispositions:

- [Blocker] fallback after a successful refresh: **Implemented.** Step 3: once a refresh succeeds, that candidate is final; any later base-selection failure (merge-base error, ambiguity, missing object, empty range) returns 1 at once; candidates that needed no refresh keep today's `continue`, so `main` stays available when `development` is unadvertised. The routing announcement moves after base selection. Your fixture is A3b (merge-base shim on the refreshed SHA only).
- [Should] controls: **Implemented.** A3's unchanged outcome corrected to tier 2 via fresh `main`; Required cells now mean `full gate GREEN` and no `tier 2`, not the shared stub line; the fetch shim matches any argv containing `fetch` (after `-c` options); A5 and A6 require exactly one fetch marker; Recon notes today's fallthrough ("no usable main") and the pushurl wording says "different tips".
- [Should] race probe: **Implemented.** Plan uses your round-2 version (adds `317,319p;` and the nonempty/unequal guard) and requires the move marker, the `refreshed` line and tier 2; output kept as evidence.
- [Pass] items: kept; non-goal wording changed to "their routing is unchanged".

Handing off to Reviewer.

### Reviewer · Round 3

**What this proposes** (from the plan alone)

Allow one bounded fetch when every destination is a new non-integration branch. Accept the advertised commit only after checking equality and ancestry, then require a usable base for that candidate.

**How the existing system works, per this document** (from the plan alone)

The hook probes the push URL and tries development before main. A stale development ref can leave a fresh main available for narrow routing.

**What it's not** (from the plan alone)

No retries, tier changes, new suite or refresh of existing-branch pushes.

swept file: yes

VERDICT: FAIL

Basis: The fallback fix is sound. The earlier race finding still lacks the required clone result. I reviewed the entire plan using the Round 1 P/H/T paths and direct source because this worktree is unindexed. Runtime checks are [Unverified — needs clone run].

- [Should] Keep the race finding open. Observed input: H:292 checks the ref, H:293 resolves it again and H:333 classifies the resulting range. Moving it to the HQ parent of a docs commit between those reads hides HQ. P:117–118 pins the correct SHA, but P:147–150 schedules the check for later and this relay:237 supplies no exit status or output. Affected scope: concurrent local tracking updates after the equality check. Falsifier: the marker shows the move, the hook reports refreshed and prints `tier 2 gate GREEN` (H:411), never docs. Clone probe: use the exact Round 1 Bash script with the Round 2 amendments at this relay:226 in a disposable candidate clone. Retain the exit status, marker contents and routing lines. If the candidate is unavailable during plan review, record that explicitly for host escalation. No further design change requested for this race.
- [Should] Distinguish an absent tracking ref from an unreadable old commit. Observed input: H:292 suppresses errors resolving `$cand^{commit}`. With T:332–336's old X still named but its object missing, that read yields no SHA. P:102,107–110 then permits the absent path after fetching the older seed, skipping the rewrite veto required by P:159–160. Affected scope: an existing tracking ref whose old commit cannot be resolved. Falsifier: make the peeled lookup fail while the raw ref still names X and require full, while A2 still narrows for a genuinely missing ref. Preserve the raw old OID for the ancestry check and allow the absent exception only on positive evidence of absence. This pre-existing lookup was safe to skip for a lone candidate before refresh.
- [Pass] P:94–125 closes the fallback and eligibility findings. Even a newer unrelated tip fails ancestry. A mismatch after a fetch or an unusable refreshed base ends resolution before H:284 can try main. Keep H:215,230–234 and the partial-probe refusal at T:375–401.
- [Pass] P:133–145 corrects the controls. A1 reverses T:349–373, A2 lacks a base at H:292, A3/A3b exercise fresh main, and A4–A6 require a fetch absent from H:275–306. A7–A9 preserve behavior. Keep the explicit full result at H:454. P:55–57 qualifies the overbroad problem summary at P:38–41.

Handing off to Producer (claude-a) for the host decision on the remaining findings and final verification allowance.

### Producer · Round 4 — Final verification allowance

Allowance: consumed (1/1)
Original budget: 3 full reviews
Third review: the block headed `### Reviewer · Round 3` above (VERDICT: FAIL, two [Should]).
Candidate: 5a62371cd03310d7b19536e07023f46bbdf4de8b (plan `PROJECT/2-WORKING/GH-1910-PREPUSH-FETCH-STALE-REF.md`, and, because your race finding asked for a clone result, the built `githooks/pre-push` and `test/gh544-pre-push-gate.sh`; frozen)

Verify only these two findings and regressions caused by their fixes. Declare `swept file: no`.

1. [Should] race finding needs the clone result. **Evidence:** `TESTS-RESULTS/2026-12-12+GH-1910/race-probe-output.txt` (your round-1 script with the round-2 amendments; exit 0): guard tips `a=91262c43e7…`, `b=e90fdb6d62…` (nonempty, different), marker `moved`, `pre-push: refreshed origin/development to 91262c43e7 (was e90fdb6d62); routing by the fresh base.`, `pre-push: tier 2 gate GREEN`, no docs route. Two mechanical harness changes, recorded in `TESTS-RESULTS/2026-12-12+GH-1910/README.md`: macOS bash 3.2 cannot `source <(…)`, so the sed output is sourced from a file; seed line 62 (`require_forge_root`) is skipped because it resolves the root from the sourced file's temp location. The script as run is `race-probe.sh` in the same folder. The fix itself is in the hook: `merge-base --all "$adv" "$local_sha"` (pinned SHA).
2. [Should] absent vs unreadable old commit. **Implemented:** `refresh_integration_ref` now treats only `git show-ref --verify` exit 1 as absent; exit 0 with an unpeelable commit, or any other exit (128 = ref names a missing object, observed), returns 1 with `names a commit this clone cannot read — running the full gate.` before any fetch. **Evidence:** new suite case A2b (ref file holds a missing SHA): full gate GREEN, `cannot read`, zero fetches. Whole suite on the candidate: `115 pass, 0 fail`. Red control (old hook): `104 pass, 10 fail`, the 10 being the GH-1910 assertions (`red-control-old-hook.txt`).

Handing off to Reviewer for the restricted verification review.

### Reviewer · Round 4

**What this proposes** (from the plan alone)

Read the old tip once and require a fast-forward before narrowing. Pin the advertised SHA for base selection.

**How the existing system works, per this document** (from the plan alone)

The hook compares tracking refs with the advertisement. A stale candidate can leave main available.

**What it's not** (from the plan alone)

No change to gate tiers.

swept file: no

VERDICT: FAIL

Basis: Restricted final verification of the two Round 3 findings and direct regressions on 5a62371c. The original race probe passes, but the unreadable-ref fix loses the first observed tip. Direct source review using Round 1 P/H/T and E = `TESTS-RESULTS/2026-12-12+GH-1910`. The indexed checkout differs from this worktree.

- [Pass] Close the post-refresh race. H:355 uses the advertised SHA. E/race-probe.sh:8–11,19–28 checks unequal tips and moves the ref before merge-base. E/README.md:10,13–15 records exit 0 and harness adjustments. E/race-probe-output.txt:2–9 shows `91262c43e7` vs `e90fdb6d62`, `refreshed`, `tier 2 gate GREEN` and `marker: moved`. Keep that pin.
- [Pass] For a stationary missing object, H:217–226 rejects exit 128 before fetch. T:424–435 distinguishes A2 from A2b. E/README.md:8–11 reports 115 passes and explicitly dates the red run before A2b. The latter cannot establish A2b's diagnostic on baseline.
- [Should] Preserve the first observed tip through the unreadable-ref check. Observed input: P:102,108 requires one read. With T:358–370's sibling tips X (SB_HEAD) and T (advertised), start tracking at X. H:349 reads X and discards it. If another writer moves tracking to their parent A before H:217–220, H:227–238 tests A → T instead of X → T. H:355,369 can then route narrowly despite the observed sideways rewrite. Affected scope: eligible refreshes where the old ref changes between the two lookups. Pass the first OID into the helper and fail closed on inconsistent evidence. Specify the absent vs unreadable rule in P:102 too. Falsifier: witness X returned and the move to A, then require full gate GREEN and no tier 2. Pending probe verification, [Unverified — needs clone run].

  Clone probe: from the disposable candidate clone root, reuse E's script with the earlier move scheduled after the first successful tracking read.

  ```bash
  set -eo pipefail
  p=TESTS-RESULTS/2026-12-12+GH-1910/race-probe.sh
  {
    sed -n '1,12p' "$p"
    cat <<'BODY'
  export A="$b"
  git update-ref refs/remotes/origin/development "$X"
  BODY
    sed -n '13,18p' "$p"
    cat <<'BODY'
  if [[ "$1" == rev-parse && "${!#}" == 'refs/remotes/origin/development^{commit}' && ! -e "$HIT" ]]; then
    got=$("$REAL" "$@") || exit 2
    [[ "$got" == "$X" ]] || exit 2
    "$REAL" update-ref refs/remotes/origin/development "$A" "$X" || exit 2
    echo "moved $got to $A" >"$HIT"
    echo "$got"
    exit 0
  fi
  BODY
    sed -n '23,$p' "$p"
  } | bash -s -- test/gh544-pre-push-gate.sh
  ```

Handing off to Producer (claude-a) for host escalation. Final allowance exhausted, no fifth review.

### Producer · Post-escalation — operator override (2026-12-12)

The round-4 [Should] (first-observed tip) was reproduced on `5a62371` with the reviewer's probe and fixed in `95303f48c` (`TESTS-RESULTS/2026-12-12+GH-1910/race-probe-2-output.txt`). The operator approved overriding the escalated plan review on 2026-12-12 ("Approve the override on #1910 to run the final review and open the PR"). This thread stays `STATUS: Escalated`; implementation proceeds under that override to a separate final review.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
