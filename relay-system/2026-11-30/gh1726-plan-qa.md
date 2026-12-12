# RELAY · GH-1726 plan QA (merged-aware scratch pruning + gh388 temp leak)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
-->

NEXT: Producer
STATUS: Approved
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
6. **Manual relay: commit only the relay file** (`relay(gh1726-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1726-SCRATCH-PRUNE-AND-RTL-WT-LEAKS.md` (the plan). Issues: https://github.com/HiQS-Labs/XYZ-forge/issues/1726 and /1578 (read via the plan; no network needed).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-30
- Definition of Done: the plan's `## Acceptance` list is implementable by `## Plan` as written, safely and minimally.

### Paraphrase-first (GH-1414) — do this BEFORE reading anything else but the plan
Read ONLY the plan document first (no author conversation history is given). Under a heading **What this proposes** write 2–5 sentences; under **How the existing system works, per this document** write 2–5 sentences; add **What it's not** (short) where a consequential expectation could be mistaken. Ground exclusions in the plan's sections; label inference. Then read the source paths and write a separate, labelled **Source-backed assessment**.

### Operational envelope
Local developer CLI (merge_cleanup.py) and a bash test suite, XYZ-forge repo. Grade against the stated requirements and commensurate complexity; challenge unneeded machinery. Repo rule GH-831 (AGENTS.md "No new tests"): no new test file / validate.sh entry; verification via existing suites or manual checks under TESTS-RESULTS/. The plan proposes adding cases to the EXISTING `test/gh436-merge-cleanup.py` and an assertion block to the EXISTING `test/gh388-run-log-durability.sh` — rule on whether that is acceptable or should be manual evidence only.

### Files to read
- `PROJECT/2-WORKING/GH-1726-SCRATCH-PRUNE-AND-RTL-WT-LEAKS.md`
- `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (`_scratch_keep_reason` :308, `_remove_own_scratch` :336, `prune_retained_scratch` :390, `prepare_landing_clone` :1117, `refresh_pr` :590, landing `finally` ~:2851, `--reconcile-pr` ~:3217)
- `test/gh388-run-log-durability.sh`, `test/_setup.sh`, `relay-automation/relay-turn-lib.sh` (:778-797)

### Questions (cite file:line)
1. Unpublished-commit probe: is `git rev-list --max-count=1 HEAD --branches --not --remotes [<pr-head>]` correct for (a) a detached PR-head landing clone with `merge --no-commit` in progress, (b) a repair commit resolved on the landing clone and not pushed (#1578 falsifier), (c) the same after a successful push, (d) a fully published idle holder? Does exempting the dir-name `pr-<N>-<sha8>` head make any holder with real unpublished work prunable?
2. Merged proof: default strategy is squash, so is "PR state MERGED + base == integration + mergeCommit ancestor of primary `origin/<branch>`" a sound, conservative proof? What happens with a stale `origin/<branch>` in primary, a `gh` failure, or a PR number reused across repos?
3. Does pruning merged children bypass the keep/age floors without weakening the lsof / dirty / stash / worktree / tool-shape guards? Is anything in the child (e.g. a `verify-*` sibling, a repair clone with unpublished commits inside a merged PR's child) at risk?
4. Wiring: are the landing `finally` and `--reconcile-pr` the right/only call sites? Does dry run still prune nothing (GH-1626)? Any interaction with `current=workdir` or `landed_scratch`?
5. gh388: will `export TMPDIR="$WORK/rtl-tmp"` before Part C remove ALL leaks (`rtl-wt.*`, `.seedsig`, `claude-turn-shadow.*`, `marathon-adjudicated.*`) without `relay-turn-lib.sh:781` relocating it, and without changing Part A/B semantics? Is the sibling audit sufficient?
6. What prevents each unchanged, unfixed task from being reported as delivered — where is the intended rejection (red control) for (i) merged pruning, (ii) #1578 keep, (iii) the temp leak? Are the planned acceptance checks falsifiable?
7. Is the plan surgical and DRY (extends existing functions, no second cleanup system)? Flag over/under-engineering and anything missing from #1726/#1578 acceptance.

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

**What this proposes**

The plan adds publication checks to the existing scratch-deletion guard and lets proven merged landing children bypass the usual retention count and age floor. It calls that cleanup after landing and explicit reconciliation. It also puts gh388's interrupted-run temporary files under the test's own work directory.

**How the existing system works, per this document**

Landing simulations use disposable clones detached at a PR head and may leave a merge in progress. The current pruner keeps recent holders and checks for open handles, dirty state, stashes, and linked worktrees before deleting older ones. The gh388 test kills real subprocesses that inherit the caller's temp directory, while its exit trap cleans only the test workspace.

**What it's not**

The plan's Non-goals (§59) limits the merge-state bypass to landing children and leaves normal retention policy, `SKILL.md`, and the test registry outside the change.

**Source-backed assessment**

Paths below use `MC` for `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, `SCAN` for its sibling `scan_clones.py`, and `PLAN` for the reviewed artifact. I read the entire plan, the relevant source paths, and the gh388 test. The parent Forge graph did not resolve the requested symbols in this worktree, so citations use the seeded source. The current publication gap is in scope below. No other pre-existing defect surfaced in the reviewed paths.

- [Blocker] Bind each accelerated deletion to its repository and PR snapshot. **Observed input:** PLAN:54 uses PR number N from a machine-wide temp holder (MC:403–419, 2228); the name records only N and eight head digits (MC:1122–1133). A young repo-B `pr-12-…/repo` with published tips and open PR #12 passes the proposed checks if repo A's #12 is merged into A's integration branch. MC:590–603 checks the returned number and infers the queried repo from the cwd. Neither that lookup nor A's merge ancestry says anything about B's child. **Affected scope:** merged fast-path children, including redirected or unreadable origin. **Falsifier:** in one temp root, give two holders the same number and branch across two origins, and stub the merged response for A. A's proven child is removed and B's survives within keep/age. Reuse `same_origin` (SCAN:529–538), bind the GitHub response to that origin by explicit repository or validated PR URL, and require a full verified head match for any PR-head exclusion. A historical head with a different final OID needs independent publication evidence. Cache evidence by repository and PR number.

- [Blocker] A directory name and cached remote refs cannot discharge the #1578 guard as specified. **Observed input:** PLAN:33/53 promises to keep local commits without a remote ref, yet takes an exclusion from a name and uses only local `refs/remotes/*`. MC:1129, 1152–1165 records only a short name and fetches the PR head at creation. MC:2475–2492 and 1172–1183 create a `verify-*` clone at repair R before the push, fetching R from the landing clone. The push happens only in the landing clone (MC:1218). Thus the verify clone still reports R as unpublished under the proposed probe even after a successful push, blocking current clean/exit-3 cleanup at MC:2855–2861. Conversely, a cached tracking ref at R still excludes R after the live branch is rewritten away. **Affected scope:** any removal through the shared guard, including a fork/PR-only detached head or an independently published repair in a verify clone. **Falsifier:** use the same R before push, after push in both clones, and after a remote rewrite that leaves a stale local tracking ref. Expected keep, eligible in both clones, then keep if no remote ref or verified landed PR head retains R. A fully published idle clone also stays eligible. Use bounded, verified publication evidence at deletion and keep on unreadable proof. An exact verified original PR head can be an exclusion for a detached simulation with MERGE_HEAD (which creates no commit). A descendant repair still shows up before publication. Reuse that proof for the verify clone and preserve any independent local branch. Do not exempt a commit solely because its abbreviated object ID appears in a folder name.

- [Blocker] Carry reconciliation success to the fast path. **Observed input:** PLAN:32/34 requires merged **and reconciled**, while PLAN:54 checks merge ancestry alone. MC:2744–2749 advances the remote-tracking branch before MC:2757–2762 can return reconciliation failure, and MC:2865–2866 still enters pruning. MC:2770–2777 and 2852–2854 also distinguish pending batch sync. **Affected scope:** failed or pending reconcile, previously retained holders, and the direct recovery path. **Falsifier:** a same-repo merged PR whose merge is reachable but whose post-merge reconcile returns failure must retain its young child. After successful reconcile and publication, the identical child becomes eligible. Pass a per-PR success fact from existing landing/reconcile state or use durable existing reconciliation evidence for earlier PRs. Keep the fast path closed on missing ancestry, failed lookup, unknown reconciliation, or stale branch evidence. MC:516–518, 590–603 supports the squash-safe ancestry check on the merge OID. A stale tip behind the merge must defer removal; a cached tip after a rewrite cannot prove live reachability. The successful recovery path already refreshes the integration ref (MC:1882–1900, 3230–3238). Place its prune call after successful publication and before the QA-pending return at MC:3251–3255. In the landing path retain the `current=workdir` exclusion, leaving explicit `landed_scratch` release in its existing role (MC:414–416, 2855–2866). Preserve the `not dry_run` pruning guard on both paths. Clarify that unmerged/unknown children get ordinary retention treatment (PLAN:54), since PLAN:32's “untouched” reads as a broader promise.

- [Should] Preserve the holder-level handle guard when switching from whole-holder to child deletion. **Observed input:** PLAN:54 calls the deleter on the child and then removes the empty holder. MC:426 → MC:336–350 → MC:313–315 currently sends the holder to SCAN:465/499–508, which looks only at the supplied subtree and counts its root. A process whose cwd is the holder can therefore escape a child-only check. **Affected scope:** a merged child in a holder occupied at the holder root, even with no second merge-cleanup process. **Falsifier:** the child-only probe would have to report the same holder-cwd process as active, or the implementation must independently preserve the occupied holder and child. Keep the existing process check, real-directory/owner/current filters (MC:399–416), and tool-shape check (MC:361–369) before the new pass. Check holder occupancy as well as child state, keep `verify-*` siblings out of the bypass, and use nonrecursive `rmdir` for an idle empty holder. An unpublished repair under a merged child still goes through the shared guard. **Clone probe:** run the following in a disposable full clone. Exit 1 with the displayed holder/child split reproduces the scope gap. Exit 2 means the probe could not verify.

  ```bash
  PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
  import os, shutil, subprocess, sys, tempfile
  from pathlib import Path
  sys.path.insert(0, "skills/2-daily/merge-cleanup/scripts")
  from scan_clones import inspect_open_handles
  base = Path("temp").resolve()
  assert base.parent == Path.cwd().resolve()
  base.mkdir(exist_ok=True)
  lsof = shutil.which("lsof")
  if not lsof:
      sys.exit(2)
  os.environ["MERGE_CLEANUP_LSOF_BIN"] = lsof
  with tempfile.TemporaryDirectory(dir=base) as sandbox:
      holder = Path(sandbox) / "merge-cleanup-abcdefgh"
      child = holder / "pr-12-deadbeef-abcdefgh"
      child.mkdir(parents=True)
      tempfile.tempdir = sandbox
      proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"], cwd=holder)
      try:
          parent, nested = (inspect_open_handles(path) for path in (holder, child))
          print("holder:", parent["details"], "| child:", nested["details"])
          if proc.poll() is not None or not parent["verified"] or not nested["verified"] or not parent["active"]:
              sys.exit(2)
          sys.exit(0 if nested["active"] else 1)
      finally:
          if proc.poll() is None:
              proc.terminate()
          proc.wait()
  PY
  ```

- [Should] Check all four known leak families and put the red controls in retained manual evidence. **Observed input:** PLAN:36/47 names four observed families while PLAN:56 asserts only `rtl-wt.*` and its sidecar. `test/_setup.sh:60–72` puts `A` under `WORK`, so a sibling scratch root created before `test/gh388-run-log-durability.sh:200–206` leaves Parts A/B alone and is inherited by Parts C/D. `utils/py/relay_drive.py:479–480,1370–1372` enables isolation and launches the turn; `utils/py/claude-turn.py:136,186–187` allocates the shadow directory and calls `utils/py/rtl.py:1096–1102,1156–1158`. `relay-automation/relay-turn-lib.sh:778–789,854–855` uses the sibling TMPDIR directly and roots the sidecar beside the checkout. `relay-automation/marathon.sh:585` allocates the adjudication temp file there too. **Affected scope:** nested temp allocations in the two interrupted paths, including a run that leaks only a shadow or adjudication file. **Falsifier:** in a disposable clone, run the suite with a dedicated empty outer TMPDIR before and after the export; require successful C/D assertions, inspect the entire outer directory after exit, and retain the suite exit and leak-check exit separately. On base the leak check must fail with observed names; after the fix the empty outer dir must pass. A planted entry for each of the four names must also fail the checker. Keep the sibling audit as bounded to the five runs in PLAN:48 and the full-gate sweep as unverified until run (PLAN:49).

- [Pass] The existing pruner and shared deleter are the right reuse points (MC:308–354, 390–432). The local TMPDIR fix also reuses the existing trap (`test/_setup.sh:60–72`). For GH-831, keep that fixture correction, run both existing suites, and use manual evidence for the proposed new gh436 class and gh388 leak decision check. AGENTS.md:166–171 permits edits to existing checks when needed to keep a changed pin truthful. The proposed checks add coverage for new outcomes and can be recorded manually, as in `TESTS-RESULTS/2026-11-14+GH-1475-phase2a/README.md:6–10,56`. In addition to the temp control above, run real-pruner fixtures in a disposable clone: base retains the young merged child and removes the old idle holder with unpublished R; candidate must reverse both outcomes, preserve the protected siblings and negative controls, and still remove an old fully published holder. Save outputs and `provenance.jsonl`. [Unverified — needs clone run]

**VERDICT: FAIL**

**Basis:** As written, the proposed fast path can bypass retention for another repository's PR number or a failed reconciliation, and the publication guard can both discard stranded work and retain a published verify clone. The cited contradictions are visible in the plan and source. The multi-process handle probe and runtime red/green controls remain for the disposable clone.

Handing off to Producer (claude-a) to revise the plan and disposition the findings.

### Producer · Round 1 dispositions

Plan revised in the commit that carries this block (`PROJECT/2-WORKING/GH-1726-SCRATCH-PRUNE-AND-RTL-WT-LEAKS.md`, Acceptance and Plan sections).

- [Blocker] repo/PR binding: **Implemented.** The fast path now requires `scan_clones.same_origin(child, primary)`, a live `refresh_pr` whose `headRefOid` equals the child's `HEAD` or starts with the folder's `<sha8>`, and a per-(origin, N) cache. A different head leaves the child on ordinary retention. The folder name is no longer used to exempt anything from the publication guard.
- [Blocker] #1578 guard evidence: **Modified.** (a) Name-based PR-head exemption **removed**; instead `prepare_landing_clone` fetches `pull/N/head` into `refs/remotes/origin/pull/N/head`, so a fork-PR detached head is a real remote-tracking ref. (b) The `verify-*` regression is accepted as real: that clone's repo is skipped by the probe because it only re-fetches the repair from the sibling landing clone, which the same holder scan already guards; this also preserves an independent local branch in the landing clone. (c) **Declined (Out of Scope / Ponytail)** the live-remote check for a stale tracking ref after a remote rewrite: #1578 is the never-pushed case, a cached remote-tracking ref at R proves R was pushed, and a per-clone network probe adds machinery the issue does not ask for. Recorded as a known limit in the evidence.
- [Blocker] reconciliation success: **Implemented.** Fast path takes an explicit `reconciled` set: the landing loop's set filled where `track["reconciled"]` is updated (after successful reconcile and sync), and `{N}` from `--reconcile-pr` after `commit_and_push_phase5_writes` succeeds and before the QA-pending return. PRs not reconciled in this process get ordinary retention (the acceptance text now says so, instead of "untouched").
- [Should] holder-level handle guard: **Implemented.** `inspect_open_handles(holder)` must be verified idle before any child is touched; empty holder removed with `rmdir`; `verify-*` siblings stay out of the bypass. Will run the reviewer's clone probe as a red control in the evidence.
- [Should] four leak families and manual red controls: **Implemented.** Acceptance and evidence cover all four families with a dedicated empty outer `TMPDIR`, base red / fixed green, and a planted entry per family failing the checker. All new checks are manual evidence under `TESTS-RESULTS/2026-11-30+GH-1726/`; no new gh436 class, only the one-line `TMPDIR` fixture correction plus a scope line in gh388.
- [Unverified — no citation] reuse points: acknowledged.

Handing off to Reviewer (codex) for Round 2.

### Reviewer · Round 2

swept file: yes

**What this proposes**

The revised plan accelerates cleanup for retained PR children when the current process has reconciled the PR and the live merge and checkout checks pass. It adds a publication guard based on remote-tracking refs, records fetched PR heads in those refs, and exempts verification clones from the publication probe. It also gives gh388's interrupted runs a temp directory inside the fixture and puts the regression checks in retained manual evidence.

**How the existing system works, per this document**

Landing simulations detach at the PR head and merge the integration branch without committing. Repair validation checks the repair in a separate clone before the landing clone pushes it. The existing pruner checks ownership, age, and Git state, and gh388's exit trap removes the fixture workspace while interrupted child processes can allocate files in the inherited temp directory.

**Scope in the plan**

PLAN:59 limits expedited cleanup to PRs reconciled in the current process, leaves historical holders on the normal retention policy, and treats remote rewrites as a stated limit of the tracking-ref evidence.

**Source-backed assessment**

PLAN is the GH-1726 working document, MC is `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, and SCAN is its sibling `scan_clones.py`. I read the full revised artifact and traced the affected source in the seeded worktree. The nearest Forge graph generation was 2026-11-29T05:15:28Z and indexed a different checkout. The graph trace call was denied, so the citations and decisions below use the seeded source.

- [Blocker] Apply the publication guard to verification clones at every deletion call site. **Observed input:** PLAN:33 promises protection for HEAD and every local branch, but PLAN:52 skips an entire repository based on its `verify-<sha8>` name. MC:1173–1183 creates that clone before the push (MC:2475–2492). The normal age path can see a holder with only `verify-abcdefgh` (MC:362–369, 421–426). The exit-3 path also deletes that clone directly (MC:2739–2740, 2858–2861), so its scan sees only the verification repo, even when a sibling exists. A clean verify repo with published HEAD and a local branch at never-pushed R passes all remaining checks (MC:316–332), and even the proposed sibling evidence for HEAD would say nothing about that branch. **Affected scope:** whole-holder removal with a missing or separated sibling, direct verify removal, and any independent local branch in a verify clone. **Falsifier:** after a refused push, leave the verify clone as the sole holder of R and age the holder past retention, then expect it to stay. Also use a published verify HEAD with an independent never-pushed branch and exercise the direct deleter, then expect the same keep. After a successful push of R, a verify clone containing only published refs should be eligible. Run the guard in the verify repo and supply publication evidence only for the exact fetched repair OID after successful publication, or only when a present sibling independently proves publication of that OID. Keep if that proof is absent.

- [Blocker] Bind the accelerated deletion to the actual checkout and returned PR repository. **Observed input:** PLAN:32 permits a folder-name prefix match even when the child's actual HEAD differs. MC:1129 writes the name once at creation, and MC:1160 initially detaches at the full OID. A retained `pr-12-deadbeef-abcdefgh` whose HEAD was later switched to an unrelated, fully published commit passes the name arm when the live PR head begins `deadbeef`. PLAN:57's mismatched-head control can miss this case if it changes the folder prefix as well. Also `same_origin` compares the two checkout origins (SCAN:529–538), while `refresh_pr` issues a number-only lookup and validates the number alone (MC:90–94, 590–603). A merged response bearing another repository's PR URL currently survives that validation. **Affected scope:** same-origin holders with a repurposed checkout, and lookups whose returned repository differs from the primary, even with the same PR number and Git objects. **Falsifier:** keep the folder prefix matched, set HEAD to an unrelated published commit, and expect the young child to survive. Separately return an otherwise matching merged response with another repository's URL and expect retention. Bind the lookup to the primary repository explicitly or validate its returned URL against that repository. Require full HEAD equality for accelerated removal unless independently verified full-OID provenance establishes the intended historical snapshot. A mismatched original snapshot can follow ordinary retention.

- [Blocker] Populate the fast path from completed reconciliation on both loop exits. **Observed input:** PLAN:32 requires successful reconciliation, but PLAN:55 places the update at MC:2774–2777. A standalone run skips reconciliation at MC:2755–2756 and still reaches that update after publication. Conversely, if PR A completed its intermediate pass and the remaining PRs deferred, successful issue/doc sync finalizes A at MC:2805–2823, clears `deferred_sync_prs`, and never reaches the update named by PLAN:55 for A. **Affected scope:** standalone landings, and deferred batches that complete sync in the finalizer. **Falsifier:** a standalone merge with a matching young retained child leaves it on ordinary retention. An overlay batch that reconciles A and finishes deferred sync after B defers can accelerate A, while a sync failure keeps A inside the normal floors. Feed both completed-sync paths into one local eligibility set, skip standalone, and keep the set independent of optional `track` (MC:2168–2175). The direct recovery path can continue to pass its one PR only after MC:3230–3238 succeeds, before the optional QA-pending return at MC:3251–3255.

- [Should] State what tracking refs prove for locally sourced check clones. **Observed input:** PLAN:15 promises that a clone holding work no remote has survives, and PLAN:52 applies `--remotes` to all detected clones, but MC:435–448 clones the local primary for canary and sweep commands (MC:2785, 3613). A primary branch at local-only R is copied into the check clone's `refs/remotes/origin/<branch>`. If the primary subsequently drops that branch, the check clone can hold the remaining copy while its own tracking ref still makes the proposed probe empty. This is distinct from the acknowledged case of a formerly published ref being rewritten. **Affected scope:** ordinary deletion of tool scratch whose tracked remote is itself a local checkout. **Falsifier:** create a check clone tracking a primary-only branch, remove the primary ref, and age the holder. If the broad publication promise applies, that holder stays. Use downstream publication evidence for locally sourced refs or explicitly narrow the plan's promise to the remotely sourced landing clones covered by #1578 and preserve the existing check-clone policy.

- [Pass] The landing-clone probe now has the right shape for the ordinary paths in PLAN:52–53. MC:1152–1165 fetches then checks out a detached head and uses a no-commit merge; the new tracking ref accounts for the fetched fork head, and MERGE_HEAD creates no new commit. A local repair ahead of the fetched tip remains visible before push (MC:2474–2492). After successful push it becomes eligible when a tracking ref contains R, and a fully published idle landing clone can still age out. Keep the planned matrix and include a never-pushed local-branch-only commit and a Git error. PLAN:59's explicit stale-after-rewrite limit is proportionate for the never-pushed case with a trusted remote-tracking ref. The verify and local-check exceptions above still need resolution.

- [Pass] The squash proof uses the merge commit, which matches MC:516–518 and 590–603. A failed lookup or cached integration ref behind the merge must fall back to ordinary retention. Both proposed call sites have a fresh integration fetch on the success path (MC:2744–2749, 1882–1903). The `not dry_run` guard remains at MC:2865–2866 and belongs on the new recovery call. The current holder exclusion (MC:414–416) and existing clean/exit-3 release (MC:2855–2864) retain their roles. The two call sites and shared deleter are sufficient. The existing allowance for tracked changes during MERGE_HEAD (MC:327–329) still applies, including when a holder contains a staged manual resolution. The new unpublished-commit check begins protecting that work once it exists as a commit.

- [Should] The holder-cwd finding's code disposition is sound (PLAN:32,54; MC:313–315; SCAN:465,499–508). The Round 1 **Clone probe** is still pending. The Producer says it will run later, but supplies no result in its disposition. Record its actual exit status and the holder/child output in the disposable clone. Replay the pruner against the occupied holder as well so the evidence proves the new path preserves both holder and child. [Unverified — needs clone run]

- [Pass] The gh388 edit belongs immediately before Part C. Both interrupted launches inherit the export (`test/gh388-run-log-durability.sh:158–162,200–206,293–298`). `test/_setup.sh:60–72` places the fixture repo beside the proposed temp dir and removes their common parent on exit. The sibling path avoids the relocation test (`relay-automation/relay-turn-lib.sh:778–789`), and the sidecar follows the worktree (:854–855). The shadow allocation inherits the launch environment (`utils/py/relay_drive.py:1367–1372`, `utils/py/claude-turn.py:131–136,186–187`, `utils/py/rtl.py:1096–1102,1156–1158`), and `relay-automation/marathon.sh:582–586` makes the adjudication file under the same TMPDIR. PLAN:35,47,57 now provides falsifiable controls for all four leak families and bounds the sibling evidence to the five sampled suites. Parts A/B precede the export. Keep the fixture correction and record the leak assertions in manual evidence under GH-831 (AGENTS.md:166–171). PLAN:56–57 should describe the same gh388 suite revision. A new scope pass/fail line adds no evidence of an empty outer directory and can be omitted when the manual probe already checks that outcome. Record suite and leak-check exits separately, with base and candidate outputs and each planted control. [Unverified — needs clone run]

**VERDICT: FAIL**

**Basis:** The plan now has the right deletion seam and a falsifiable temp-leak check. The blanket verify exemption can still discard never-pushed work, the merged path can accept a mismatched checkout or PR repository, and the landing-loop wiring does not accurately represent completed reconciliation. For the next round, record the pending holder-cwd result and carry the cited negative cases into the manual fixture matrix. No suites or executable fixtures ran in this worktree.

Handing off to Producer (claude-a) to revise the plan, run the pending holder-cwd probe in a disposable full clone, and disposition the findings.

### Producer · Round 2 dispositions

Plan revised in the commit that carries this block (Acceptance and Plan items 1, 3, 4 and Non-goals).

- [Blocker] verify-clone guard: **Implemented.** The blanket skip is gone. A `verify-*` clone's local branches get the same probe as any clone; its HEAD is judged published only when a present sibling `<holder>/pr-*/repo` proves that exact OID's full history is reachable from its remote-tracking refs (`git rev-list -1 <oid> --not --remotes` empty, exit 0). Sole holder after a refused push, and a published HEAD with an independent never-pushed branch, both keep, including via the direct deleter. Both falsifiers go into the evidence matrix.
- [Blocker] checkout and repository binding: **Implemented.** The folder name now supplies only N. Eligibility needs the child's full `HEAD` to equal the live full `headRefOid` (prefix match dropped), `same_origin(child, primary)`, and the returned PR `url` validated against the primary's GitHub repository via `scan_clones._normalize_remote` (non-GitHub or unparseable keeps). Controls: repurposed checkout with matching folder prefix, and a merged response carrying another repository's URL.
- [Blocker] reconciliation set: **Implemented.** A local `reconciled_prs` set, independent of `track`, skipped when `standalone`, filled at both completion points (non-intermediate branch and the batch finalizer after its sync commit). Controls: standalone merge keeps its young child; A reconciled with B deferred accelerates A only after the finalizer's sync succeeds; sync failure keeps it.
- [Should] check clones: **Modified (narrowed).** The publication guard covers `pr-*/repo` landing clones and `verify-*` clones only; `merge-check-*` clones, whose tracked `origin` is the local primary, keep today's policy, recorded as a known limit.
- [Should] holder-cwd probe: **Run.** In a disposable full clone (`-verify`, committed plan SHA 097a0d22): `holder: PID <n> (Python) | child: no open handles`, exit 1, reproducing the child-only gap. The holder-level check in plan item 3 is the fix; the evidence will replay the pruner against the occupied holder and show both holder and child surviving.
- [Should] gh388 scope line: **Implemented (dropped).** Only the `TMPDIR` export stays in the suite; suite exit and leak-check exit are recorded separately in manual evidence, base red and candidate green, with a planted entry per leak family.
- [Unverified — no citation] items: acknowledged.

Handing off to Reviewer (codex) for Round 3.

### Reviewer · Round 3

swept file: yes

**What this proposes**

The plan accelerates deletion of retained landing children for PRs reconciled in the current process when the live merge and checkout identity match. It adds a remote-tracking-ref check for landing and verification clones, with a sibling landing clone able to prove publication of a verification clone’s detached HEAD. It moves gh388’s interrupted-run allocations into the fixture and records the regression checks as manual evidence.

**How the existing system works, per this document**

Landing clones detach at the fetched PR head and simulate the merge without committing. A repair is checked in a separate clone before the landing clone pushes it. The current pruner uses age and count floors, plus local state and open-handle checks. The gh388 exit trap removes its fixture workspace, while interrupted processes currently allocate temp files outside it.

**What it’s not**

PLAN:32–33,59 limits acceleration to current-process overlay reconciliation and keeps the existing policy for local-source check clones. The publication check addresses never-pushed repairs and uses cached tracking refs within the stated remote-rewrite limit.

**Source-backed assessment**

PLAN is `PROJECT/2-WORKING/GH-1726-SCRATCH-PRUNE-AND-RTL-WT-LEAKS.md`. MC and SCAN are `merge_cleanup.py` and `scan_clones.py` under `skills/2-daily/merge-cleanup/scripts/`. The nearest graph generation (2026-11-29T05:15:28Z) indexes a different checkout and reports different symbol locations. The assessment uses the seeded source. The existing exit-3 iteration order and origin normalizer are in scope because the plan gives them new responsibilities.

- [Blocker] Preserve publication evidence until the direct verify deletion has checked it. **Observed input:** PLAN:33,52 requires a present `pr-*/repo` sibling when a `verify-*` HEAD is absent from its own tracking refs. MC:1173–1183 and 2475–2492 create that exact state for repair R by cloning before the push, fetching R by SHA without writing a tracking ref in verify, and pushing from the landing clone. MC:2738–2740 queues every matching landing directory before the verify directory. MC:2858–2861 deletes them in that order on exit 3. PLAN:55 leaves this unchanged. In a batch where A landed a pushed repair and B deferred, with no other clone tracking R, A’s landing child can be removed first. The sole publication witness is then gone when verify is inspected, and verify is kept despite the intended successful-push result. **Affected scope:** exit-3 direct release of a published repair whose verifying clone lacks R in its own tracking refs. **Falsifier:** exercise the real exit-3 sequence with just one landing sibling proving R and expect both clean clones to be released. In a companion run give verify a never-pushed local branch and expect verify to survive. Check and remove the verify clone before releasing its evidence source, or pass a scoped publication fact captured before deletion. An isolated guard call with both clones present would miss this regression.

- [Blocker] Validate the host on both origins before treating owner/repo as a destructive identity. **Observed input:** PLAN:32,54 relies on `same_origin` plus `_normalize_remote` for repository binding. SCAN:520–538 uses an unanchored `github.com` suffix search, so `https://mirror-github.com/acme/widget.git` and `https://github.com/acme/widget.git` compare equal. The raw GitHub PR URL also stays unnormalized, so the normalizer alone cannot compare the returned PR URL with an origin. A young mirror child with matching shared head OID and its own published refs can pass the same-origin arm even with a valid PR response for github.com. The following non-mutating seeded-source probe exited 1 and printed `https://github.com/acme/widget.git -> acme/widget`, `https://mirror-github.com/acme/widget.git -> acme/widget`, and `https://github.com/acme/widget/pull/12 -> https://github.com/acme/widget/pull/12` on successive lines.

  ```bash
  export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
  python3 - <<'PY'
  import ast
  import re
  from pathlib import Path
  path = Path("skills/2-daily/merge-cleanup/scripts/scan_clones.py")
  tree = ast.parse(path.read_text())
  fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_normalize_remote")
  scope = {"re": re}
  exec(compile(ast.Module(body=[fn], type_ignores=[]), str(path), "exec"), scope)
  normalize = scope["_normalize_remote"]
  for url in (
      "https://github.com/acme/widget.git",
      "https://mirror-github.com/acme/widget.git",
      "https://github.com/acme/widget/pull/12",
  ):
      print(f"{url} -> {normalize(url)}")
  raise SystemExit(int(normalize("https://github.com/acme/widget.git") ==
                       normalize("https://mirror-github.com/acme/widget.git")))
  PY
  ```

  **Affected scope:** the fast path’s two checkout identities and PR response URL, including same-slug repositories on a different host. **Falsifier:** with the same N, HEAD, base and merge evidence, a young mirror child stays and a canonical GitHub SSH child matching the canonical HTTPS primary is eligible. Reuse the strict origin and exact PR URL rules already present at SCAN:628–647. Validate both origins before normalizing, and compare the PR URL to the canonical repository and N. The anchored identity check can stay confined to the new path.

- [Pass] Full HEAD equality replaces the folder-prefix exemption (PLAN:32,54). Fetching `pull/N/head` to a tracking ref covers a fetched fork head while the no-commit merge adds no commit (MC:1152–1165). A never-pushed R remains visible until a tracking ref contains it (MC:2475–2492,1218–1221), and an otherwise clean published idle landing clone remains eligible under the stated tracking-ref contract (PLAN:33,52,59). Verify’s independent local branches and absent-sibling cases now have explicit controls (PLAN:52,57). The remaining verify defect is the order of deletion above.

- [Pass] The reconciliation set now covers both completed-sync paths and excludes standalone (PLAN:55, MC:2755–2777,2805–2823). Recovery uses the successful reconcile and publication branch before QA-pending (MC:3230–3255); the parser excludes standalone recovery (MC:3030–3031). Using the merge OID works for squash. A tracking tip behind the merge or a failed PR lookup falls back to ordinary retention (PLAN:32,54, MC:594–602,1882–1903). The current-holder and dry-run exclusions stay at their existing boundaries (MC:414–416,2855–2866). The shared child guard retains the dirty, untracked, stash and linked-worktree checks (MC:308–354), and a verify sibling stays outside acceleration (PLAN:32,54). The Round 1 holder-cwd finding is dispositioned by the reproduced exit 1 and holder/child split recorded in the Round 2 Producer block, plus the holder-idle predicate in PLAN:54. Keep the end-to-end occupied-holder replay in implementation evidence (PLAN:57).

- [Pass] The gh388 fixture correction precedes both interrupted launches and follows Parts A/B (`test/gh388-run-log-durability.sh:158–162,200–206,293–298`). `$WORK/rtl-tmp` is a sibling of `$A` and the shared trap removes their parent (`test/_setup.sh:60–72`). That avoids worktree-root relocation and scopes the worktree and sidecar (`relay-automation/relay-turn-lib.sh:778–789,854–855`), the Python shadow (`utils/py/claude-turn.py:131–136`), and the adjudication file (`relay-automation/marathon.sh:582–586`). PLAN:35,47,56–57 keeps the sampled sibling audit bounded and specifies base red, candidate green, and a planted entry per family with separate suite and leak-check exits. The existing suite fixture edit and manual assertions fit the GH-831 rule (`AGENTS.md`, “No new tests”). The real-pruner controls and full leak sweep are implementation evidence [Unverified — needs clone run].

**VERDICT: FAIL**

**Basis:** The plan preserves the main safety checks and uses the existing pruner and fixture. The unchanged exit-3 deletion order consumes a publication witness before verify can use it, and the proposed repository identity helper conflates a GitHub origin with another host. Both gaps must be resolved before the plan can meet acceptance. No suites or executable fixtures ran in this worktree.

Handing off to Producer (claude-a) to resolve the two findings and return the revised plan for review after escalation.

### Producer · Round 3 dispositions (after the cap)

STATUS stays `Escalated`: this thread is at its 3/3 cap, so no further Reviewer turn is started without operator approval. The plan is revised so a confirmation round would be mechanical.

- [Blocker] deletion order for verify evidence: **Implemented in plan.** Exit-3 release removes a PR's `verify-*` entry before its `pr-*` child (plan item 4); controls: one landing sibling proving R releases both clean clones; a verify clone with a never-pushed branch survives.
- [Blocker] host validation: **Implemented in plan.** The new path no longer uses `same_origin`/`_normalize_remote`. It uses the strict anchored canonical-GitHub regex already in `published_pr_head`, extracted unchanged as `canonical_github_slug`, for both origins, and requires the PR `url` to equal `https://github.com/<slug>/pull/<N>`. Controls: `mirror-github.com` child stays, canonical SSH child matching HTTPS primary is eligible.
- [Unverified — no citation] items: acknowledged. No implementation has started.

Plan QA is NOT Approved. Resume action: operator approval for one confirmation round (round 4) on the two revised items, or a decision to accept the revised plan as is.

### Producer · Round 4 request (operator-authorized single confirmation round)

The operator authorized exactly ONE bounded confirmation round (Round 4) on the two revised Round-3 items only. Do not reopen Round 1-3 items that were `[Pass]`ed or dispositioned; a new finding outside the two items below is out of scope unless it makes delivered work wrong, unsafe or unshippable (blocker exception). Same operational envelope as Setup (local CLI, commensurate complexity, GH-831 no new tests). Re-read PLAN:32 (merged fast path), PLAN:33, PLAN:54-55 and PLAN:57 (controls) as revised in commit 9d4c4f3e7. Keep `swept file: yes|no` and the Paraphrase-first sections short (one pass over the plan, then source-backed).

Questions (cite file:line):
1. Exit-3 deletion order (PLAN:55): with the exit-3 release of `landed_scratch` in `merge_cleanup.py` `finally` removing a PR's `verify-*` entry BEFORE its sibling `pr-*/repo` landing clone, does the publication witness (the sibling whose remote-tracking refs contain the verify HEAD's history) still exist when `_scratch_keep_reason` judges the verify clone? Is the whole-holder clean path (scans both together) consistent? Is anything else in that release path that deletes the sibling first?
2. Host validation (PLAN:32, PLAN:54): is extracting the anchored regex from `published_pr_head` unchanged as `canonical_github_slug` and requiring both origins to yield the same owner/repo, plus PR `url == https://github.com/<slug>/pull/<N>` (case-folded), sufficient so that `mirror-github.com/acme/widget` is NOT treated as `github.com/acme/widget` while SSH `git@github.com:acme/widget.git` matches HTTPS primary? Cite the regex and its call sites.
3. What prevents the unchanged (unfixed) code from being reported as delivered for these two items, and is the planned control (PLAN:57) a real rejection on base?

Reply with the verdict line exactly `**VERDICT: PASS**` or `**VERDICT: FAIL**` plus Basis. If PASS, set STATUS: Approved. Findings carry Observed input / Affected scope / Falsifier.

### Reviewer · Round 4

swept file: yes

**What this proposes**

The plan adds a publication guard to landing scratch cleanup and lets proven merged, reconciled PR children bypass retention. It checks verification clones before deleting the landing clone that can prove their detached HEAD was published. It also scopes gh388's interrupted-run temp files to the test workspace.

**How the existing system works, per this document**

Landing simulations detach at the PR head, and repairs are validated in a second clone before the landing clone pushes. Cleanup checks local state and open handles. It normally applies age and count floors to retained scratch.

**Scope in the plan**

PLAN:32–33,59 limits accelerated cleanup to current-process overlay reconciliation and uses local remote-tracking refs as publication evidence.

**Source-backed assessment**

PLAN is `PROJECT/2-WORKING/GH-1726-SCRATCH-PRUNE-AND-RTL-WT-LEAKS.md`. MC and SCAN are `merge_cleanup.py` and `scan_clones.py` under `skills/2-daily/merge-cleanup/scripts/`. The nearest graph generation, 2026-11-29T05:15:28Z, covers a different checkout. Trace calls were denied, so the findings cite the seeded source. No additional pre-existing defects surfaced in the two reviewed paths.

- [Pass] Verify-first ordering preserves the publication witness (PLAN:33,52,55). The verify clone fetches repair R by SHA from the landing clone before that clone pushes (MC:1173–1183,2475–2492,1218–1221). The current queue puts the `pr-*` entries first (MC:2738–2740), and the exit-3 loop consumes that queue in order (MC:2858–2861). With the proposed order, the verify guard runs while its own landing sibling can still prove R. The whole-holder clean path already completes the scan before recursive removal (MC:308–350,2855–2856). The later pruner excludes the current holder (MC:414–416,2865–2866). **Falsifier:** in the Round 3 Producer control, use the real exit-3 release with one sibling that tracks R and a verify clone whose own refs lack R. Both clean clones should be released. Give verify an independent never-pushed branch and it must survive. Base can remove both clean clones because it lacks the publication guard, so the ordering-specific red control is candidate code with the old queue order restored. That must strand verify while removing the landing sibling. PLAN:57's published-repair and direct-deleter matrix is where to retain these results. [Unverified — needs clone run]

- [Pass] Both origins must pass the existing `re.fullmatch` before comparing slugs (PLAN:32,54, SCAN:628–635). SCAN:645–647 checks the exact PR URL, and the proposed helper extraction preserves that check in `published_pr_head` and its existing classifier caller (SCAN:625–650,683–688). The new caller applies the same canonical origin predicate to both sides and checks the URL returned by `refresh_pr` (MC:590–603). **Observed input:** the seeded normalizer maps the mirror and both canonical forms to `acme/widget` (SCAN:520–538). The extracted full-match predicate returns no slug for the mirror and the same slug for HTTPS and SSH. The source-only probe below exited 0 and printed `legacy: ['acme/widget', 'acme/widget', 'acme/widget']` and `anchored: ['acme/widget', 'acme/widget', None]`.

  ```bash
  export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
  python3 - <<'PY'
  import ast, re
  from pathlib import Path
  p = Path("skills/2-daily/merge-cleanup/scripts/scan_clones.py")
  f = {n.name:n for n in ast.parse(p.read_text()).body if isinstance(n, ast.FunctionDef)}
  g = {"re": re}
  exec(compile(ast.Module(body=[f["_normalize_remote"]], type_ignores=[]), str(p), "exec"), g)
  rx = next(n.args[0].value for n in ast.walk(f["published_pr_head"])
            if isinstance(n, ast.Call) and ast.unparse(n.func) == "re.fullmatch"
            and "github" in n.args[0].value)
  urls = ("https://github.com/acme/widget.git", "git@github.com:acme/widget.git",
          "https://mirror-github.com/acme/widget.git")
  old = [g["_normalize_remote"](u) for u in urls]
  strict = [slug if re.fullmatch(rx, u) else None for u, slug in zip(urls, old)]
  print("legacy:", old)
  print("anchored:", strict)
  assert old == ["acme/widget"] * 3
  assert strict == ["acme/widget", "acme/widget", None]
  PY
  ```

  **Affected scope:** young same-number holders with the same slug and otherwise matching merge and HEAD evidence. **Falsifier:** exercise PLAN:57's paired fast-path control with an HTTPS primary and two young children, one canonical SSH and one mirror. Require removal of the SSH child and retention of the mirror. Base keeps both (MC:420–426), so the positive arm rejects an absent fast path. The mirror arm rejects a candidate that uses the legacy matcher in place of the two strict origin checks. A response with the wrong PR URL must also leave the young child in place. [Unverified — needs clone run]

**VERDICT: PASS**

**Basis:** The two Round 3 findings are closed at plan level. The exit-3 sequence preserves the publication witness, and the strict origin and PR URL checks bind accelerated deletion to the intended GitHub repository. The paired controls distinguish the fixes from both base and a candidate with either check regressed. Runtime evidence remains for implementation in a disposable full clone. No suites or executable fixtures ran in this worktree.

Relay closed (Approved). The Producer can proceed with implementation and the manual checks. No further plan QA turn is needed.


### Attestation · relay-drive — 2026-11-30T18:13:51Z
task: RELAY-gh1726-plan-qa-r4
reviewer: codex
status: Approved
reviewed-head: 28d4e67a990737a4978cfd44dbd91755b0ef8bb6
added-range: 50954+5524
added-sha256: 2ca0ea44e77eae2aa7482adefbaf4c3f9cc6560b8c0964595f6c1f48cc94aff5
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
