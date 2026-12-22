---
name: merge-cleanup
description: "Consolidate multiple Git worktrees and clones of a repository into a single clean checkout, safely merge associated PRs in topological dependency order, optionally run the caller-owned Slow Path AI recipe mode for 'hold: slow-path' PRs under the target repo's policy, document landing batches of two or more PRs as a script-maintained GitHub issue (merge sequence, problems, ad-hoc fixes, regression sweep, post-deployment carry-overs — also echoed in chat), reconcile post-merge governance state (PDDA and RELEASES DB), and safely remove leftover worktrees/clones without data loss or interrupting active sessions. Strictly complies with WORKTREE-SAFETY.md."
---

# /merge-cleanup — Worktree Consolidation, PR Sequencing, and Safe Teardown

`merge-cleanup` consolidates multiple active Git worktrees and clones of a repository into a single clean primary checkout, determines optimal topological PR merge sequences, executes GitHub PR merges, triggers post-merge PDDA & RELEASES DB reconciliations (the RELEASES DB is the Product Release System, PRS; [definition](https://github.com/HiQS-Labs/XYZ-forge/blob/development/HOW-TO-USE.md#glossary--the-five-terms-youll-hit-first)), and safely tears down disposable worktrees/clones without data loss or active process disruption.

Strictly adheres to [`WORKTREE-SAFETY.md`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/WORKTREE-SAFETY.md) and [`AGENTS.md`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/AGENTS.md).

---

## Recite this — verbatim, as the first thing in your first response

> **Merge-Cleanup Discipline:**
> 1. **Verify primary landing readiness (Phase 0).** Confirm the primary on-disk checkout is clean, on the resolved integration branch (`development` by default), and ready to fast-forward before any remote action.
> 2. **Inventory checkouts & protect active sessions (Phases 1–3).** Scan worktrees and task clones across safe roots; preserve any checkout with active file handles, driver locks, `.tick` claims, or recent edits (10m/60m recency ladder).
> 3. **Sequence PRs & pre-gate conflicts (Phases 4–5).** Fetch open PRs into a topological DAG to prevent file collisions; pre-simulate landings and resolve disjoint ledger/doc conflicts.
> 4. **Merge & reconcile governance (Phase 5).** Merge using the project policy in dependency order, fast-forward primary checkout (`git merge --ff-only`), and execute post-merge reconciliation (`wave_reconcile`, `releases_app check`, `pdda.sh`).
> 5. **Safe teardown & status confirmation (Phase 6).** Deregister worktrees via canonical git protocol, move clean disposable clones to Trash, prune dangling skill symlinks, and confirm all PRs are landed.
> 6. **Document and sweep qualifying batches.** When the sequenced queue holds **two or more PRs**, the script opens the `merge-batch` GitHub issue **before the first merge** with the planned order, keeps its outcomes and sweep inputs current, and executes the local regression sweep by default on clean runs (unless opted out via `--no-auto-sweep` or deferred). Exits **0** on clean automated sweep, or **4** (landed, QA pending) when sweep is deferred, reports findings, or is opted out until a sweep verdict covering those landings is recorded (the automatic sweep stores one, or use `--record-sweep <file> --batch <id>`; a batch whose automatic sweep already stored `findings` is not recordable, #1776). You fill the caller sections (problems, ad-hoc fixes/pivots, findings), transcribe each merged PR/issue's **post-deployment carry-over items** into the issue **and** the end-of-run chat summary, verbatim and unchecked.
>
> 7. **Chain the post-merge review.** After verified landings (exit 0 or 4), run the report-only regression review [`/review-merged-xyz`](../review-merged-xyz/SKILL.md) (drive-loop step 7) before pre-deployment QA.
>
> **Overall Goal:** All ready-to-merge PRs processed, qualifying batches documented and swept for regressions, and local disk clones and git worktree folders safely torn down when appropriate.

Then begin work.

---

## Conversational Triggers

When the operator speaks naturally:
- `"Run merge-cleanup on this repo"`: Reviews the primary on-disk checkout first (Phase 0), then audits the other checkouts, reports the sequence, and proceeds within the session's authorized PR and cleanup scope. Discovery does not add unrelated PRs to that scope; an explicit audit/dry-run request remains read-only.
- `"Scan all clones and worktrees"`: Runs Phase 1–3 discovery and outputs the status matrix of all worktrees and clones.
- `"Sequence and merge open PRs"`: Reports Phase 0 for the primary checkout first — a PR sequence is not actionable until the tree it lands in can receive it — then determines topological order of open PRs, detects file collisions, and executes policy-selected remote merges followed by wave reconciliation.
- `"Tear down clean task clones"`: Safely removes verified clean, non-active clones and worktrees.
- `"Run merge-cleanup in slow-path AI mode on PR #N"` / `"Run the slow-path AI recipe on PR #N"`: Explicitly opts into the caller-owned **Slow Path AI recipe mode** below under the target repository's own Slow Path policy (never triggered automatically by ordinary `"Run merge-cleanup"` requests).

---

## Prerequisites & Environment Requirements

- **Python**: 3.10 or newer (the post-merge `wave_reconcile.py` chain needs it; README toolchain floor). Older Python is refused at startup, before anything is fetched or merged, except under `--standalone`, which needs only 3.9. Fix: put a 3.10+ `python3` first on PATH.
- **Git**: 2.38.0 or newer. Required for `git merge-tree --write-tree` during landing forecasts (`build_landing_forecast`). If older git (e.g. 2.34.1 on default Ubuntu 22.04 LTS) is installed, merge-cleanup will warn in preflight and error gracefully in merge simulation with an upgrade recommendation (e.g. `add-apt-repository ppa:git-core/ppa && apt update && apt install git`).
- **GitHub CLI (`gh`)**: 2.18.0 or newer. Required for the `headRefOid` JSON field during Phase 4 PR discovery. If an older `gh` (e.g. 2.4.0 from Ubuntu universe) is installed, merge-cleanup will warn during preflight and advise installing the official release from `https://cli.github.com`.
- **Process & Handle Monitoring (`lsof`)**: Used by `inspect_open_handles` to identify active processes holding checkout directories before any deletion. On Linux hosts (including environments running Docker with overlay filesystems), `lsof` can emit warnings about unstatable mounts outside the target checkout (e.g. `lsof: WARNING: can't stat() overlay file system /var/lib/docker/overlay2/.../merged`). `merge-cleanup` safely classifies and filters out warnings for paths outside the repository checkout, while strictly failing closed for any warnings at, inside, or containing the checkout path. Pruning continues to enforce that checkouts with active root-CWD processes or open handles are never removed.


### Two modes: the Forge overlay (default) and `--standalone`

The default mode assumes the XYZ-forge overlay in the repository being landed: `githooks/install.sh` (each landing clone's pre-push gate), the RELEASES ledger (`releases.sql` at HEAD plus `utils/py/releases_app.py`, for the pre-merge ledger gate), `utils/py/wave_reconcile.py` and `utils/pdda/pdda.sh` (post-merge). Any integration branch works: `--integration-branch main` reaches post-merge `wave_reconcile.py` as `--base main` (GH-1876). A consumer that runs the writer from its `.xyz/` overlay needs a re-vendored `wave_reconcile.py` as well as the corrected merge-cleanup, because the writer is taken from the host checkout first, then `.xyz/`. A repository without that overlay cannot land through the default mode.

For such a repository the merge **sequence** needs only `git` and `gh`, and **landing** works when the operator declares `--standalone` on the command line. The declaration is explicit and is never inferred from a missing file (without the flag a landing clone with no installer still refuses). It skips only what needs the absent overlay: the gate-wiring refusal when the clone has no installer, the pre-merge ledger gate, post-merge `wave_reconcile`/`releases_app`/`pdda.sh`/Jog, and B1 (a conflicting PR is **handed off** with its conflicting paths, exit 3). Pushes stay gated: a push from a clone without a proven gate hook is still refused (this includes the local-merge rung, which a standalone run reaches only for a GitHub-`CONFLICTING` PR under policy `merge`), and nothing here uses `--no-verify`. It is refused when the primary contains an overlay file, so it cannot bypass a ledger that exists. It also prints a **STANDALONE PREREQUISITES** block before anything is cloned, keeps the primary clean by excluding `/.tick/` in its own `.git/info/exclude`, and scans only the primary's parent folder (own origin) instead of the fixed default roots; see [`--prefix`](#landing-without-unrelated-checkout-teardown) and `--root` for teardown scope. The default mode reports a missing installer or ledger as `PRE-FLIGHT` warnings before it clones.

[`STANDALONE.md`](STANDALONE.md) has the exact differences, how to read each report, and a **prose runbook** an agent can follow by hand to sequence and land a large queue when Python or the scripts are unavailable.

### Slow Path AI recipe mode — caller-owned pre-landing review & receipt handoff

An explicitly invoked, caller-owned pre-landing workflow for PRs carrying a Slow Path hold label (such as `hold: slow-path`). `scripts/merge_cleanup.py` stays a deterministic Git/GitHub driver — it never calls LLMs and continues to skip held PRs via `HOLD_LABEL_TOKENS`, with one opt-in exception: `--slow-path-receipt N@<head>` lands PR N past its sole `hold: slow-path` label when a receipt comment declares that head (step 3).

1. **Opt-in & repo-policy-first (fail closed):** Enter this mode **only** when the operator explicitly invokes it (e.g., `"run merge-cleanup in slow-path AI mode on PR #N"`). Never auto-enter from ordinary `"Run merge-cleanup"` requests. First read the target repository's own Slow Path policy (`SOP.md` or equivalent governance doc, plus any referenced model-pin table such as `docs/qa/slow-path-panel-models.md`). If the target repository declares no Slow Path AI Panel policy, **stop and report that** rather than inventing one. The target repository's policy is the sole authority for eligibility, Human-Mandatory Floor rules, pilot routing split (e.g., `PR# % 3 == 0`), pinned model families, required CI jobs, lint delta rules, and receipt schema.
2. **Pre-landing staged review & receipt generation (delegated to `review-pr-xyz --super`):** Delegate PR baseline checks (Slow Path markers, required CI `conclusion: success` at exact live head `H`, merge-base lint delta), fail-closed eligibility/route derivation (Human-Mandatory Floor, Human Baseline / Control route, Eligible AI Panel route), the staged 4-family AI review pipeline (Stages 1–3, 4-family seat independence, Model A Focused / Model B Blind, hard evidence standard, Phase 2 §4 fix-delta coverage), escalation tripwires, and posting of the **SHA-Bound Slow Path Receipt** at exact live head SHA `H` to [`review-pr-xyz` Super Mode](../review-pr-xyz/SKILL.md#super-mode-staged-pr-review-and-slow-path-receipt) (which reuses the single canonical Stage 1–3 definition in [`review-code-xyz` Super Mode](../review-code-xyz/SKILL.md#super-mode-staged-4-family-review)). If a valid, fresh `SHA-Bound Slow Path Receipt` at exact live head `H` already exists from a prior `review-pr-xyz --super` run (or human approval / valid non-author override per repo policy), skip re-running review and verify it at step 3.
3. **SHA-bound receipt boundary, freshness invariant, read-only readiness check & driver-enforced landing:**
   - **Driver-checked receipt fields:** The posted `SHA-Bound Slow Path Receipt` comment at exact live head SHA `H` must have first line `SHA-Bound Slow Path Receipt` (a Markdown heading is fine; no trailing text) and carry exactly one line `Head SHA: <H>` with the full 40-hex SHA; `scripts/merge_cleanup.py` checks those two fields and nothing else (the comment also carries the verifiable links/attributions posted by `review-pr-xyz --super`).
   - **Freshness invariant (caller-observed boundary):** Any new commit pushed after a receipt immediately invalidates it (`H2 != H`). Whenever the caller observes a head change at any inspection or handoff checkpoint, refuse handoff for `H2`, keep `hold: slow-path` intact, and require renewed review/verification via [`review-pr-xyz --super`](../review-pr-xyz/SKILL.md#super-mode-staged-pr-review-and-slow-path-receipt) and a fresh receipt covering `H2`. (Enforced at caller checkpoints; does not claim background monitoring after exit.)
   - **Read-only readiness check (zero GitHub/PR/repo-tree or `.tick` writes, while `hold: slow-path` stays intact):**
     1. Run `gh pr view N --json headRefOid,baseRefName,headRefName,mergeable,mergeStateStatus,isDraft,labels,reviewDecision,title` and assert `headRefOid == H`, `isDraft == false`, `mergeable == MERGEABLE`, no standing `CHANGES_REQUESTED`, and no other active hold label or title hold token (`hold`, `wip`, `blocked`, `dnm`) besides `hold: slow-path`. Record `<base>` from `baseRefName`.
     2. Fetch `origin/<base>` and `H`, then run local read-only `git merge-tree --write-tree origin/<base> <H>` and assert exit `0` with a nonempty clean tree OID.
     3. Read live GitHub `closingIssuesReferences` and report the exact expected `--closes <confirmed-set|none>` set alongside the receipt for the human operator's explicit confirmation at landing time — **never** infer consent from PR links.
     - *Limit:* This proves live head match, tree-level clean mergeability, review state, and closure set at inspection time without weakening `scripts/merge_cleanup.py`'s deterministic hold veto; it does not simulate later concurrent base pushes or late human reviews. If any check fails, stop with `hold: slow-path` intact and report the blocker.
   - **Driver-enforced landing (all repositories, overlay and standalone):** Post the SHA-Bound Receipt at `H` (step 2) and **leave `hold: slow-path` on the PR**. Nobody, caller or human, removes an open PR's hold by hand. On the Eligible AI Panel route, with the operator's explicit `--closes` confirmation, run the ordinary dry run and then `--prs N@H --slow-path-receipt N@H --closes <confirmed-set|none> --execute`. On the Human-Mandatory Floor and Human Baseline routes, stop here and hand off: the required human approval comes first, and the human then lands through the same command. The driver (`scripts/merge_cleanup.py`) does the rest deterministically, at the first read, after the mergeability poll and again at final eligibility:
     - it lands only when the PR's sole hold is the label `hold: slow-path` (any second hold label, a look-alike such as `blocked: slow-path`, or a title hold marker refuses), the live head is `H`, and a receipt comment declares `Head SHA: H`;
     - it never merges over a standing `CHANGES_REQUESTED`;
     - it never repairs the PR: a conflicting landing merge, or a PR GitHub reads `CONFLICTING`, is handed off with no B1 repair and no local-merge rung, because either would land something the receipt does not cover;
     - it merges with the hold still on and removes `hold: slow-path` only after GitHub reads the PR `MERGED`, so an interruption leaves the PR held (open) or merged with a leftover label, never open and unheld. If the removal fails the driver warns; removing the label from that already-merged PR by hand is the only manual label edit this mode allows.
   - **Exit 3 from a flagged run is not a repair-ladder handoff.** `slow-path receipt: ...` goes back to receipt and hold revalidation (steps 2-3); `changes requested` goes to the reviewer who requested the changes; a flagged conflict handoff needs a fix on the PR branch and then a new review, a new receipt at the new head and a fresh pin. None of these has a repair record, so do not start the caller decision ladder for them.
4. **Continuation contract boundary:** Ordinary `"Run merge-cleanup"` never enters Slow Path AI recipe mode automatically; Slow Path AI recipe mode never removes `hold: slow-path` from an open PR, never lands a held Slow Path PR without `--slow-path-receipt` at the receipt's head, never pierces the Human-Mandatory Floor, and never weakens `scripts/merge_cleanup.py`'s deterministic veto for a PR the flag does not name.
---

## Project merge policy

Before any caller-owned doc parking or executing cleanup, read the target project's policy:

```bash
python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --primary "$PRIMARY" --show-merge-policy
```

Use the installed script path when running outside Forge. `--primary` selects the policy root;
never read the policy from the harness source or `.xyz/`. This JSON-only mode performs no scan,
GitHub query, or mutation. A nonzero exit stops the run; do not interpret an empty report as disabled.

Maintainers opt in by committing `.merge-cleanup.json` at their project root:

```json
{"preserve_commit_history": true}
```

With preservation enabled, omitted `--strategy` selects `merge`; explicit `squash` or `rebase`
is refused. Merge commits preserve the PR's original commit IDs and ancestry as they exist at
landing; this does not recover commits already rewritten during development. Cleanup verifies
GitHub permits merge commits and refuses when unavailable or unknown, without changing repository
settings or falling back. GitHub branch rules can still refuse a merge.

Missing file/key or `false` keeps the legacy default (`squash`) and permits explicit
`--strategy merge|squash|rebase`. This does not infer conventions from GitHub's allowed methods;
maintainers retain their existing explicit strategy choice. Invalid/unreadable policy, unknown keys,
or a non-boolean value fails closed. No global preference overrides a project's opt-in.

Both cleanup skills use this one resolver. Vendoring alone never enables preservation; recommend
it to maintainers starting a new project and retain existing choices on updates. GitHub's settings
remain an independent control for humans and other tools. Forge opts in through its root file.
Historical squash provenance and all dirty/stash/session/teardown checks remain unchanged. To
change future behavior, review and commit the project setting; never rewrite old history.

The same file declares the repo's batch-sweep cadence as an optional key:
`"qualification": {"full_suite": "promotion"|"per_batch"|"none", "sweep_command": "<command>", "canary_command": "<command>", "wait_for_checks": ["<check name>", ...]}`.
With `promotion`, Forge's classifier picks the gate and a full sweep is deferred to
`sweep_command`. With `per_batch`, `sweep_command` runs in a throwaway clone. With `none`, the
batch issue says the repo has no full suite. `sweep_command` is printed verbatim. An optional
`canary_command` specifies a fast local test command to execute between intermediate batch merges. Canary and automatic local sweep commands run in retained independent full clones, never primary. Command limits are 300s and 900s respectively, plus the separate bounded clone operation (180s). A failed canary stops before the next merge; any deferred issue/doc sync remains explicitly unreconciled until existing recovery succeeds. Merging preserves source branches; checkout retirement remains a separately authorized operation.
An optional `wait_for_checks` names checks the merge waits for even when GitHub reports no required checks (a repo without branch protection). Each named check must pass or be skipped; one that is pending or not reported yet is waited for like a pending required check, then deferred (exit 3); a failing one is not merged. Required checks still apply alongside the named ones.
Without the key, the issue says no sweep command is declared and shows no Forge gate or workflow. An invalid value
fails closed, and `--show-merge-policy` prints the key. A merge-cleanup older than this key refuses
the file ("expected an object with only preserve_commit_history"): update the harness. The globally
deployed skill is a physical copy (Skills Army HQ), not a link to a checkout, so it does not follow
`git pull`; refresh it with `intake.py --apply update merge-cleanup` as soon as this key lands in a
repo it serves. Forge declares `promotion` with its `wave-reconcile.yml` dispatch.

GH-1894 adds one more optional key, `"group_build": true|false`, a strict JSON boolean (the string
`"true"` fails closed). Only `true` lets `--build` publish a group branch and open an aggregate PR;
absent or `false` makes `--build` exit 2 naming the key before any clone or push. A merge-cleanup
older than this key refuses a file that carries it, so keep the key absent until every consumer that
reads the file has been re-vendored. `--show-merge-policy` prints the key only when the file sets it.

GH-1383 adds `"default_landing_plan": "direct"|"local"`, a strict string (any other value fails
closed). With `"local"`, a merging `--execute` run of 2+ PRs that names no `--landing-plan` (and no
`--resume`, `--batch`, `--build` or `--slow-path-receipt`) runs `--landing-plan local`; an explicit
`--landing-plan direct|group` wins. The same re-vendoring caution applies, so Forge's file does not
set it until one real local batch has landed. `--show-merge-policy` prints it only when set.

## 7-Phase Ladder Logic

```
┌─────────────────────────────────────────────────────────────────────────┐
│ Phase 0: Primary On-Disk Checkout (Can It Receive The Landing?)         │
├─────────────────────────────────────────────────────────────────────────┤
│ Phase 1: Discover & Inventory (Identify Checkouts & Roots)              │
├─────────────────────────────────────────────────────────────────────────┤
│ Phase 2: Active Process & Session Inspection (Zero Disruption)          │
├─────────────────────────────────────────────────────────────────────────┤
│ Phase 3: Git Safety & Worktree Verification (Data Loss Prevention)      │
├─────────────────────────────────────────────────────────────────────────┤
│ Phase 4: PR Matrix & Topological Sorting (Dependency-Ordered Landing)   │
├─────────────────────────────────────────────────────────────────────────┤
│ Phase 5: Safe Execution & Post-Merge Reconciliation (Governed Landing)  │
├─────────────────────────────────────────────────────────────────────────┤
│ Phase 6: Safe Teardown (Worktree & Clone Pruning via Git Protocol)      │
└─────────────────────────────────────────────────────────────────────────┘
```

### Landing without unrelated checkout teardown

Use the existing `--prefix` checkout-name substring filter for both the dry run and execution.
Choose a substring unique to the intended task clone, or a value matching no checkout when all
checkouts must stay. Inspect the audit before executing: only matching discovered checkouts can
reach Phase 6; the explicitly named primary is always inspected and preserved. PR selection still
comes from `--prs`, independently of this filter. No extra flag is needed because Phase 6 consumes
that filtered checkout list. This scopes checkout removal only: normal reconciliation and dangling
skill-symlink pruning still run. `--prs-only` is inspection-only and does not land PRs.

### Phase 0: Primary On-Disk Checkout — always first, never by discovery

**Targeted PR-ready retirement exception.** `--retire-published-pr N`
with explicit `--checkout /absolute/task/path` arguments is a separate closeout
mode, not a merge run. It does not scan other checkouts, merge PRs, fast-forward
the primary, write governance or prune skill links. Primary landing readiness is
therefore not required in this mode; its identity/origin and path protection are.
Native linked-worktree removal updates its parent's Git worktree metadata. All
ordinary modes retain Phase 0 unchanged. See the scoped contract below.

**Report the operator's own checkout before anything remote is fetched.** It is the tree every
PR lands in, the tree `git merge --ff-only` runs in, and the tree `wave_reconcile.py`,
`releases_app.py` and `pdda.sh` write to. A run that opens with a PR table has told the operator
about everyone else's work and nothing about their own.

- Inspect the primary **by identity**, not by discovery. It is listed because it is the primary —
  never because a `SAFE_ROOTS` walk reached it or its directory name matched `--prefix`. A primary
  outside those roots, or under a non-matching prefix, used to vanish from the audit entirely
  while Phase 5 went on merging into it.
- Report and gate on five facts: current branch vs the integration branch (`--integration-branch`,
  default `development`), working-tree cleanliness, an unfinished merge/rebase/cherry-pick, local
  commits on the integration branch that `origin` does not have, and positive ancestry proof that
  HEAD can fast-forward to `origin/<integration>`.
- **Readiness is affirmative.** Every fact must be positively established; a git query that *fails*
  is unknown state, never a pass. A checkout with no `origin/<integration>` at all is not ready,
  because the landing target cannot be resolved.
- The branch that is checked is the branch that is landed. `--integration-branch` threads through
  Phase 0 and the fast-forward alike.
- **Unpushed commits on the integration branch are a blocker, not a note.** A squash-merge landing
  skips them silently, which is how local work is lost. The caller may first park eligible
  documentation commits under the policy below, then re-establish readiness; the CLI never skips this gate.
- Not ready is a **refusal**, reported before the PR matrix and enforced before the first mutation.
  It covers zero-PR cleanup, teardown-only cleanup, and `--reconcile-pr`; none may silently defer
  the primary checkout to the operator after reporting success.
  Read the entire Phase 0 verdict. Save the full dry-run output and never pipe it through head/tail.
  Report all blockers and one combined remediation in one message. The footer repeats the verdict.
  Stashes and behind-only counts are advisory for landing; the audit counts refs separately.
  `--allow-unready-primary` overrides the refusal deliberately; the blockers are only printed (Phase 0 report, dry-run footer, pre-merge recheck); no batch or attempt record stores them.
- The verdict is **re-established against the live remote** immediately before the first merge, so
  a stale cached `origin/*` cannot certify a tree that has since diverged. A refresh that *fails*
  is itself a refusal — re-checking against the cache the fetch could not update would certify
  stale evidence as current.
- **Every PR's base must be the checked integration branch.** Phase 0 vouches for one branch only;
  a PR based elsewhere would land in a tree whose readiness was never established, so the run
  refuses rather than merging it.
- Uncommitted intake docs or captures in the primary are their own commit or a park — they do not
  ride along in whatever PR happens to be open.

```bash
python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --primary . --scan-only   # Phase 0 + audit
```

Phase 0 runs in every mode of the orchestrator. The standalone helpers below
(`scan_clones.py`, `toposort_prs.py`) do **not** perform it — reach for `merge_cleanup.py` when
the answer will inform a landing.

### Committed documentation parking — caller-owned before executing Phase 0

For an executing merge-cleanup request, handle documentation-only unpushed commits before
invoking the strict CLI readiness gate. Audit/dry-run requests only report this option.
Parking preserves work for later review; it never qualifies it for integration or teardown.

1. Inspect the primary first and refresh `origin/<integration>` successfully. Enumerate the
   complete local-only commit range, not just its final net diff. Require a non-empty result
   and successful inspection of every changed path in every commit, including both rename
   sides and deleted blobs. Require documentation/session-transcript purpose; only `.md`,
   `.markdown`, `.txt`, and `.rst` ordinary, non-executable UTF-8 text files with no NUL bytes
   qualify. Inspect both old and new blobs where present; a text suffix alone is insufficient.
   Code/config/ledger files, binary data, symlinks/submodules, mixed or unknown history retain
   the existing preserve/handoff rules; a code edit followed by a revert never qualifies.
2. Before publication, verify the origin push destination matches the fetched repository and use
   its freshly fetched integration ref. In the candidate checkout's context run
   `python3 <harness>/skills/2-daily/merge-cleanup/scripts/scan_clones.py --check-transcript-parking "$CHECKOUT" --integration-branch "$INTEGRATION" --parking-tip "$TIP"`
   with the exact candidate commit OID. On refusal or unknown visibility, do not publish. Offer a
   verified local bundle/ZIP, a renamed local preservation branch, integration recreated from
   origin when safe, and an entry in the existing temp-docs ledger with the local ref, backup and
   verification. Get the operator's decision before changing refs. A passing precheck cannot
   detect all sensitive content, including indirect identities or files outside transcript roots.
   Keep the checkout quiescent, and repeat the check if the candidate or baseline changes.
   For eligible material, preserve the exact tip under a unique local `temp-merge-cleanup-<date>-<short-sha>` branch
   and publish it to the same `origin` under that name. An existing name is reusable only at
   the identical SHA; otherwise choose a new unused name. Use a creation-only remote-ref
   lease for a new branch (expected remote ref absent) with the inspected OID as the push source.
   Never force-replace an existing ref.
   Verify the origin branch SHA equals the saved tip. Publication failure blocks continuation
   without changing the source branch or working tree. Retain existing preserve refs/stashes.
3. Before continuing, save an unchecked item in session memory/checklist, durably backed by
   `<primary>/.tick/merge-cleanup/<owner>-<repo>/temp-docs.md` (append on resume). Include the
   source checkout/branch, exact tip and integration baseline, remote branch URL, commit/file
   summary, publication verification and pending disposition. This is a remote branch backup,
   not `git stash`; no PR is opened or merged for it automatically.
4. If the blocked integration branch itself carried these commits, only after verified
   publication and the durable record, apply existing working-tree/session/claim/worktree
   safeguards: preserve its local branch by renaming it and recreate a clean tracking
   integration branch from live origin with the sandbox guard. Never reset, discard files,
   clear another session's claims, or bypass readiness. Dirty/active/dependent state stays
   protected. Re-run Phase 0; proceed with the already-authorized PR sequence only when ready.
5. After the merge sequence, revisit every unchecked temp item, including resumed runs.
   Report branch links, commit/file summaries and overlap with current integration; record
   whether it is still pending or already covered. Offer keep, selectively recover via a
   reviewed PR, or discard for the operator to decide. Never auto-merge, auto-delete branches,
   mark disposal complete, or tear down source checkouts merely because the backup is pushed.
   Include the overview in the final chat and qualifying batch issue even on a stopped run.

### Phase 1: Discover & Inventory
- Always includes the primary checkout from Phase 0, then locates further candidate repositories under `SAFE_ROOTS` — `~/Documents/GH Repos`, `~/agent-workspaces`, `~/Documents/agent-workspaces`, `~/marathon-clones` (where `/jog`, marathon flows and older `/start-task` runs create task clones). Under `--standalone` (and no `--root`) only the primary's parent folder is scanned, origin-filtered, and the fixed roots are not. Without `--root`, the scan also walks the primary's parent folder, where task clones sit beside the primary, unless that folder is a `NEVER_DELETE` root. From that folder it inspects only checkouts whose `origin` matches the primary's, and only those become removable there; an unreadable origin never matches. When that folder is itself one of the listed roots, it is scanned exactly as before. The Phase 1 header prints the roots scanned. The fixed list in `scan_clones.py` is the list in `WORKTREE-SAFETY.md` §16.1; a test pins the parity.
- Evaluates component-aware containment (`_within(child, parent)`) and refuses `NEVER_DELETE` protected roots (`$HOME`, `~/Documents`, `~/Desktop`, `/`).
- Distinguishes **Linked Worktrees** (`.git` is a file with pointer `gitdir: ...`) from **Standalone Clones** (`.git` is a directory).
- Uses `git worktree list --porcelain` to determine parent-child relationships.

### Phase 2: Active Process & Session Inspection
- Checks driver locks: `.git/relay-driver.lock` (or vendored `.relay-driver.lock`) and validates holder PID liveness via `kill -0 <pid>`.
- Checks `.tick/` active claims through the **event log fold**, never `STATE.md` (a derived snapshot): `tick claims --json` with `TICK_REPO_ROOT` pinned to the coordination root (a linked worktree's is its parent clone's). Any claimed task → `ACTIVE_TICK_CLAIM` naming task and agent; a `.tick/locks/` entry of any shape counts; `tick` missing, failing, or an events directory that is missing/unreadable → `PRESERVE_UNVERIFIED_SESSION` naming why (`decisions/2026-09-09-tick-claims-verb.md`).
- Checks live file handles via `lsof -F pcn +D <checkout>` from a CWD outside it. Three outcomes, because `lsof +D` exits 1 whether idle or held: a normal exit with code 0/1 with empty stderr (or only tolerated benign warnings about unstatable unrelated filesystems such as Docker overlay2 mounts, plus companion disclaimer) is a complete enumeration (matches → `ACTIVE_PROCESS` naming PIDs and commands, none → verified idle); a signal-killed/timed-out/absent `lsof`, or any related or unclassified stderr line (`WARNING: can't opendir`, `WARNING: can't stat`), fails closed as incomplete → `PRESERVE_UNVERIFIED_SESSION` naming the warning.
- **Activity Window Ladder (10m + 60m Recency Detection):** Inspects non-ephemeral file modification timestamps (`mtime` ignoring `.git`, `node_modules`, `.venv`, `.DS_Store`, and `*.sqlite-wal`/`*.sqlite-shm`) to classify:
  - **`ACTIVE_WRITING`** ($\le 10$m): In-progress active editing.
  - **`RECENT_IDLE`** ($10\text{m} - 60\text{m}$): Paused session, recent edits.
  - **`DORMANT`** ($> 60$m): Zero file modifications in over an hour.
  - When open file handles are detected on a `DORMANT` checkout, `ACTIVE_PROCESS` is annotated with `(Dormant handle: 0 files modified in >60m)` to distinguish idle background handles from active editing.
- Honors explicit user exclusion patterns (e.g. `--exclude gh427`) for the checkout scan and teardown only. `--exclude` is never a PR filter: which PRs land is the `--prs` allowlist.

### Phase 3: Git Safety & Worktree Verification
- **Dirty status:** reads the complete NUL-safe `git status --porcelain -z --untracked-files=all` and names **every** file in the disposition. There is no regenerable-artifact allowance: `harnesses.db` carries invocation data, `*.db.bak` may be the last pre-rebuild copy.
- **Stashes:** Asserts `git stash list` is empty (0 unpopped stashes).
- **Landed vs unlanded refs, by provenance (A.2):** after a verified `git fetch origin <integration-branch>`, every local ref tip — all `refs/heads/*`, detached `HEAD`, any local-only ref — must be either (1) reachable from `origin/<integration-branch>`, or (2) the exact `headRefOid` of a **MERGED** PR (base = integration branch, `gh pr list --state merged`, remote identity bound to the clone's `origin`) whose merge commit is reachable **and** whose landed content equals the branch's — per-path blob ids and modes from `git diff --raw --full-index`, so whitespace and binaries count. Anything else is `PRESERVE_UNPUSHED` naming the ref, the commit and the reason (no merged PR; content differs from PR #N; lookup unavailable). Squash merges no longer read as "unpushed forever"; a changed conflict resolution or a commit after the PR head still preserves. `git cherry` is never an authorization input.
- **Completion Confidence & Agent Follow-up (Medium Scan Ladder):**
  - **Medium Scan:** Inspects commit logs for QA attestations (`relay-drive: attest ... approved`, `status — final QA approved`, `LGTM`, `QA approved`), working tree cleanliness, and PDDA task checklists under `PROJECT/2-WORKING/`.
  - **Deep Scan Escalation:** If unlanded commits exist without QA attestation, marks confidence as `MEDIUM` and recommends a deeper scan. The deeper scan is [`/merge-cleanup-deep`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/3-weekly/merge-cleanup-deep/SKILL.md): it consumes this skill's `scan_clones.py --json` audit, zips every preserved checkout to a dated backup, fans out ≤3 read-only sub-agents by branch family, and returns PR-WORTHY / SUPERSEDED / NEEDS-OWNER / ABANDON-CANDIDATE verdicts with the deciding evidence; disposable checkouts come back here for Phase 6 teardown. `/recon` or `/debug-mantra` remain the tools for a single clone's conflict.
  - **Agent Follow-up:** Identifies the owning agent (via `.tick` claim, author/co-author, or PID command name) and provides actionable follow-up guidance.
- **Canonical GitHub Issue Marker (`--marker`):**
  - Resolves linked canonical issue (via branch name, directory name, or commit log regex) and formats a structured status checkpoint comment to post to GitHub.
- **Worktree dependencies:** Verifies no other linked worktrees point to a clone before marking it disposable.
- **Every safety query fails closed (A.5):** a non-zero or unparseable `git status`, `stash list`, `worktree list`, `for-each-ref`, `fetch`, `tick claims` or `lsof` → `PRESERVE_UNVERIFIED_QUERY` / `PRESERVE_UNVERIFIED_SESSION` naming the query. No result is ever defaulted to "none".

### Phase 4: PR Matrix & Topological Sorting
- Runs only after Phase 0 has reported. The PR sequence is advice until the primary can receive it.
- Fetches open PRs via GitHub API (`gh pr list`). The discovery call is bounded in time and retried on transient network failures: a FAILED discovery is an error, never an empty queue — after three transient retries it exits 2 before Phase 6, because rolling into teardown on a false "no PRs" would report success while the queue was silently skipped.
- Extracts explicit dependency references (`depends on #N`, `blocked by #N`, `after #N`) as **hard** edges. A **stacked base** (a PR whose base branch is the head branch of another open PR in the same repository, never a fork's and never a PR whose base is the integration branch itself) is a hard edge too: it cannot land on the integration branch before its base PR does. A dry run previews such a child as `would be retargeted ... once that PR lands`; `--execute` retargets it when its base lands.
- Analyzes touched file sets to detect unannotated file collisions and orders shared-file PRs chronologically as **soft** edges: they decide sequence only, never eligibility.
- Builds a Directed Acyclic Graph (DAG) and computes topological merge order.
- **`--prs` allowlist.** The PRs a run may land are fixed when it starts, never discovered at merge time:
  - A merging `--execute` (anything but `--teardown-only`, `--scan-only`, `--prs-only` or `--reconcile-pr`) without `--prs N[,N...]` exits 2 before any mutation.
  - The dry run with `--prs` pins each listed PR's head SHA to `.tick/merge-cleanup/<slug>/selection-<integration>.json`. It refuses to pin (exit 2) if a listed PR is not open or is a draft. It also prints the same pins as `Pinned for --execute: --prs N@sha,...`. A dry run from an unpinned `--primary` writes no selection file and prints only that line; a forecast's pass-1 list then carries the same inline `N@sha` heads (GH-1797, see *Jog post-merge completion*).
  - An entry may carry its own pin as `N@sha` (7-40 hex; a prefix is enough). Such an entry needs no record, so the printed line can be passed to `--execute` from another checkout. A bare `N` needs the dry run's record.
  - `--execute` with the same `--prs` refuses (exit 2, before any mutation) if there is no pin, if it names a PR the dry run did not, or if a listed PR closed, went draft, or moved off its pinned head. `--prs` may narrow the pinned list (drop PRs that already landed on `--resume`), never widen it.
  - Every open PR is still sequenced so dependency edges stay visible. Unlisted PRs are logged `not in --prs; not sequenced` and never merged, and B1 repairs touch only listed PRs. A listed PR with a hard dependency on an unlisted one is deferred, and an executing run then exits 3. The same exit 3 applies when a pinned PR closes or merges between the startup check and Phase 4.
  - Stacked-PR base retargeting still covers unlisted PRs, because it protects them; it does not merge them.
  - After Phase 5 the script asserts merged ⊆ `--prs` (exit 2 otherwise). The batch issue renders the pinned list.
  - A dry run without `--prs` previews every open PR and pins nothing.

### Required checks and pinned heads (Phase 5 gate)
- Before each merge the script reads `gh pr checks <n> --required --json name,bucket`. `pass`/`skipping` proceed, and so does gh's "no required checks reported". Failing or cancelled checks mean the PR is not merged (exit 3).
- While required checks are pending, the script re-reads them every `MERGE_CLEANUP_CHECKS_POLL_S` (default 30 s) for up to `MERGE_CLEANUP_CHECKS_WAIT_S` (default 1800 s). Still pending after that defers the PR (exit 3), and so does an unreadable answer. It never merges on a guess. A dry run only reports the check state; it does not change its exit code.
- **Gate toolchain probe before a repair slot.** Before reserving a B1 repair slot, an executing run runs the landing clone's `validate.sh --print-mode` (the pre-push gate's own toolchain check, under the PATH the push will inherit, no suites). A blocking toolchain fault (wrong interpreter, missing modules) defers that PR: exit 3, the fault named, **no slot spent**, the queue continues and its hard dependents wait. The gate itself selects the prepared test venv when it passes the same probe, so a fault means that venv is missing or failing too: put the right interpreter first on PATH and re-run. A clone without `validate.sh`, or a probe that cannot answer, skips it, and the pre-push hook stays the enforcing authority. The probe is conservative: a push whose hook route would have skipped `validate.sh` can still be deferred. The dry run warns about the primary's toolchain only (advisory).
- At final eligibility the live head must equal the dry-run pin. A B1 repair pushes a new head. When that head is the one this run pushed and nothing else moved it, the run waits for its checks (required checks, plus any `wait_for_checks`) on that exact commit. If the pre-repair head reported required checks, "no required checks" on the new head counts as not registered yet and is waited for. When they pass, the run re-checks the head, re-pins it (the selection file and the batch allowlist), and lands it in the same run. Checks that fail, stay pending past the wait or never register, or a head another push moved, defer it as before: re-run the dry run to re-pin, then `--execute` again.
- A dry run that reaches a B1-repairable ledger conflict logs B1's preview and continues with the next PR, so the whole batch is previewed.
- Every landing strategy requires `--closes N,M|none` to exactly confirm the union of all selected PRs' GitHub `closingIssuesReferences` (body keywords and manual links), printed as canonical `owner/repo#N` identities even with no commit closers. Use the set explicitly confirmed by the operator in this session; do not infer consent from PR links or copy the printed set into the flag as consent. Reuse that confirmation only while fresh reads still equal it. Bare numbers mean this repository; use qualified identities for foreign links. Missing, malformed or mismatched confirmation refuses; correct accidental links in the PR body and rerun preview. Links are re-read at preview, execute, immediately before direct/local publication, group decision and the final `--check-closers` check; a body edit can require renewed confirmation without changing the head SHA. Group callers run the final check immediately before publication. The read and GitHub publication are not atomic.
- For merge-commit landings, preview reports any new commit that uses a closing keyword (any of the nine forms, keyword and reference on one line, no code stripping) for an issue the PR does not link for closure. The commit-authorization set is the PR's `closingIssuesReferences` in this repository (description keywords and manual links; a title keyword does not authorize); a failed or malformed lookup refuses. Execute checks the original head before reserving a B1 repair and the repaired, validated head against the refreshed PR text before either integration rung publishes; a closer carried only by the repair commit is therefore stopped before integration but not before the PR-branch push (parked: `PARKED/GH-1785-b1-prepush-repair-oid.md`). The local-merge rung also checks the exact candidate before pushing. To proceed after a refusal, link the intended closure in the PR description (or reword the commit) and preview again to pin the new head; GitHub's links can lag a description edit by a few seconds. `Refs #N` is an ordinary reference.

### CI-heavy repositories: plan merge groups before qualification (GH-1066)

Prefer a few coherent landing groups over repeatedly repairing, pushing and fully testing
one PR at a time. This is caller-owned planning, not a new driver mode or a gate bypass.
Use the existing batch issue for qualifying queues; smaller queues use the run summary.

#### Required Landing Decision Checkpoint

For queues of 3 or more PRs, `--execute` strictly requires an explicit landing decision before any mutation occurs:
- `--landing-plan direct|group`: choose direct sequential landing or grouped candidate landing.
- `--landing-reason "<justification>"`: non-empty, non-whitespace explanation for the choice.

**Refusal (Exit 5):** If `--execute` is run on 3+ PRs without `--landing-plan` and `--landing-reason`, `merge_cleanup.py` halts immediately with **Exit 5** before modifying any git refs (no deletion of `REBASE_HEAD`), before fetching remote refs (`refs/FETCH_HEAD`), before posting `--marker` comments, and before creating batch records or issues.

**Behavior by Plan:**
- `--landing-plan direct`: Records the decision and reason in the local batch record and proceeds through sequential landing and reconciliation (Phase 5).
- `--landing-plan group`: Records the decision and reason in the local batch record and `merge-batch` issue, outputs the candidate execution checklist (freeze, sequential fold, adversarial preflight, single landing PR), and exits cleanly (**Exit 0**) without executing remote merges or checkout teardowns.
- `--resume`: Reuses a previously recorded landing decision without prompting if the batch record holds a plan for the identical PR set. If the queue membership changes or no plan was recorded, the checkpoint is re-enforced.
- **Small queues (<3 PRs):** Unaffected; proceed without requiring `--landing-plan`.
- `--landing-plan group --build` (GH-1894, opt-in): a separate mode for 2+ pinned PRs that builds the group candidate itself instead of printing the checklist; see "Group proposals and the opt-in group build" below. Without `--build`, the group plan above is unchanged.
- `--landing-plan local` (GH-1383, Forge only, the #1756 execution model): its own mode for 2+ pinned, approved PRs. It needs `--execute`, `--closes`, a `--landing-reason` without a closing keyword, a project policy of `preserve_commit_history: true`, `development` as the integration branch, a `HiQS-Labs/XYZ-forge` origin carrying `validate.sh`, `githooks/install.sh` and `utils/py/gate_receipt.py`, and `MERGE_CLEANUP_USE_HOSTED` unset; anything else exits 2 before a clone. In one fresh clone it merges each pin in order as a `--no-ff` merge commit on a frozen base, resolves ledger-only conflicts with B1 (a code or `CHANGELOG.md` conflict stops), runs `releases_app.py check` after each merge, runs `./validate.sh --parallel 4` once on the candidate, pushes once (leased on the base, through the pre-push hook, which reuses the exact-commit full receipt), confirms every PR MERGED at its pin with its own merge commit, then runs `wave_reconcile.py --pr <all members>` once and pushes the reconcile commit. `XYZ_SKIP_PREPUSH`, `XYZ_ATTEMPT_CONTEXT` and `MERGE_CLEANUP_RECORD` are removed for the run. A landing receipt under `.tick/merge-cleanup/` lets the same command resume after an interruption without merging or reconciling twice. Exit 0 done, 4 landed with QA pending (record the sweep verdict with `--record-sweep`; the post-merge regression review covers the printed range), 2 refused with nothing pushed, 3 needs attention after the push (re-run the same command). A member GitHub reads `REVIEW_REQUIRED` or `CHANGES_REQUESTED`, at selection or again before the push, stops the run; where GitHub returns no review decision, the approval is the operator's own `--prs N@sha` pins. One local landing per integration branch runs at a time: a second run exits 2 before it reads the receipt. A Jog-mapped member is refused: Jog rows are written only from the primary (GH-1108).

#### Planning-time landing forecast

Decide direct vs group when the PR set is chosen, not when `--execute` is first refused. A dry run (`--prs`) over **3 or more** PRs prints a **Landing forecast** and stores it with the head pins as one snapshot in the selection file, written atomically under the record lock. `--scan-only`, a dry run without `--prs`, a dry run from an unpinned `--primary` (it prints the forecast only, GH-1797) and queues of fewer than 3 PRs write none, and a pin file from an older driver still verifies.

- When presenting the forecast for a batch of three or more PRs, remind the operator once alongside the recommendation: “If the repository supports a grouped landing, you can merge the PRs in order in a disposable local clone, resolve conflicts and run focused checks there, then push the finished candidate branch to origin for one landing PR. This can save time otherwise spent waiting for CI after intermediate pushes. Required per-PR checks still apply.”
- The forecast covers the queue Phase 4 will land (every open PR is sorted so collision edges through unlisted PRs stay visible, then the allowlist and hard-dependency deferrals apply), and the comparison is refreshed against that queue after discovery.
- One disposable clone with no working tree (never the primary) fetches each PR as `pull/<N>/head`, verifies it against the pinned head, and simulates with `git merge-tree`: each PR alone against one frozen base, each pair of members, and a cumulative fold in sequence order. The fold stops at the first conflict and later PRs read "conditional", because a conflicted merge-tree result is not a resolved landing.
- Per PR it shows conflicts alone and in sequence, paths split into **potentially B1-eligible** (B1's own path set) and **needs review** (code, excluded or unclassified), repairs already used, and a churn-risk band (low, medium, high). It counts the PRs that need a B1 repair (each waits for fresh checks on its new head and lands in the same run, or defers if they do not pass), and gives **no CI-wait count**.
- When conflicts exist, the forecast also names the **conflict hubs**: every PR that conflicts alone with the base, plus PRs chosen greedily by remaining pairwise-conflict degree until the others have no pairwise conflicts (ties go to the later PR in sequence). The greedy choice is labelled as a heuristic, not a proven minimum. The forecast says how many PRs are clean once the hubs are set aside and runs a second cumulative fold over just that set. A PR that hard-depends on a hub waits for it and joins the second pass.
- **Direct in passes** is recommended when at least 3 PRs conflict, the clean set folds clean, and the second pass holds **at most half** the queue. The forecast prints both exact `--prs` lists: run pass 1 as `direct` with the pins from that dry run (a dry run from an unpinned `--primary` saves no pins, so it prints pass 1 as `--prs N@sha,...` with each head inline, GH-1797), then run a fresh dry run for pass 2 to re-pin and re-forecast against the moved base. Each hub should be planned for one B1 repair, a new head, fresh checks and another re-pin. The recommendation stays `group` when the clean set still conflicts in sequence or more than half the queue must wait; existing code-path and repeated-repair rules also stay `group`. Zero conflicts stays plain `direct`, as does the case of fewer than 3 conflicting PRs on potentially B1-eligible paths when the clean fold is clean and at most half the queue must wait.
- The recommendation (`group`, `direct`, or `direct in passes`, with the numbers behind it) is **withheld** ("none: forecast incomplete") when any fetch, head check or merge-tree step failed, including a failure in the clean-set fold. Unknown is never read as clean.
- The forecast is advice. The decision stays explicit: `--landing-plan` remains `direct|group`, and a passes plan is simply `direct` run once per pass with narrowed `--prs` and your own `--landing-reason` whenever that pass has 3 or more PRs. The exit-5 refusal repeats the stored recommendation and pass lists. A whole-queue decision that does not follow the passes plan is recorded as an **override**; an exact pass is a **match**. A forecast whose pinned heads, sequence or base differ from the run is marked **stale**.
- Blind spots, printed with every forecast: it is text-level (B1 is not run, so "potentially B1-eligible" can still hand off), it cannot see the reconcile commits written after each landing, and a B1 repair pushes a new head that must pass its checks again before it lands. A passes plan adds an explicit warning that pass 1 is forecast against the frozen base only: reconcile commits move the base, so even a pass-1 PR touching the ledger or changelog can still need a B1 repair. When two members' branches share commits that are not on the base (stacked lanes, or a lane carrying an earlier lane's preparation commits), a further line names them: after the earlier one is squash-merged, GitHub can mark the later one CONFLICTING while local merge-tree stays clean, and re-setting its PR base does not clear that. Merging the integration branch into the later branch does, and that gives a new head, fresh checks and a re-pin. The forecast cannot simulate the squash itself.
- **Jog precondition.** Any dry run with `--prs` also checks, read-only, whether the Jog primary pin is missing while a listed PR maps to an open Jog row (it closes the issue, or its branch names `gh<N>`). If so it prints a warning naming those PRs. Without a pin, the post-merge Jog step refuses (`rule=jog-primary`) and `--execute` stops with exit 2 after the first such merge. Pin the primary before you execute.

#### Planning before a landing: `--plan` and `/merge-prepare` (GH-1904)

`merge_cleanup.py --primary <fresh clone> --plan` is read-only and prints one document: every open PR with
readiness facts (CI on the head, reviews and the commit each covered, review-receipt comments that name one
PR commit by full SHA) and a mechanical verdict (READY, NEEDS RULING, NOT READY or HOLD), the sequence, the
`--prs N@sha,...` line for READY PRs and the group proposals below with a stable `key:` per group.
`--plan-format json` prints the same as one JSON value. It returns before the Jog primary guard, the
merge-policy parse, Phase 0 and the checkout scan, writes nothing (no selection file, batch, issue or
comment) and is refused with every other mode. The verdict is advice for the caller: `--execute` does not
read it. The judgment steps (ruling on NEEDS RULING rows, review independence, the top 3, feature groups)
are in [`/merge-prepare`](../merge-prepare/SKILL.md); use that skill for a daily plan, and this one to land it.
`--plan --publish` also keeps one open issue current; its only writes are that issue, its comments, the `merge-plan` label,
and closing superseded plan issues after `--plan-issue`. It finds the open merge plan
issue (label `merge-plan`, or a title starting "Merge plan" or "Merge sequence"; never a `merge-batch` record), creates or
adopts it, rewrites only its marked block when something changed, and comments what changed. With several open it writes
nothing and exits 6; `--plan-issue N` picks the active one and closes the others as superseded.

#### Group proposals and the opt-in group build (GH-1894)

The goal is fewer PRs waiting for review: one review per coherent group instead of one per member.

- `--propose-groups` (read-only, exclusive with every writing mode) lists the open queue and proposes groups.
  It sorts every open PR first so a dependency on any open PR stays visible, keeps the eligible set (not a draft,
  same repository, based on `--integration-branch`, no hold), and applies the same deferral rule as Phase 4: a PR
  that hard-depends on an ineligible PR is listed as **waiting** and never grouped. PRs are coupled by a hard
  dependency or by a shared touched file outside the B1 path set and `B1_EXCLUDED` (ledger and changelog files
  alone never couple PRs). Each coupled component reuses the forecast's conflict-hub rule to set PRs aside
  (**held**, with the conflict paths), is re-split, and each part is folded on its own from the forecast's frozen
  base: a part of 2+ PRs whose every step is clean is a **group**, a single PR is **direct**. An incomplete forecast
  proposes no groups and says why. Each group prints its pinned heads, the coupling reason and the exact dry-run and
  `--build` commands. It writes nothing: no selection file, batch, issue, comment, branch or ledger row.
- A proposal is advice and grants no authority. An explicit operator-approved `--build` under the project's
  `"group_build": true` authorizes exactly one `group/<slug>` branch and one aggregate PR, nothing else: no
  retargeting, no merge, no member edits. The combined-outcome review applies to the group, and the independent
  sequence review applies to the **authorized batch** as today: a 3+ PR batch split into smaller groups keeps one
  review over the whole batch.
- `--build` needs `--landing-plan group`, a non-empty `--landing-reason` without a closing keyword, `--execute`,
  `--prs N@sha,...` with 2+ entries and `--closes`; `--group-name SLUG` is optional (default
  `<integration>-<yyyymmdd>-pr<first>-pr<last>`). It refuses `--standalone` and every other mode. It verifies the
  pins, refuses a listed PR that is a draft, held, cross-repository, off-integration, or that hard-depends on an open
  PR the list omits, then in a disposable full clone: requires and checks `githooks/install.sh` (no vendored-host
  exemption), freezes `origin/<integration>`, fetches each `pull/N/head` and checks it against its pin, runs the
  closing-keyword checks, and folds the pins in sequence with `git merge --no-ff` under a fixed identity and date,
  so the same base, slug and ordered pins always give the same SHA. It re-reads the open PRs immediately before
  publishing and refuses on any change, then pushes `group/<slug>` with a creation-only lease through the clone's
  pre-push gate (a manual attempt reservation; `XYZ_SKIP_PREPUSH` is dropped), reads the ref back, and writes a
  publication receipt under `.tick/merge-cleanup/<owner>-<repo>/` only after a successful gated push at the
  candidate. It then opens one aggregate PR (members by number and pinned head only, the frozen base, the reason,
  the landing method, and `Closes` lines for exactly the confirmed set) and reads it back.
- Exit 0: branch and verified PR. Exit 2: refused, nothing published. Exit 3: needs attention (published but no
  verified PR, publication unknown, unexpected remote state, or the attempt bookkeeping failed); it prints the
  remote state, the retained clone and a recovery command. A rerun finds the branch and its receipt, rebuilds the
  same SHA from the receipt's base and order, skips the push and opens the PR. A branch with no receipt, or with
  other content, is never turned into a PR.
- The build writes no batch record or `merge-batch` issue: the aggregate PR is the record, and it is landed later as
  an ordinary single PR (`--prs <aggregate>`). With the `merge` strategy members read merged when it lands; with
  `squash` or `rebase` they stay open and are closed by hand. If `<integration>` moved after the freeze, GitHub's
  mergeability on the aggregate PR decides.

**End-of-batch reconciliation does not defer branch repairs.** Issue/doc sync and the regression sweep may wait until the end of a batch, but every PR branch must merge cleanly into the integration branch at its own turn. A PR touching the ledger or changelog can therefore need its B1 repair during the sequence, followed by a new head, fresh checks and a re-pin; those steps cannot be postponed to the final reconciliation.

Run the forecast, and the three-or-more-PR independent sequence review (step 5 below), **when the PR set is chosen**: the day before landing, not right before `--execute`. A changed member, order or integration base reopens that review as this contract already says; re-run the dry run to refresh the forecast and re-pin.

1. **Map the cost and constraints.** Read the repo's required checks, push hooks, hosted
   triggers and reconciliation policy. Identify which pushes actually start broad CI and
   which existing path supports batching (merge queue, staging or aggregate landing PR).
   Record the chosen path and intended full-run checkpoints before the first mutation.
2. **Group by dependency and interaction.** Keep hard dependencies in order; group related
   changes sharing runtime/contracts or repeated conflict sites. Shared ledger/CHANGELOG
   files alone do not prove semantic coupling. Separate unrelated work and risky migrations,
   security or containment changes that need independent rollback and qualification.
   For an authorized queue of **two or more PRs**, assess the combined outcome before the first
   landing: briefly paraphrase each member's intended outcome from its originating requirements
   and actual diff, then screen the pinned heads against the integration base for contradictory
   policies, incompatible producer/consumer contracts (including across different files), duplicate
   or superseded solutions, incomplete migrations/default transitions, and combined rollback hazards.
   Assess intermediate landings too: a correct final tree can still pass through a broken state.
   Trace material consumers as needed; this is a bounded interaction review, not an exhaustive
   pairwise repository audit. Unrelated compatible changes may proceed; thematic cohesion alone
   is not a landing requirement. A single-PR queue needs no combined-outcome assessment.
   Before execution, keep the original selection/pins, findings and narrowed execution pins in the
   existing pre-execution review or run summary; a fresh preview has no batch issue/record yet.
   Each finding names affected PRs, source/requirement evidence, a concrete failing scenario,
   consequence and disposition. For an unknown, name the uncertain contract, evidence needed and
   affected members; do not call missing evidence clean. Transfer the completed assessment to the
   existing batch issue's caller-owned strategy section when the driver creates it. If publication
   fails or narrowing leaves no qualifying batch, retain it in the existing review/run summary and
   chat; do not require a new issue or change the script-owned batch schema.
   Resolve routine mechanical matters only within existing authority, repair budgets and gates.
   Competing product or architectural intentions require the operator's choice before repair.
   Hold unsafe members and their actual dependents: remove them from the executing `--prs`, then
   re-run the dry run to re-pin and refresh affected review before continuing independently safe
   authorized work. A prose hold alone does not constrain the script. For coupled transitions,
   use an already authorized supported landing path or hold the coupled members; grouping advice
   grants no staging, retargeting or other additional authority. Reopen affected assessment under
   the existing candidate-freeze and strategy-review invalidation rules (steps 4–5 below).
   Ordinary two-PR queues use this caller assessment without an extra mandatory relay; three-or-more
   queues retain step 5's independent review and cumulative budget, even when split into smaller groups.
3. **Prepare before expensive runs.** Resolve the group's known conflicts and combined
   interactions in a disposable full clone, complete independent review, and run the existing
   focused checks as repairs are made. Publish complete reviewed checkpoints rather than
   each mechanical repair. Required per-PR checks still run on their actual final heads.
4. **Freeze the candidate.** Record member PRs and head SHAs, current integration base,
   combined candidate SHA, review receipts and rollback boundary. New members, code repairs
   or base changes invalidate affected evidence; refresh review/checks before landing.
5. **Adversarial sequence review for three or more PRs.** When the authorized batch
   contains three or more PRs, use one bounded [`relay-xyz`](../../1-hourly/relay-xyz/SKILL.md)
   review of the whole grouping, merge strategy and sequence before the first merge, even
   when the batch is divided into smaller groups. Choose an independent reviewer using a
   different actual model family from the plan author; a different CLI alone is not proof.
   Before execution, record both model identities, the frozen PR/head/base/candidate SHAs,
   proposed groups/order, required CI checkpoints, rollback boundaries and finding dispositions
   in the relay and existing pre-execution review/run summary. Apply step 2's reporting handoff:
   transfer the completed review to the correct batch issue's caller-owned strategy section when
   it exists; keep the review/run summary and chat fallback if no issue exists or publication fails.
   An existing batch may retain its continuation record; do not write to an unrelated older batch
   or change the script-owned record schema.
   Ask the reviewer to challenge missing dependencies, the combined-outcome assessment from step 2
   (including conflicting intent, contracts across different files and unsafe intermediate landings),
   conflict sites, unsupported gate deferral, duplicate broad runs and recovery after a partial landing.
   Disposition supported findings before proceeding; advice cannot waive deterministic gates
   or operator authority. Use at most three cumulative review rounds per batch, including
   resumes; do not repeat this strategy review per PR or replace required per-PR QA.
   Material changes to membership, dependency/order, integration content or risk reopen the
   affected plan review; editorial record updates do not. Record unavailable review neutrally
   ("Independent review did not run.") or an unknown identity as "Reviewer model identity
   unverified." Hold the affected batch without assigning defect severity or opening a
   blocking issue. Do not claim cross-model
   approval without evidence. Ordinary one/two-PR queues need no extra strategy relay unless
   risk or repository policy calls for one.
6. **Qualify the complete group.** Where policy permits, reserve the first full gate for
   this frozen combined candidate, after preparation is complete. Keep the existing tier
   classification; grouping docs does not require a full gate. Run the repository's
   qualifying command on its required platform; a parallel publication run is not sequential
   promotion evidence. A failed required check stops landing; diagnose before retrying.
7. **Land through the supported path.** Preserve merge-history policy and PR/issue provenance.
   Before publishing directly or through an aggregate PR, run the read-only check on the frozen
   integration OID and the final candidate OID (GH-1785):
   `merge_cleanup.py --primary <checkout holding the candidate OID> --check-closers <frozen-oid>..<candidate-oid> --prs N@<sha>,... --closes <confirmed-set|none>`
   (read-only, so `--primary` may be the disposable group clone; it skips the Jog primary pin and ordinary landing still enforces it).
   It lists every closing keyword in that range and exits nonzero on a closure no pinned member PR links for
   closure, or on any unresolved input (an unknown OID, an unpinned member, a member off its pin, a failed
   lookup); it writes nothing. `--landing-plan group --execute` already runs the same check on each member's
   commits before it records the plan, so this re-check covers commits the fold adds. Resolve each unmatched
   closure (link it in a member PR description, or reword the commit) and re-run it on the new candidate.
   Never retarget PRs, create a staging branch, alter branch protection/workflows, cancel
   required runs or use a push bypass merely to meet a CI budget. Those changes require
   their own authorization. Historical time-boxed exceptions are not standing permission.
8. **Verify the landed result.** Reserve a second full run for the actual landed integration
   result when policy requires it or candidate evidence no longer qualifies that result.
   Reuse an existing qualifying hosted run only when its SHA/content scope covers the group;
   do not launch a duplicate final sweep. Complete required reconciliation and fresh teardown
   checks, and record actual run SHAs, results and any remaining verification.

**Fallback:** if no supported batch path exists, keep ordinary sequential merges and every
required per-merge reconciliation/check. The current Forge driver reconciles after each merge;
this guidance does not defer that sequence or add a batching flag. Group preparation can reduce
repair/push churn, but cannot promise one or two total CI runs under an unchanged per-PR policy.
Record that limit; use Forge's `docs/CI-CHURN-RECOVERY-SOP.md` for a separately authorized
recovery window when warranted. Never skip qualification or claim unmeasured savings.

### Phase 5: Safe Execution & Post-Merge Reconciliation
- **Refuses every executing cleanup when Phase 0 says the primary is not landing-ready**, unless the operator explicitly passes `--allow-unready-primary` to defer that cleanup. This gate applies before any Phase 5 or Phase 6 mutation, including zero-PR and `--teardown-only` runs; the skill never silently chooses to leave the primary dirty or otherwise unready.
- Carries existing authorization forward. Ask only for a missing scope decision, ambiguous resolution, or an action requiring additional permission under repo policy, after completing safe preparation; do not ask the operator to reselect already authorized work.
- **Every PR is re-fetched before every decision (E).** `gh pr view` is read fresh per PR; a `mergeable` of `UNKNOWN` is polled first — GitHub recomputes mergeability for every open PR after each landing on the base, so the next PR reads `UNKNOWN` for a few seconds — up to 6 × 15s (`MERGEABLE_POLL_ATTEMPTS` / `MERGEABLE_POLL_S`), re-reading with the transient-retry wrapper; a read that fails mid-poll ends the poll and follows the same rules as the first read (transient → deferred, anything else → stop naming the error); still undecided after that stops the run, and so does any non-transient `gh` failure (a PR whose state is unknown is never merged). A TRANSIENT network failure (DNS, refused/timed-out connection, TLS, rate limit) is retried three times first (2s, 4s between calls); one that survives the retries DEFERS that PR — named in the end-of-run summary — and the queue continues. A hold label (`hold`, `do not merge`, `blocked`, `wip`) skips the PR; the only exception is a PR named in `--slow-path-receipt`, under the rules in [Slow Path AI recipe mode](#slow-path-ai-recipe-mode--caller-owned-pre-landing-review--receipt-handoff). A standing `CHANGES_REQUESTED` review decision is never merged (exit 3; it goes back to the reviewer who requested the changes, not to the repair ladder). A PR whose base is not the checked integration branch stops the run.
- **Pre-merge ledger gate (E.6):** the landing is simulated in a disposable full clone — PR head, then `git merge --no-ff --no-commit origin/<integration-branch>` against the integration head fetched *now* (the three-way merge keeps `MERGE_HEAD`, which the ledger resolver's generation floor reads). On a clean merge: a three-way ledger classification (a clean textual merge can still be a semantic conflict), then `releases_app.py check` and `roadmap reconcile-state --dry-run`. Any non-zero exit or `FAIL:` line is **red** and the PR is not merged; `warn:` lines, per-row identity skips and `would move` lines are diagnostics, not red.
- **Ledger and additive changelog conflicts, disjoint changes only (B1):** a conflicted landing whose unmerged set (from `git diff --diff-filter=U` + `git ls-files -u`, required non-empty with a zero-exit extraction) is within `{releases.db, releases.sql, LEADERBOARD.md, RELEASES-PREVIEW.html, LEADERBOARD.html, CHANGELOG.md}` is classified three-way against the merge base, per table, per key. Only when the two sides' changes are mechanically disjoint — no same-key change on both sides, no reference to a row the other side deleted, no duplicate `gh_number`, nothing outside `roadmap_items` on the replayed side — is it resolved: the side with the higher generation is kept, the other side's roadmap changes are replayed **through the writer** (`roadmap add` / `update` / `rate` / `repoint`; receipts are regenerated, gids are re-minted), then `utils/releases-merge-resolve.sh` rebuilds the DB and views, `releases check` must be clean, `git ls-files -u` must be empty, the merge commit is validated in a **second** disposable clone, and it is pushed to the PR branch only if the remote head is still the SHA that was resolved. Then the PR is re-fetched and re-gated. `harnesses.*` conflicts, code conflicts, same-key edits, deletes, inexpressible tables, a resolver refusal (generation rewind), an extraction error → **handoff** (exit 3) naming the keys; the landing clone is kept for inspection. Never an SQL union.
- **GitHub CONFLICTING, conflict not in the ledger:** GitHub refuses `gh pr merge` for a PR it reads `CONFLICTING`, even when the gated local merge is clean, so such a PR never reaches `gh pr merge`. A dirty local merge with paths outside B1's set hands off as before and also logs `non-ledger conflict; local merge dirty: <files>`. A clean one, re-read `CONFLICTING` at final eligibility (after the pin, draft/hold, open-PR and base checks), lands through the **local-merge rung** under policy `merge`: in the landing clone the ledger gate passed, the pinned head is merged onto that exact gated base as a merge commit, which must have parents (gated base, pin) and the gated tree. It is pushed to `origin/<integration-branch>` through the clone's pre-push gate (`XYZ_SKIP_PREPUSH` stripped, never `--no-verify`) with `--force-with-lease=<branch>:<gated base>`, an exact-base compare-and-swap that only ever fast-forwards. A failed push is read back: a tip containing the commit counts as published, anything unreadable stops as `publication unknown`, and it never pushes twice. Then GitHub must read the PR `MERGED` at the pin, on that base, with that merge commit before the normal tail runs (fast-forward, reconcile with that commit as `merged_head`, emit, writes). The batch issue row then reads `merged (local-merge rung)`. An unconfirmed or mismatched read stops (exit 2). It records the rung and published commit, names `--reconcile-pr N`, and does no reconcile and no next PR. Under `squash`/`rebase` the run stops before `gh pr merge` with `non-ledger conflict; local merge clean: …`. A dry run previews the rung, or that stop, instead of `Would merge`. A `mergeable` still `UNKNOWN` after the poll stops the dry run as well as `--execute`.
- **Additive changelog boundary:** B1 accepts complete dated sections prepended to unchanged preamble/history, proven against one merge base. Distinct same-date headings survive; exact identical new blocks deduplicate. Edited/deleted history, divergent same-heading additions, malformed sections, fenced/HTML additions and conflict markers hand off before writes. The repository still needs its existing RELEASES ledger and gates.
- **Drafts:** live `isDraft` is checked before repair, after polling/repair refreshes, before a repaired-head push and immediately before merge. Drafts are skipped; hard dependents wait, independent PRs continue. Soft collision preferences cannot create dependency cycles; unresolved hard prerequisites block even under numerical fallback.
- **Orphan rebase marker:** inspection stays read-only. Execute landing/reconcile may compare-and-delete a valid stale REBASE_HEAD only when all other readiness checks pass and no active rebase/sequencer/other operation exists, then re-inspects. Dry-run, scan-only, prs-only and teardown-only never prune.
- **One durable attempt record per PR, at the pinned coordinator (C):** before B1 runs, the script reserves a repair slot in `<primary>/.tick/merge-cleanup/<owner>-<repo>/pr-<N>.json` — `<primary>` is the explicit `--primary` path the run started with, never a disposable clone's CWD. Every writer (this script, and each caller repair rung via `attempt_record.py`) holds `fcntl.flock` on `<record>.lock` for the whole read → reserve → write; that lock is independent of the driver's mkdir lock, so a worker under a running driver still reserves. A lock timeout **stops** the attempt (never "skipped"). Only repairs count (`B1`, `ponytail`, `start-task`); `debug-mantra`/`recon` are notes. **Two repairs per PR, whatever the head**: at the ceiling the PR is **parked** with the record path, and B1 does not run. Any handoff or park prints `export MERGE_CLEANUP_RECORD=<record>` for the caller ladder below.
- **Only HARD dependencies block on a failed predecessor (C):** Phase 4 orders; Phase 5 keeps a runtime map of predecessor outcomes and skips a PR whose declared dependency (`depends on #N`) was handed off, parked or deferred, naming it. File-collision edges are SOFT: a collision-adjacent PR is attempted anyway and its own landing simulation decides — a genuinely conflicting successor hands off on its own merits instead of never being tried (the incident's S3 cascade: one handoff removed most of the queue). Independent PRs still land. A run with any non-landed outcome (handoff / park / defer) exits 3 after the sequence; a stop (unknown state, gate red, merge/reconcile failure, unreadable record) exits 2 immediately. A batch run that landed PRs no recorded sweep verdict covers exits 4 after Phase 6; 2 and 3 take precedence.
- **`--resume` continues a previous run:** the live refresh stays first and authoritative. Only when a PR's landing actually conflicts — a repair would be needed — does the attempt record decide: at the ceiling with `--resume`, the PR is skipped as `previously parked` without re-running the B1 machinery (and without consuming a slot). A PR whose last recorded repair finished `resolved` and whose head now merges cleanly LANDS — a resume run completes a successful repair's work, never strands it. Without `--resume`, `reserve()` is the under-lock authority and the behavior is unchanged. Resume mode announces itself (`Resume mode: ...`) and the end-of-run summary breaks out parked-on-resume counts.
- Executes remote merges in topological sequence through `execute_pr_merge`, using the method selected by the project policy resolver (never a hardcoded direct `gh pr merge --squash`) — and a zero exit is not a landing: the PR is re-queried until it reads `MERGED` with a merge commit, else the run fails. A non-zero or killed `gh pr merge` is re-queried once too, and a PR that reads `MERGED` with a merge commit continues to the post-merge sequence. After a B1 push, the re-gate first waits (up to 6 × 15s) until GitHub reports the pushed head, because the old head's `CONFLICTING` is still showing. `--reconcile-pr` refuses (exit 2) unless the PR reads `MERGED`, and looks up the hosted run by that PR's head and merge commit.
- After each verified remote merge, performs one ordered durability sequence before looking at the next PR: **fast-forward primary → reconcile → emit `pr_merged` → commit all resulting primary-side ledger/governance writes → push `origin/<integration-branch>` → assert the primary is clean and `HEAD == origin/<integration-branch>`**. The emitter therefore runs only after both the landing fast-forward and any fast-forward performed by reconciliation; a failure at any step stops the run.
- Executes post-merge reconciliation, **gating** (a failure stops the run before emission, commit, push, the next PR, teardown, and symlink pruning; `--reconcile-pr` propagates the same exit):
  - **Default: reconcile locally** with `python3 utils/py/wave_reconcile.py --pr <PR_NUM> --base <integration branch>`. The hosted lane is dispatch-only (pre-promotion), so there is nothing to wait for after a merge. The local writer keeps its one safety query and refuses with exit 8 while a hosted run is queued or in progress (a promotion dispatch); land after it finishes.
  - **Opt-in hosted wait:** with `MERGE_CLEANUP_USE_HOSTED=1`, query the hosted `wave-reconcile.yml` runs (`gh run list --workflow wave-reconcile.yml`) and match the PR head or the merge commit. If the run is queued or in progress, poll until completion for at most `MERGE_CLEANUP_HOSTED_WAIT_S` seconds (default 5400: full-registry reconciles take 53–66 min); timing out while it remains active stops the landing rather than racing it locally.
  - On hosted success, fetch and fast-forward the primary onto `origin/<integration>`'s reconciliation commit.
  - An empty answer inside the first `MERGE_CLEANUP_HOSTED_GRACE_S` seconds (default 60) is "not listed yet", not "no workflow" — the run for a just-pushed head can lag `gh run list` by a few seconds, and reconciling locally in that gap would race the hosted writer. After the grace window, if no hosted run/workflow/`gh` exists, or the hosted run completed unsuccessfully, fall back to `python3 utils/py/wave_reconcile.py --pr <PR_NUM> --base <integration branch>`. Never invoke that local writer while the observed hosted run is queued or in progress (`--force-local-reconcile` remains a manual recovery tool only).
  - `python3 utils/py/releases_app.py check`
  - Verify with `bash utils/pdda/pdda.sh issue-doc-sync`.

### Phase 6: Safe Teardown
- **Checkout scope:** see [Landing without unrelated checkout teardown](#landing-without-unrelated-checkout-teardown).
- **Linked Worktrees:** Always removed via `git worktree remove <path>` from parent clone, followed by `git worktree prune` and `git worktree repair`. **Zero `rm -rf` on linked worktrees!**
- **Fresh inspection first (A.5):** the Phase 1–3 table is display. Before any removal, **every** non-exempt checkout (all `PRESERVE_*` and `SAFE_REMOVE_*` alike; only `PRIMARY_CHECKOUT`, `PRESERVED_USER_EXCLUDE`, `PRESERVE_WIKI` are exempt) is re-inspected after a fresh fetch, and only that verdict is acted on. A `PRESERVE_UNPUSHED` clone whose PR landed in Phase 5 becomes eligible here; anything that became dirty, claimed, or grew a local ref since the scan is preserved. `teardown_checkout()` refuses a record that is not a fresh Phase 6 inspection.
- **Ignored files:** a linked worktree holding any ignored file (`PRESERVE_IGNORED`), or whose ignored-file enumeration fails (`PRESERVE_UNVERIFIED_QUERY`), is never removed: native `git worktree remove` deletes ignored content that Git cannot recover (`WORKTREE-SAFETY.md`; `scan_clones.py`).
- **Standalone Clones:** Only removed if verified 100% clean across Phase 2 & 3, and only by moving to Trash (`~/.Trash`). If Trash is unavailable the removal is **refused** — `rmtree` is not a removal path.
- **Backup Before Teardown (`--backup-first`):** When `--backup-first` is passed, candidate checkouts are backed up and verified via `backup_clones.py` before teardown. Standalone full clones are archived into `<backup-root>/<repo>/<timestamp>/zips/<clone>.zip` and verified with `testzip()` CRC and SHA256 before removal. Linked worktrees (external Git storage) cannot produce self-contained archives and are refused for backup; unverified or failed backup candidates are preserved from teardown, their names logged, and Phase 6 exits with code 2.
- **Symlink Cleanup:** Prunes dangling skill symlinks in `~/.claude/skills/` and `~/.gemini/**/skills/`.

---

## Drive loop — how an agent runs this skill end to end

For a clone-retirement sweep dry run, use `scan_clones.py --json` with the owning repo's integration branch. Matching local SHAs to advertised remote tips is an inventory check. Use the scanner's ancestry and merged-PR checks for the provisional count. Phase 6 refreshes the evidence before removal.
In an executing sweep, finish verified retirements first. When substantial `PRESERVE_*` holds remain, offer `/merge-cleanup-deep` for eligible standalone clones as defined by its intake and backup steps. Give the operator the hold counts, identify exclusions such as live sessions, and use `du` to estimate the eligible clones' size before compression. Explicit deep-triage requests already opt in.

`/merge-cleanup` is a driven workflow, not a one-shot report. Follow the loop; do not stop at the
first refusal, do not degrade the scope silently, and do not report completion over PRs that were
never attempted:

1. **Dry run first** (Phase 0 + audit + sequence), naming the PRs you mean to land:
   `python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --primary "$PRIMARY" --prefix <name> --prs 783,811 --closes <confirmed-set|none>`
   This pins their heads. Vet the sequence; anything else open is only listed, never landed.
   For every selected queue of **two or more PRs**, follow the existing grouping step 2's
   combined-outcome assessment before adding `--execute`, including its pre-execution record and
   actual `--prs` holds. Use the same screen on affected refreshes under steps 4–5's invalidation
   rules. A narrowed pair can leave one safe member; retain the original assessment in the run summary.
   With 3 or more PRs the same dry run prints the **Landing forecast**: decide `direct`,
   `group`, or `direct in passes` from it now, and run the independent sequence review then, not at `--execute`.
   Fix any **Jog precondition** warning (unpinned Jog primary) before `--execute`. For stacked members named in a
   blind-spot line, expect to merge the integration branch into each later branch after the earlier one lands.
2. **Fix the primary** so Phase 0 reports landing-ready (commit or park the dirty intake files per
   the Phase 0 rules). A dirty primary is a blocker to FIX, not a reason to silently switch to
   `--teardown-only` and still report completion (the incident's S1 false-Done). If a blocker
   cannot be resolved autonomously, finish every independent step first, then report the blockers
   and stop — address them or report them; never silently truncate the task.
3. **Execute:** add `--execute` to the reviewed command (the exact pass list for a passes plan). If the sequenced queue holds **≥2 PRs**, the script opens the batch
   issue before the first merge — see [Batch issue protocol](#batch-issue-protocol--script-owned-record-for-queues-of-two-or-more) —
   and you keep its caller sections current through the run. For `direct in passes`, execute pass 1 with its printed `--prs` list and `--landing-plan direct`; after it lands, run a fresh dry run with pass 2's printed list, then execute that as `direct` too. Never combine both lists into one run and call it the passes plan.
4. **On exit 3** (handoff / park / defer): read the printed `export MERGE_CLEANUP_RECORD=...`
   paths, work the caller ladder below for handoffs, then **re-run with `--resume --execute`** to
   continue the queue. Repeat until exit 0 or a stop. Deferred PRs (network, pending required
   checks, or a head that moved off its pin after a B1 repair) are named in the summary; they are
   not PR failures (a `changes requested` or `slow-path receipt:` reason, or a Slow Path conflict
   handoff, has no repair record: follow the Slow Path section instead of the ladder) — re-run once the network is healthy or the checks finish, re-running the dry run
   first to re-pin a moved head and dropping already-landed PRs from `--prs`.
5. **On exit 2**: diagnose before anything else; the diagnostic names the gate. A re-run is only
   valid once the cause is fixed.
6. **On exit 4** (landed, QA pending): first check coverage. If a recorded verdict (even an automatic
   `findings` one) already covers every landing in the batch, there is nothing to sweep or record: go to
   step 7. Otherwise, for a Small gate, run the printed sweep command in a
   throwaway clone; for the full gate, the printed command is the pre-promotion dispatch, which is not run per
   batch (#1131). Then run the `/review-merged-xyz` (step 7) cross-PR review over the recorded inputs and record
   the batch's one verdict as follows:
   - **Terminal deferral (GH-1325)**, only for a deferred full gate: the batch's Sweep inputs print
     **Full sweep deferred to the promotion dispatch** (promotion policy), and no covering hosted `clean` is
     planned and the review found nothing to
     fix: write only the focused checks you ran, plus the review's result in plain words, to the file with **no
     `verdict:` first line** (the composer refuses that header), and record it with
     `merge_cleanup.py --primary "$PRIMARY" --record-sweep <file> --batch <id> --defer-to-promotion`.
     The composer refuses every other batch (a Small gate is not deferred), so never use it there.
   - **Otherwise** (the review has findings, you hold a clean full-suite result, or a Small gate's sweep passed
     and the review found nothing to fix): write the `/review-merged-xyz` compact file, which
     starts with `verdict: clean|findings|deferred` (for a passed Small sweep, `verdict: clean` naming the sweep
     that ran), and record it with `merge_cleanup.py --primary "$PRIMARY" --record-sweep <file> --batch <id>`
     (no `--defer-to-promotion`).
   - A batch that will receive a covering hosted `clean` stays pending: record nothing now, and take that verdict
     later with the second form.

   For either record command, `<id>` is
   this run's batch record name (the exit-4 `STATUS:` line prints it for this run's batch; a line saying the batch was not adopted is separate QA debt, recorded only with a verdict that covers that batch's own landings; keep the run's `--integration-branch` if it was not `development`).
   Only a batch still QA pending can be recorded: when the automatic sweep already stored a `findings` verdict that covers the
   landings, `--record-sweep` refuses it (exit 2, "not QA pending"); replacing that verdict is #1776. If it reports that
   planned PRs remain, continue with `--resume --execute`; if it names a landed PR that is not
   reconciled, recover that PR with `--reconcile-pr N --execute` instead (a successful
   `--reconcile-pr` records the PR as merged and reconciled in its unfinished batch, and exits 4 while
   that batch still lacks a covering sweep verdict). A `--resume` run
   with nothing left to land must name the batch with `--batch <record name>` (GH-1757), and still
   reports 4 until a verdict covers every landing.

7. **After a verified landing (exit 0 or exit 4), chain [`/review-merged-xyz`](../review-merged-xyz/SKILL.md).**
   It is report-only and separate from the suite verdict: a passing sweep exits 0 and still gets the
   review. Run it only for landings this invocation made: each PR reads `MERGED`, has a recorded merge OID,
   is reconciled ("Evidence before Done"), and its OID is contained in the integration tip. If the run
   opened or adopted a batch, review that batch's whole recorded landed set; otherwise review the
   verified single PR from its merged PR. Skip it, naming the reason, for a preview or empty queue, a
   `--teardown-only` run, or missing or mismatched merge evidence. A batch that was only surfaced as QA
   debt (GH-1757) keeps its existing sweep-and-record handling above and is never reviewed, posted to or
   recorded by this step. When step 6 applies, its one `--record-sweep` command is the only verdict write:
   the review supplies its result for that command and does not record a second time. For the plain form that is
   the compact `verdict:` file. For terminal deferral (`--defer-to-promotion`) it is plain words with no `verdict:`
   line, which you put in step 6's focused-check evidence file; never pass the compact file there. A `[Blocker]` is a written no-go in its report and in your chat summary; it does not change the
   exit code or hold the batch.

### Continuation contract — do not hand back reversible steps

A merge-cleanup run fails the operator as surely by stopping to ask about a reversible step as by
skipping one. The same contract as `/workhorse` applies, specialised here:

- **What the request already authorizes.** "Run merge-cleanup", "merge the open PRs", "land these",
  or any request naming PRs authorizes the whole drive loop for that queue: dry run, fixing the
  primary, `--execute`, the batch issue, caller repair rungs within the two-repair budget,
  `--resume --execute` re-runs, reconciliation commits and pushes to the integration branch, and
  Phase 6 teardown of `SAFE_REMOVE_*` checkouts to Trash. An explicit audit, scan, or dry-run
  request stays read-only. Discovery never adds PRs outside the request.
- **Proceed without asking on reversible steps.** Do not pause to ask "should I execute?", "should I
  re-run with `--resume`?", "should I commit the intake doc?", "should I open the batch issue?", or
  "should I tear down the clean clones?". Each is in scope, gated by the script, and recoverable:
  merges land on a remote branch using the policy-selected method, ledger writes are reconciled and pushed, teardown
  goes to Trash, and the attempt record bounds repairs. After each step, take the next one in the
  same turn. A status question from the operator is answered briefly and the loop resumes.
- **Ask only at a real decision.** Stop and ask for exactly one of: a PR outside the requested
  queue; `--allow-unready-primary` or any other override flag; a `PRESERVE_*` checkout the operator
  might want removed; opting in to `/merge-cleanup-deep` for eligible holds unless already requested;
  competing product or architectural intentions found by grouping step 2 (hold affected members
  and actual dependents and obtain the operator's choice **before repair**, even with slots remaining);
  a routine semantic code conflict after the repair budget is exhausted (rung 5);
  a Costly or One-way-door action under `AGENTS.md` (force push, deleting a branch or clone that
  holds unlanded work, rewriting integration history); or a permission-classifier block that
  survives its one verbatim retry. Before asking, finish every independent authorized step — land
  the PRs that do not depend on the blocked one, reconcile them, tear down what is safe — and then
  ask once, naming the blocked PR or checkout, why it cannot proceed, and the decision needed.
- **Evidence before Done.** "Landed" means the PR reads `MERGED` with a merge commit and the primary
  equals `origin/<integration>` after reconciliation; "torn down" means the fresh Phase 6 verdict
  acted on it. A dry-run table, a planned sequence, or an attempted command is not a landing.
- **Continuation never widens authorization.** It grants no override flags, no force pushes, no
  deletion of preserved checkouts, and no PRs the operator did not name or imply.

**Done rule:** do not report Done unless Phase 5 ran to completion (exit 0; or exit 3 whose
handoffs and deferrals were worked and re-driven to exit 0), **or** the operator explicitly asked
for `--teardown-only` / `--scan-only` / `--prs-only`. For a qualifying batch, Done additionally
requires the regression sweep to have run and its verdict (or an explicit `deferred` verdict with
its reason) to be recorded in the batch record and issue, either by the automatic sweep or
with `--record-sweep <file> --batch <id>`;
exit 4 is the script saying that has not happened, so exit 4 is never Done. When the batch issue
could not be created or updated (see *Non-blocking*), the verdict still lands in the local batch
record; name the issue failure in the run summary. Verified landings also get the post-merge review (step 7); report its go / no-go with the result.

**Exit codes for wrapper scripts.** One table; treat anything else as 2.

| Exit | Meaning | Wrapper action |
|---|---|---|
| 0 | done: for a completed executing run, no batch QA is pending (a single-PR run opens no batch, and any covering verdict clears exit 4 even while a `findings` verdict's items stay open on the batch issue). A read-only `--check-closers` also exits 0 when its closure check passed; that certifies nothing about landing or QA | stop; report the result (if this run's batch holds a `findings` verdict, name its open items from the batch record or issue) |
| 4 | landed, QA pending (any `--execute` that finds a batch whose sweep verdict is missing; also after an automatic sweep that stored `findings`, which `--record-sweep` cannot replace, #1776) | treat the merges as landed; record the sweep with `--record-sweep <file> --batch <id>` (id from the `STATUS:` line; without `--batch` it records nothing and exits 2) before Done, unless the sweep already stored `findings` (see exit 4 above) |
| 3 | deferred or handed off (also `changes requested`, and `slow-path receipt:` or a conflict on a `--slow-path-receipt` PR: those go to the reviewer or the Slow Path section, not the ladder) | work the caller ladder, then re-run with `--resume --execute` (re-run the dry run first to re-pin a moved head; a head this run repaired is re-pinned in the run when its checks pass) |
| 5 | landing-plan decision needed | decide `--landing-plan`, then re-run |
| 2 | stopped (includes missing/mismatched `--closes` confirmation, failed lookup, or a closing-keyword refusal: a commit message closes an issue no pinned member PR states, or a `--check-closers` input cannot be resolved; `--allow-unready-primary` does not bypass it) | diagnose the named gate; re-run only once it is fixed |
| 1 | `--retire-published-pr` could not retire a checkout | read the printed reason; the checkout is preserved |

For this run's verified landings, exit 0 and exit 4 both go through drive-loop step 7 (the post-merge review) before the pre-deployment QA hand-off. On exit 4, check coverage first as step 6 says: when a recorded verdict (even an automatic `findings` one) already covers every landing, skip the sweep and the write and go straight to the review, then work its findings; otherwise run the sweep once, then the review, then one `--record-sweep` write whose file carries the suite result and the review's compact summary. The review does not sweep or write.

A landing loop that completes cleanly with no kept clone (no handoff, stop or kept B1 result) and no
deferred sync removes its own `merge-cleanup-*` landing workdir; otherwise it is kept for inspection. When the only reason to keep it is a deferred PR (exit 3), the clones of PRs that landed in the run are released and the deferred PRs' clones stay. At the end of every landing loop, older retained `merge-cleanup-*` and `merge-check-*` folders under the temp root are pruned: per prefix the newest `MERGE_CLEANUP_KEEP_WORKDIRS` (default 3) and anything touched in the last hour are kept, and an older folder is removed only when its name and contents are the tool's own shape. Every removal (clean run, exit-3 release, pruning) keeps a folder that `lsof` cannot verify as idle, or whose clones hold untracked files, a stash, a linked worktree, or tracked changes outside an in-progress merge. A re-pinned B1 repair also defers when the integration branch moved during its check wait. Pruning is skipped while another `merge_cleanup.py` may be running.
Before you `--execute` a batch, read the dry run's `PRE-FLIGHT:` warnings (low disk under the temp
root, battery power, a harness `TMPDIR`, another `--execute` running, no required checks, a pre-push
gate toolchain fault in the primary); they never refuse.

**Permission-classifier blocks:** if a harness permission layer blocks the `--execute` launch,
retry the identical command once before escalating to the operator — a block that succeeds on a
verbatim retry was non-deterministic, and surrendering the run to it is how an operator ends up
hand-driving the loop four times (the incident's S2).

## Batch issue protocol — script-owned record, for queues of two or more

The script owns the batch record, the
issue's marked block, the outcomes, the sweep **inputs** and the verdict **record**. It adds no
test suite. On an executing run it also runs the declared local sweep command at batch end
and records the verdict, unless `--no-auto-sweep` is passed or the sweep is deferred to a
hosted promotion run. It sweeps only the batch this run opened or adopted; a QA-pending batch it
merely finds is reported (exit 4), never swept or recorded (GH-1757); then the caller runs the sweep and records it with `--record-sweep <file> --batch <id>`.

- **Trigger & threshold.** An executing run whose Phase 4 sequence holds **two or more PRs**, after
  the `--prs` allowlist is applied, gets a batch. A single-PR run opens no batch of its own, and its landing still gets the post-merge review from its merged PR (drive-loop step 7), but any
  `--execute` run (with or without `--resume`) exits 4 when it attaches to, or finds, a batch for this
  repo and integration branch whose QA is still pending.
- **`--resume` continues only this run's batch (GH-1757).** A resume looks for an unfinished batch
  (planned PRs not yet landed-and-reconciled, or landings no verdict covers) for this repo and
  integration branch whose planned PRs overlap the effective queue (after deferrals). A found batch
  keeps its issue. If another unfinished batch exists instead, or the queue is empty, the run
  refuses with exit 2 before any merge and names it; `--resume --batch <record name>` (for example
  `batch-20261017T000000Z-41`) adopts that batch explicitly. `--batch` takes `--resume` or `--record-sweep` (GH-1780), never both,
  and is refused with `--reconcile-pr`, `--landing-plan group`, `--show-merge-policy`, `--scan-only`, `--prs-only` or `--teardown-only`,
  which do not use an id; a group plan always opens its own new batch. With no unfinished batch at all, a 2+
  queue opens a new batch, even on `--resume`.
- **Created before the first merge.** The record lives at
  `<primary>/.tick/merge-cleanup/<owner>-<repo>/batch-<utc>-<pr>.json`. The issue is opened
  (`gh label create merge-batch --force`, then `gh issue create`) after sequencing and before the
  loop. Its marked block holds the planned order, with each PR's hard dependencies and soft-edge
  overlap files.
- **Every outcome, at the branch where it happens.**
  - The remote merge is recorded with its merge commit as soon as `gh pr merge` is verified, and the
    reconcile result separately.
  - Hold-label and draft skips get named statuses (a PR seen closed is recorded `closed`, which is
    terminal), as do blocked, deferred, parked and
    handed-off PRs.
  - Any hard stop is recorded against the PR in hand, with its error lines. PRs never reached stay
    `unattempted`.
  - The issue's marked block is rewritten on every return.
- **Sweep inputs (after the loop, over every landing in the batch, including earlier resumed runs):**
  - the merged range `<first landing>^1..<last landing>`;
  - files touched by two or more landed PRs (from the stored per-PR file lists);
  - repaired conflict sites from the attempt records;
  - the gate from `wave_reconcile.select_qualification_gate`, or the full gate when it cannot classify;
  - the command: for the Small gate, the exact `git clone --no-local … && bash <gate>` to run locally;
    for the full gate, the pre-promotion `gh workflow run wave-reconcile.yml` dispatch.
    A full sweep is never rerun locally: record `verdict: deferred` naming the promotion dispatch, or
    `clean` naming the hosted run that covered the batch tip.
- **Automated QA regression sweep:** In `--execute` mode, when a non-deferred local sweep command is declared (e.g. small canary suite in a throwaway clone), `merge_cleanup.py` automatically executes it upon batch landing completion. If the sweep passes, it records `verdict: clean`, updates the batch issue, and exits 0. If the sweep fails, times out (900 s) or cannot be launched, it records `verdict: findings` with the error output and exits 4. To disable automatic execution and retain the manual exit 4 flow, pass `--no-auto-sweep`. A passing sweep is the suite result only: the post-merge review (drive-loop step 7) still runs on the verified landings, and an automatic `findings` verdict that covers every landing needs no second verdict write before it.
- **Exit 4 = landed, QA pending.** After a normal Phase 6, a batch with landings that no recorded
  verdict covers (or whose automated sweep was deferred, reported findings, or was opted out via `--no-auto-sweep`)
  ends with exit 4. Held or handed-off PRs elsewhere in the batch do not change
  that, and a new landing makes an earlier verdict partial again. Any recorded verdict (`clean`, `findings` or `deferred`) clears exit 4 for the PRs it covers, so a later run can exit 0 while a `findings` verdict's items are still unchecked; the batch issue stays open until they are resolved. Exit 2 and 3 take precedence.
- **Recording the verdict.** `merge_cleanup.py --primary <path> --record-sweep <file> --batch <id>` runs no scan,
  merge or teardown. `<id>` is the batch's record name (for example `batch-20261017T000000Z-41`, printed on
  the exit-4 `STATUS:` line and in the batch issue); the verdict is written to that batch only (GH-1780),
  never to whichever batch is newest. Without `--batch` it records nothing, lists the QA-pending batch ids
  and exits 2; a `--batch` that names no batch, or one that is not QA pending, also records nothing and
  exits 2 saying which. The file's first line is `verdict: clean|findings|deferred`:
  - `clean` must name what ran;
  - `findings` needs at least one `- [ ]` item with its evidence;
  - `deferred` needs a reason.
  It covers the batch's current landings. Malformed or empty input exits 2 and stores nothing.
- **Composed `deferred` verdict (GH-1325).** With `--defer-to-promotion`, the file holds only the focused checks
  that ran, and the script builds the terminal `deferred` verdict around it from the batch's own sweep inputs
  (policy reason, the pre-promotion dispatch command, merged range, gate, shared files, repaired conflict sites).
  It runs after the same `--batch` and QA-pending refusals as above and records through the same writer, so a later
  landing still makes it partial and `--record-sweep` without the option is unchanged. It exits 2 and stores nothing
  unless the batch's policy is `full_suite: promotion` with the full gate deferred, its sweep inputs describe its
  current landings (a resumed batch that landed more since is refreshed first), and the file has content that is
  not itself a verdict. The evidence is the caller's attestation; the script does not verify that a suite ran.
  Like any `deferred` verdict it ends the batch's QA-pending state, so use it only as the terminal closeout: a batch
  that will receive a covering hosted `clean` stays pending. It dispatches nothing; the hosted run stays a
  pre-promotion step (#1131, `wave_reconcile.py --dispatch-promotion`).
- **Issue ownership.** The script only ever replaces the text between
  `<!-- merge-batch:script:start -->` and `<!-- merge-batch:script:end -->`. If the body cannot be
  read, or the markers are gone, it does not edit and records why. Everything outside the markers is
  the caller's.
- **Caller-owned:** Strategy and sequence review, Problems, Ad-hoc fixes & pivots, Findings, the post-merge review
  ([`/review-merged-xyz`](../review-merged-xyz/SKILL.md): cross-PR interactions and repaired conflict sites as regression suspects, posted as a comment and linked from `## Regression sweep` outside the markers; never pasted into the script block) with the Small suite run in a
  disposable full clone, never the primary, or the full sweep deferred to the promotion
  dispatch, and the carry-overs below.
- **Non-blocking.** Issue create, read or edit failures are recorded in the batch record and
  printed as warnings; the landing proceeds. The record is the source of truth either way.
- **Post-deployment carry-overs (dual sink).** Scan each merged PR body and its closing-linked
  originating issue for post-deployment/verification checklist items; transcribe them
  **verbatim, attributed (`#PR` / `#issue`), unchecked** into the issue's carry-overs section, outside
  the markers, **and echo them at the end of the run's chat summary**, after the merge sequence, so
  the operator sees them in-band rather than only on GitHub. Transcribe only: merge-cleanup never
  executes production verification.
- **Lifecycle.** The issue stays open; the operator works the checklists. merge-cleanup never
  auto-closes it.

**Issue layout (created by the script):**

```markdown
Title: Merge batch <YYYY-MM-DD> — <owner-repo> — <PR list>
Labels: merge-batch
Integration branch: `<development>`

<!-- merge-batch:script:start -->
## Merge sequence      (planned order · depends on · file overlap · status · merge commit · reconcile)
## Sweep inputs        (range · shared files · repaired conflicts · gate · command)
## Sweep verdict       (QA pending | clean/findings/deferred covering #…)
<!-- merge-batch:script:end -->
## Strategy and sequence review
<!-- groups/order, PR/head/base/candidate SHAs, CI checkpoints, rollback; for 3+ PRs: author/reviewer model identities, relay receipt and finding dispositions (GH-1066) -->
## Problems
## Ad-hoc fixes & pivots
## Findings
## Regression sweep (debug-mantra)
- [ ] <!-- post-merge review (/review-merged-xyz): summary and link to its report comment; a clean sweep records what ran -->
## Post-deployment carry-overs
- [ ] <!-- verbatim items, attributed to #PR / #issue -->
```

## Caller decision ladder (Phase C) — what the script hands off

The script owns the evidence and the cap; the caller owns the analysis. A standalone script run never claims to have run `/recon` or `/ponytail`. Every rung starts from the handoff line's `export MERGE_CLEANUP_RECORD=<abs path>`; a worker started without it, or with a relative or unreadable path, **stops** — it never derives a record root from its own CWD.

| Rung | Skill | Budget | Record verb |
|---|---|---|---|
| 1 | `/debug-mantra` — establish the conflict as ground truth from `conflict_files` in the record | none (note) | `note --kind diagnosis` |
| 2 | `/recon`, **read-only**, over the record's conflict files only — default 8 files, 15 minutes wall-clock, consumer tracing one level out counted inside the same budget; stop and record `budget_exceeded` when hit | none (note) | `note --kind recon` / `--kind budget_exceeded` |
| 3 | `/ponytail` — the smallest reviewed resolution; "independent hunks" is not proof of independent semantics, so a code resolution lands only with caller review and tests | **1 repair** | `reserve --rung ponytail --head <sha>` … `finish --index N --outcome …` |
| 4 | `/start-task`-style handoff for semantic overlap | **1 repair** | `reserve --rung start-task --head <sha>` |
| 5 | `/unstuck` — when `reserve` exits 3 (the record already shows two repairs) | — | `show` |

`reserve` exits 0 (go; prints `index=N`), 3 (budget exhausted — go to rung 5), 2 (stopped: no/invalid record, lock timeout). Bouncing between rungs, restarting, or re-cloning never resets the count, because the record lives at the coordinator. The record is untracked state under `.tick/`; delete it by hand when the PR is closed.

## Capability table (parity guard)

Each row names who does the work; `script` rows name the test that pins them, and `test/gh534_phase_c_tests.py::TestParityGuard` fails if a row, its owner, its test, or a listed CLI option disappears.

| Capability | Phase | Owner | Pinned by |
|---|---|---|---|
| session-evidence-driver-lock | 2 | script | TestA5FailClosed.test_each_failed_git_query_preserves_naming_it |
| session-evidence-tick-claims | 2 | script | TestA4TickClaims.test_iii_claim_is_read_from_the_fold_not_state_md |
| session-evidence-open-handles | 2 | script | TestA4OpenHandles.test_ix_held_descriptor_is_active_process_naming_the_pid |
| preservation-dirty-stash-unlanded | 3 | script | TestA2Provenance.test_ii_unlanded_branch_is_preserved_naming_ref_and_commit |
| preservation-fail-closed | 3 | script | TestA5FailClosed.test_each_failed_git_query_preserves_naming_it |
| landing-refetch-and-gate | 5 | script | TestE6Gate.test_gate_red_prevents_the_merge |
| ledger-resolution-disjoint | 5 | script | TestPhase5EndToEnd.test_same_key_update_on_both_sides_is_handoff_and_nothing_is_overwritten |
| ledger-handoff-and-record | 5 | script | TestCScript.test_two_clones_one_coordinator_third_repair_is_refused |
| coordinator-pinned-to-primary | 5 | script | TestCScript.test_omitted_primary_is_refused_and_no_record_root_is_minted |
| teardown-trash-only | 6 | script | TestCScript.test_teardown_refuses_without_trash |
| dependents-blocked | 5 | script | TestCScript.test_dependent_of_a_handed_off_pr_is_not_attempted_and_an_independent_pr_proceeds |
| soft-edge-nonblocking | 5 | script | TestGh623Resilience.test_soft_edge_predecessor_does_not_block_a_collision_dependent |
| network-retry-defer | 5 | script | TestGh623Resilience.test_transient_view_failure_defers_and_independents_land |
| resume-skips-parked | 5 | script | TestGh623Resilience.test_resume_skips_a_still_conflicting_exhausted_pr |
| reconciliation-gating | 5 | script | TestCScript.test_two_ledger_prs_emit_only_after_fast_forward_and_finish_durable |
| code-conflict-recon | 5 | caller | — |
| code-conflict-resolution | 5 | caller | — |
| teardown-fresh-inspection | 6 | script | TestA5FreshInspection.test_teardown_refuses_a_stale_scan_record |
| mergeable-unknown-poll | 5 | script | TestPhase5EndToEnd.test_unknown_mergeable_settles_and_the_pr_lands |
| prs-allowlist | 4 | script | TestPhase5EndToEnd.test_unlisted_pr_is_never_sequenced |
| standalone-mode | 4-5 | script | manual check, `TESTS-RESULTS/2026-11-27+GH-1662/` |
| landing-forecast | 4 | script | manual checks, `TESTS-RESULTS/2026-11-13+GH-1452/` and `TESTS-RESULTS/2026-11-14+GH-1470/` |
| group-proposals | 4 | script | manual check, `TESTS-RESULTS/2026-12-08+GH-1894/` |
| group-build | 5 | script | manual check, `TESTS-RESULTS/2026-12-08+GH-1894/` |
| plan-readiness | 4 | script | manual check, `TESTS-RESULTS/2026-12-12+GH-1904/` |
| plan-publish | 4 | script | manual check, `TESTS-RESULTS/2026-12-12+GH-1904-publish/` |
| batch-issue-threshold | 5 | script | TestGh623Resilience.test_resume_lands_a_pr_whose_last_repair_resolved |
| batch-issue-resume-append | 5 | script | TestGh623Resilience.test_resume_lands_a_pr_whose_last_repair_resolved |
| batch-sweep-record | 5 | script | manual check, `TESTS-RESULTS/2026-10-14+GH-1064/` |
| batch-defer-to-promotion | 5 | script | manual check, `TESTS-RESULTS/2026-12-19+GH-1325/` |
| batch-regression-sweep | 5 | caller | — |
| post-deploy-carryover-dual-sink | 5 | caller | — |
| slow-path-ai-recipe | 4-5 | caller | — |
| slow-path-receipt-landing | 5 | script | documentation only (not a parity-guard pin): `test/gh436-merge-cleanup.py` `test_slow_path_*`, `test_changes_requested_is_never_merged` |

CLI options this document describes and the guard asserts exist: `--primary`, `--root`, `--prefix`, `--exclude`, `--prs`, `--strategy`, `--show-merge-policy`, `--scan-only`, `--prs-only`, `--standalone`, `--teardown-only`, `--reconcile-pr`, `--integration-branch`, `--allow-unready-primary`, `--execute`, `--backup-first`, `--resume`, `--record-sweep`, `--defer-to-promotion`, `--no-auto-sweep`, `--propose-groups`, `--plan`, `--plan-format`, `--publish`, `--plan-issue`, `--build`, `--group-name`, `--landing-plan`, `--landing-reason`.

## CLI Usage

### Automatic retirement after ready PR publication

Start-task's successful closeout authorizes retirement of its own task checkout and
disposable helpers before merge. Retain required code, plans and evidence in the PR
and resolve a current driver first; run from outside all retiring paths:

```bash
python3 /path/to/merge-cleanup/scripts/merge_cleanup.py --primary "$PRIMARY_REPO" \
  --retire-published-pr "$PR_NUMBER" --checkout "$TASK_CHECKOUT"
# Inspect the preview, then repeat this exact scope with --execute.
```

This mode accepts checkouts under `SAFE_ROOTS` or directly beside the primary (its parent
folder, start-task's location), unless that parent is a `NEVER_DELETE` root.
The default scan and Phase 6 accept the same folder for same-origin checkouts.
Repeat `--checkout` only for explicit paths created by this workflow. Do not infer
the primary from the task clone: `--primary` must be an explicit absolute path;
empty/relative values refuse instead of inferring the current directory. Do not
combine this mode with scans, merge/reconcile,
override or backup flags. The driver requires matching canonical origins, a live
non-draft OPEN/MERGED same-repository PR targeting the integration branch, exact
fetched origin branch/head equality, and remote recovery proof for every local ref
and detached HEAD. Missing/deleted remote branches, stale heads, forks, failed API
or Git queries and malformed metadata preserve the checkout. A path refused before
inspection (not absolute, protected, not Git, outside the safe roots, overlapping, or
a different origin) prints `PRESERVED <path>: <reason>` and the other paths still run;
the call then exits 1. Publication is not a
claim of merge, release promotion or issue completion.

Existing local-state/session/dependency checks run again immediately before the
existing teardown function. Preserve dirty/local-only evidence, stashes, unrelated
unpublished refs, active locks/claims/handles and dependent worktrees. Release only
the current workflow's completed activity; never stop peers or fabricate a safe
disposition. Report actual retirement or the exact preservation reason. Full clones
move to Trash; linked worktrees use native Git removal. Older drivers must be
updated or the checkout preserved, never replaced with a manual remover. Normal
merged-only history admission and its repair/landing policy are unchanged. Both native
worktree paths preserve ignored files, whose content is not proved recoverable by Git refs.

Run scripts directly from the skill directory or via python:

```bash
# 1. Full Dry-Run Inspection (Default); --prs pins the PRs you intend to land
python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --primary "$HOME/Documents/GH Repos/XYZ-forge" --prefix XYZ-forge --prs 783,811 --closes <confirmed-set|none>

# 2. Audit Only (Scan Clones and Worktrees)
python3 skills/2-daily/merge-cleanup/scripts/scan_clones.py --prefix XYZ-forge

# 3. PR Topological Sequencing
python3 skills/2-daily/merge-cleanup/scripts/toposort_prs.py

# 4. Before executing the pair from step 1, complete grouping step 2's combined-outcome
# assessment and retain it in the pre-execution review/run summary. Remove held members
# and actual dependents from --prs, then re-run the dry run to re-pin and refresh affected review.
# Execute only the reviewed safe selection; an unrelated compatible pair needs no extra relay.
# Full Sequence (Merges, Reconciliation, and Teardown) for the safe PRs pinned in step 1
python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --primary "$HOME/Documents/GH Repos/XYZ-forge" --prefix XYZ-forge --prs 783,811 --closes <confirmed-set|none> --execute

# 5. Teardown Only with Verified Backup (Safe aggressive deletion)
python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --primary "$HOME/Documents/GH Repos/XYZ-forge" --prefix XYZ-forge --teardown-only --backup-first --execute

# 6. Land only PR 783 while other PRs (e.g. 427) stay open: anything not in --prs is never merged.
#    --exclude <pattern> keeps a checkout out of the scan/teardown; it does not filter PRs.
python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --primary "$HOME/Documents/GH Repos/XYZ-forge" --prefix XYZ-forge --prs 783 --exclude gh427 --closes <confirmed-set|none> --execute

# 7. Caller repair rung (Phase C): the handoff line printed the record path
export MERGE_CLEANUP_RECORD=/abs/primary/.tick/merge-cleanup/HiQS-Labs-XYZ-forge/pr-538.json
python3 skills/2-daily/merge-cleanup/scripts/attempt_record.py note --kind diagnosis --text "same-key update on gh_number 100"
python3 skills/2-daily/merge-cleanup/scripts/attempt_record.py reserve --rung ponytail --head <sha> --clone "$PWD"   # exit 3 → /unstuck
python3 skills/2-daily/merge-cleanup/scripts/attempt_record.py finish --index 0 --outcome resolved

# 8. Continue a previous run after repairs or a network outage
python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --primary "$HOME/Documents/GH Repos/XYZ-forge" --prefix XYZ-forge --prs 811 --closes <confirmed-set|none> --resume --execute

# 9. For this exact 3+ selection, first run the dry run, grouping step 2's combined-outcome
# assessment and step 5's independent whole-batch strategy review. Hold incompatible members
# and actual dependents; refresh narrowed pins/review before execution. Disjoint files alone
# do not establish compatibility. Supply the actual reviewed rationale, for example:
python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --primary "$HOME/Documents/GH Repos/XYZ-forge" --prefix XYZ-forge --prs 783,811,812 --closes <confirmed-set|none> --landing-plan direct --landing-reason "Reviewed contracts and intermediate states are compatible; direct order preserves rollback boundaries" --execute

# 10. Execute with group candidate landing plan (checklist, exits 0 without merging)
python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --primary "$HOME/Documents/GH Repos/XYZ-forge" --prefix XYZ-forge --prs 783,811,812 --closes <confirmed-set|none> --landing-plan group --landing-reason "Combine tightly coupled changes into staging branch" --execute

# 11. Propose landing groups from the open queue (read-only, GH-1894)
python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --primary "$HOME/Documents/GH Repos/XYZ-forge" --propose-groups

# 11b. Read-only plan: every open PR with a verdict, the sequence, pins and groups (GH-1904)
python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --primary "$TMPDIR/merge-plan-XYZ-forge-$(date +%F)" --plan

# 12. Build an approved group into one gated branch and one aggregate PR (needs "group_build": true)
python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --primary "$HOME/Documents/GH Repos/XYZ-forge" --prs 783@<sha>,811@<sha> --landing-plan group --landing-reason "Both change the relay turn contract" --build --closes none --execute

# 12b. Land 2+ approved PRs as merge commits from one clone: one suite run, one push, one reconcile (Forge, GH-1383)
python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --primary "$HOME/Documents/GH Repos/XYZ-forge" --prs 783@<sha>,811@<sha> --landing-plan local --landing-reason "Ledger-only overlap; approved and green" --closes none --execute

# 13. Land a held Slow Path PR under its SHA-bound receipt (dry run first, then add --execute)
python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --primary "$HOME/Documents/GH Repos/XYZ-forge" --prs 1234@<full-head-sha> --slow-path-receipt 1234@<full-head-sha> --closes <confirmed-set|none>
```

---

## Safety Guarantees

1. **Zero Data Loss:** Any dirty working tree, unpopped stash, ignored file in a linked worktree (`PRESERVE_IGNORED`), or unlanded commit automatically stops deletion and marks the checkout `PRESERVE_*`, naming the files or refs. The primary checkout is inspected first and by identity, so it can never be skipped by a scan filter. Anything the scanner cannot prove is preserved, naming the failed query.
2. **No Silent Primary Deferral:** every executing run refuses before merge, teardown, or symlink mutation while the primary is unready; only the operator can defer primary cleanup with `--allow-unready-primary`.
3. **Zero Process Interference:** Clones with active driver locks, active tick claims (from the event fold), or open file handles are detected and preserved; an unverifiable session is preserved too.
4. **Canonical Worktree Protocol:** Linked worktrees are always cleanly deregistered from git metadata.
5. **Governed Landing:** Every PR is gated on the ledger against the current integration head before it merges, verified `MERGED` after, then fast-forwarded, reconciled, emitted, committed, pushed, and verified clean/equal to the remote integration head before the next PR is looked at; any failure stops the run.
6. **Bounded Repair:** every repair attempt on a PR — the script's B1 and each caller rung — is counted in one record at the pinned coordinator under one lock; the third is refused wherever it starts, and a dependent of a parked PR is never attempted.


### Jog post-merge completion

When an origin-specific Jog primary pin exists, an `--execute` run, `--record-sweep` (which updates
the batch record and its issue) and `--marker` in every mode (it posts only with `--execute`) must name
that same checkout as `--primary`. A plan-only dry run (including `--prs-only` and `--scan-only`) may
use a fresh clone: it prints one warning that a real run would refuse there, and continues. It writes
no selection snapshot. When a valid `--prs` list reaches Phase 4, it still prints the
`Pinned for --execute: --prs N@sha,...` line for the real run from the pinned primary. Its forecast
and repair-budget checks read per-PR repair history from the pinned primary, which only it holds (GH-1797).
When the pin is missing and a listed PR maps to an open Jog row, the dry run warns in advance.
After successful merge/reconciliation and primary fast-forward, positively mapped issue/body
or branch references are intersected with existing Jog rows. The hook calls `jog land` in
that primary using committed execution bundles; it never reads a task clone's `.tick` cache.
A refusal stops advancement. Completion and `landing.json` ride the existing post-merge
commit/push step. Non-Jog PRs keep their existing behavior.

Until the separate automatic transition-push PR lands, a Jog run may leave owned primary
ledger changes/local supervisor commits. Inspect and publish those explicitly before invoking
merge-cleanup; Phase 0 still requires a clean, published, fast-forward-ready primary. Do not
use `--allow-unready-primary` to skip that checkpoint.

## Provenance

Issue tags were moved out of the headings and rule text above (GH-1690); this table maps each section to the issues behind it. A tag inside a code block is listed under its enclosing `##` section. Two tags stay inline because an unchanged script message or template quotes them: the merge-group heading and the batch-record template comment.

| Section | Issues |
|---|---|
| Recite this — verbatim, as the first thing in your first response | GH-944, GH-1064, GH-1383 |
| Two modes: the Forge overlay (default) and `--standalone` | GH-1576, GH-1656, GH-1662 |
| Project merge policy | #1131, GH-1159, GH-1383, GH-1475, GH-1894 |
| Landing without unrelated checkout teardown | GH-1470 |
| Phase 0: Primary On-Disk Checkout — always first, never by discovery | GH-1059 |
| Phase 1: Discover & Inventory | GH-534 (A.1), GH-722, GH-970, GH-1662 |
| Phase 2: Active Process & Session Inspection | GH-534 (A.4), GH-1226, GH-1597 |
| Phase 3: Git Safety & Worktree Verification | GH-534 (A.3), GH-728 |
| Phase 4: PR Matrix & Topological Sorting | GH-623, GH-1226, GH-1662 |
| Required checks and pinned heads (Phase 5 gate) | GH-1226, GH-1475, GH-1606, GH-1627 |
| CI-heavy repositories: plan merge groups before qualification (GH-1066) | GH-1066 |
| Required Landing Decision Checkpoint | GH-1066, GH-1158 |
| Planning-time landing forecast | GH-1158, GH-1452, GH-1470 |
| Planning before a landing: `--plan` and `/merge-prepare` (GH-1904) | GH-1904 |
| Group proposals and the opt-in group build (GH-1894) | GH-1894 |
| Phase 5: Safe Execution & Post-Merge Reconciliation | #444, #510, GH-623, GH-736, GH-789, GH-851, GH-852, #854 (D5), GH-1064, GH-1127, #1131, GH-1656 |
| Drive loop — how an agent runs this skill end to end | GH-623, GH-1064, GH-1127, GH-1452, GH-1470, GH-1475 |
| Continuation contract — do not hand back reversible steps | GH-985, GH-1383, GH-1475, GH-1606 |
| Batch issue protocol — script-owned record, for queues of two or more | GH-564, GH-831, GH-944, GH-1064 (moved the record from caller prose into the script), GH-1066, GH-1127, #1131, GH-1383 |
| Capability table (parity guard) | GH-1064, GH-1452, GH-1470, GH-1662, GH-1894, GH-1904 |
| CLI Usage | GH-623, GH-1066, GH-1894, GH-1904 |
| Automatic retirement after ready PR publication | GH-722, GH-970, GH-1193, GH-1493 |
| Jog post-merge completion | GH-1108 (delivery 1), GH-1470 |
| Slow Path AI recipe mode — caller-owned pre-landing review & receipt handoff | GH-1898, GH-1903, GH-1938 |
