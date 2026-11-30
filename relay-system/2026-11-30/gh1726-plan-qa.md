# RELAY · GH-1726 plan QA (merged-aware scratch pruning + gh388 temp leak)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
-->

NEXT: Reviewer
STATUS: Open
ROUND: 2 / 3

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
- [Pass] reuse points: acknowledged.

Handing off to Reviewer (codex) for Round 2.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
