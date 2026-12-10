---
name: 10days
description: >-
  Sweep GitHub issues opened or updated in an age window (default: last 10 days;
  adjustable, e.g. an 11-14-day slice) and execute the resulting marathon
  unattended. Trigger on "/10days", "run the 10 day sweep", or the operator's
  canned request to sweep recent GH issues, validate them, plan, preflight, and
  execute the marathon. Evaluates PRS 4-axis ratings (priority, severity, appeal,
  effort cheapness; calc sum + ovr overrides), verifies each issue is still valid,
  reproducible, and not already fixed (subagents check issue state, comments, and
  history), builds a marathon plan from the survivors, runs swarm-preflight, then
  cuts a branch and executes in a dedicated disposable full clone (worktree
  isolation or throwaway sub-clones for parallel lanes). Operator-authorized
  exception to the default "ask before cutting a branch / firing a marathon" rule
  (GUIDING-PRINCIPLES.md §8). Requires swarm-preflight.sh + marathon-plan.sh from
  the harness root, plus PROJECT/** + releases.db + gh + jq.
---

# /10days — recent-issue sweep → PRS rating prioritization → marathon → fire

PRS is the Product Release System, the RELEASES ledger ([definition](https://github.com/HiQS-Labs/XYZ-forge/blob/development/HOW-TO-USE.md#glossary--the-five-terms-youll-hit-first)).

Turn "what's landed in GitHub in the last N days that's still worth doing" into a fired
marathon, unattended. This is `start-marathon`'s more automated sibling: where
`start-marathon` stops at a plan and hands it to the operator, `/10days` carries the
plan through PRS rating evaluation, preflight, branch-cut, and execution in one run — because that is
literally what it was built for (a canned macOS text-replacement snippet that expects
one shot, no back-and-forth).

The canned request, verbatim (moved out of the description to fit the 1024-char loader limit,
GH-942): "look through recent GH issues within the last 10 days and check if they are still valid,
reproducible, not completed already... add each one to a marathon file, run preflight, cut a new
branch and execute on the marathon."

**Read this whole file before running anything.** The auto-fire behavior below is a
named exception to house convention, not an oversight — know why before you invoke it.

**Reviewed 2026-07-16 & Refined 2026-09-05** via `/consult --models agy` and `/relay-xyz` Codex:
incorporates PRS 4-axis rating system prioritization (GH-108: `pri/sev/appeal/effort`, `calc` sum,
and `ovr` manual overrides), full clone folder isolation per GH-564 and `WORKTREE-SAFETY.md`,
safe JSON in `find-doc.sh`, per-issue `swarm-preflight.sh` invocations, live marathon collision guards,
origin sync verification, and robust multi-lane execution containment.

## Guardrails (read first)

- **Sandbox off for `gh` and `git fetch`/`git push`** — every `gh` call and preflight
  run here fails under the Bash sandbox (TLS/keychain). Run with the sandbox disabled.
- **Running from a clone other than the operator's primary checkout?** The harness locator
  tries, in order: `XYZ_HARNESS`, then `XYZ_REPO_ROOT`, then a vendored harness, the
  repository it is run from, its own location, then a canonical clone. Run from elsewhere it
  can land on the primary checkout.
  Set `XYZ_HARNESS` to the harness clone you intend (the run's own clone when it is a harness
  clone). In every preflight call name both the capture and the tree: an absolute
  `--project-doc` (a relative path resolves against the harness, not the swept repository) and
  `--target-root "$MARATHON_CLONE"` (without it preflight checks `SWARM_PREFLIGHT_ROOT` when that
  is set, otherwise the tree of the clone the tool runs from). Do not use `--gh-issue` there: it looks the capture up in that clone's own
  `2-WORKING`, where the same number can mean another issue, and it does not see `1-INBOX`.
- **Auto-fire is intentional here, and only here.** `GUIDING-PRINCIPLES.md` §8 and the
  `start-marathon` skill both say never auto-fire a marathon —
  that default stands everywhere else in this repo. `/10days` was authorized by the
  operator (2026-07-16) to override the *pause*, not the *substance*: it still requires
  a clean working tree AND an idle coordination layer before cutting anything (Step 7),
  still runs every gate, still halts advancement on a red gate or a git-safety
  violation (bounded recovery only under Optional Flywheel coordination), and still prints every command it runs. If any precondition in Step 7
  fails, stop and report — do not force through it.
- **Prioritize via PRS 4-Axis Ratings & Manual Overrides (GH-108).**
  - The canonical task rating system has four 1–100 axes: **pri** (priority/queue position),
    **sev** (severity/pain if left undone), **appeal** (attraction/energy), and **effort**
    (cheapness/ease — inverted, so 100 = easiest/cheapest, 1 = hardest). Higher is better on every axis.
  - **`calc` = equal-weighted sum of the four axes (range 4–400).** High-scoring issues provide a
    strong signal to prioritize candidates into earlier marathon waves.
  - **`ovr` (operator override) = manual score on the 4–400 scale.** An `ovr` score overrides `calc`
    arithmetic and represents an explicit operator pin to the front of the queue. Always sort
    manual overrides ahead of calculated scores when selecting and ordering marathon candidates.
- **Execute in a Disposable Full Clone Folder, Not the Primary Checkout (GH-564 & WORKTREE-SAFETY.md).**
  - Linked worktrees isolate working-tree files but share `.git/config`, remotes, refs, hooks, and
    stashes with their parent clone. Running mutation-heavy gates (`validate.sh`, `test/*.sh`) in a
    linked worktree can contaminate or corrupt the parent clone's `.git/config` and origin URLs (GH-564).
  - Always run the marathon and test gate validation in a **dedicated disposable full clone folder**
    (e.g. `~/marathon-clones/10days-YYYY-MM-DD-<repo-slug>` or `~/marathon-clones/marathon-gh-<umbrella>-<slug>`).
  - Within the marathon, parallel runner subagents may use isolated worktrees (`isolation: "worktree"`)
    or disposable sub-clones for independent edits, but the parent repo must remain protected.
- **Never mark an issue "already done" without evidence.** A hunch is not evidence. A
  merged commit/PR must address the current ask. A capture in `PROJECT/3-COMPLETED`
  is a reconciliation clue, not proof that an open issue is delivered.
- **Check for a concurrently-running marathon before touching the branch, not just the
  current branch name.** A dirty tree, a non-empty `.tick/locks/`, or a fresh untracked
  `PROJECT/2-WORKING/MARATHON-*` directory all mean something else is mid-flight —
  cutting a branch or firing on top of that state will collide with it. Step 7 checks
  all three, not just `git branch --show-current`.
- **Parallel lanes run in isolated worktrees or sub-clones, not on the shared tree.** Dispatching
  concurrent Agent calls directly against one working tree is a containment violation
  (GUIDING-PRINCIPLES.md §3/§4) — two lanes writing at once with no isolation can orphan
  each other's commits. Step 7 uses the Agent tool's `isolation: "worktree"` or disposable full
  clones for every parallel lane.
- **A lane only ever touches its contract's `artifacts` allowlist.** No lane edits
  the roadmap ledger beyond the intake row/pointer line this skill itself registers in Step 4
  (executing modes only; `remediate` registers none).
- **Auto-drafted preflight contracts are a best-effort guess, not a verified fact —
  and the fix for a wrong guess has to land before firing, not in the after-the-fact
  report.** A wrong `artifacts` list makes `marathon-plan.sh`'s wave/collision map
  untrustworthy: two lanes it thinks are disjoint could actually touch the same file
  and race. Step 6.5 adds a cheap deterministic overlap check specifically to catch
  this before any wave runs concurrently, in addition to the Step 8 report flag.

## Optional Flywheel coordination

When the operator explicitly requests this sweep with
[flywheel](../../2-daily/flywheel/SKILL.md), use its work modes, bounded repair and
handoff contract around this workflow. 10days remains the batch owner: in default
`marathon` mode Flywheel does not substitute Jog dispatch, and in any mode Flywheel does
not silently re-enqueue issues, rescan to reset attempts, or add a second firing
approval. When the operator explicitly selects `10days` `serial` mode (Step 3.5), handing
committed survivors to [jog](../../2-daily/jog/SKILL.md) (after Step 4 / `conveyor`
preparation) or [start-task](../../1-hourly/start-task/SKILL.md) under that one batch
owner is permitted with no duplicate enqueueing and no auto-merge. This skill's named
auto-fire exception, preflight, collision checks, locks, limits and gates still apply.
Standalone 10days does not require Flywheel or Daily.

A red gate still halts wave advancement. In a Flywheel-coordinated run, preserve that
failure in the existing plan/results, make the smallest authorized affected-work repair
within the recorded budget, rerun the failed/relevant existing checks and recheck
readiness before continuing the same plan. Keep attempts and repair history; never
skip a failed wave, automatically restart, increase caps or bypass a gate. Ownership,
containment, git-safety violations or unknown causes remain held for resolution.
If recovery cannot satisfy these conditions, retain the partial result and next owner
in the Step 8 report. Ready PRs hand off to approval and merge-cleanup without rebuilding;
publication is not merge approval. Optional Daily synthesis remains observation-only.

## Preconditions — install once

Claude Code and Antigravity only scan their respective global skill directories, not this repo's
top-level `skills/`. Run this once from a harness clone:

```bash
bash skills/3-weekly/10days/install.sh   # symlinks this clone's skills/3-weekly/10days into ~/.claude/skills/ and ~/.gemini/config/skills/
```

## Procedure

### 0. Resolve harness root, confirm sweep target, and prepare full clone workspace

Resolve the harness root via the locator loop and evaluate its exported environment:

```bash
L=""
for candidate in "${XYZ_HARNESS:+$XYZ_HARNESS/skills/1-hourly/relay-xyz/find-harness.sh}" \
                 "$HOME/.claude/skills/relay-xyz/find-harness.sh" \
                 "$HOME/.codex/skills/relay-xyz/find-harness.sh" \
                 "$HOME/.gemini/config/skills/relay-xyz/find-harness.sh" \
                 "$HOME/.gemini/antigravity/skills/relay-xyz/find-harness.sh" \
                 "$HOME/.gemini/antigravity-cli/skills/relay-xyz/find-harness.sh" \
                 "$(git rev-parse --show-toplevel 2>/dev/null)/.claude/skills/relay-xyz/find-harness.sh" \
                 "$(git rev-parse --show-toplevel 2>/dev/null)/skills/1-hourly/relay-xyz/find-harness.sh"; do
  [ -n "$candidate" ] && [ -f "$candidate" ] && { L="$candidate"; break; }
done
[ -n "$L" ] || { echo "relay-xyz: locator not found — install the skill or set XYZ_HARNESS" >&2; exit 1; }
eval "$("$L" --env)"
```

Reference every harness script below as `$HARNESS/utils/…` — **not** bare `utils/…` paths, which
resolve to nothing (or to an unrelated `utils/` directory) in a vendored `.xyz/` install.

The two bundled scripts (Steps 1 and 2) ship beside this `SKILL.md`, so set `SKILL_DIR` to whatever
directory this file was loaded from — `~/.claude/skills/10days`, a clone's `skills/3-weekly/10days`, or a
vendored `.xyz/skills/3-weekly/10days` are all valid. Do **not** assume `skills/3-weekly/10days/` relative to the
swept repo; when sweeping a foreign repo that path does not exist:

```bash
SKILL_DIR=/absolute/path/to/this/skill/directory   # substitute the real one
```

**Confirm the target repository and prepare a verified, collision-free full clone folder (GH-564 & WORKTREE-SAFETY.md):**

```bash
TARGET_REPO="$(gh repo view --json nameWithOwner -q .nameWithOwner)"   # repo you intend to sweep
REPO_REMOTE="$(git remote get-url origin)"
REPO_SLUG="$(echo "$TARGET_REPO" | tr '/:' '--')"
SWEEP_DATE="$(date +%Y-%m-%d)"
SWEEP_TS="$(date +%Y%m%d-%H%M%S)"
MARATHON_CLONE="$HOME/marathon-clones/10days-${SWEEP_DATE}-${REPO_SLUG}-${SWEEP_TS}"

CURRENT_TOPLEVEL="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"

# Pre-clone coordination check: assert source repo has clean tree, no active locks, and no untracked plans
SOURCE_STATUS="$(git -C "$CURRENT_TOPLEVEL" status --porcelain 2>/dev/null || true)"
[[ -z "$SOURCE_STATUS" ]] || { echo "Fatal: source repo has uncommitted/dirty state ($SOURCE_STATUS)" >&2; exit 1; }

if [[ -d "$CURRENT_TOPLEVEL/.tick/locks" ]]; then
  SOURCE_LOCKS="$(ls "$CURRENT_TOPLEVEL/.tick/locks" 2>/dev/null || true)"
  [[ -z "$SOURCE_LOCKS" ]] || { echo "Fatal: source repo has active tick locks in .tick/locks/ ($SOURCE_LOCKS)" >&2; exit 1; }
fi

# Prepare unique dedicated disposable full clone (never reuse/reset an existing dirty workspace):
mkdir -p "$HOME/marathon-clones"
git clone "$REPO_REMOTE" "$MARATHON_CLONE"
cd "$MARATHON_CLONE"

# Unconditional assertion: must be inside verified full clone matching REPO_REMOTE
[[ -d ".git" ]] || { echo "Fatal: workspace is not a full clone root (.git missing or worktree)" >&2; exit 1; }
[[ "$(git config --get remote.origin.url 2>/dev/null)" == "$REPO_REMOTE" ]] || { echo "Fatal: origin URL mismatch" >&2; exit 1; }

# Establish canonical base tracking checkout in the disposable clone before planning:
BASE_BRANCH="${XYZ_BASE_BRANCH:-development}"
git fetch origin "$BASE_BRANCH" --quiet
git checkout "$BASE_BRANCH"
git reset --hard "origin/$BASE_BRANCH"
[[ "$(git rev-list --count HEAD..origin/"$BASE_BRANCH")" -eq 0 ]] || { echo "Fatal: HEAD is behind origin/$BASE_BRANCH" >&2; exit 1; }
```

Run every subsequent step from the swept repo's **root** in the full clone.

### 1. Pull the candidate window (deterministic — no judgment calls)

```bash
bash "$SKILL_DIR/scan-issues.sh" [MAX_DAYS] [MIN_DAYS]   # default: 10 0  (last 10 days)
```

`MAX_DAYS` is how far back the window opens; `MIN_DAYS` (default 0 = today) is how
close to today it closes. Use the two-argument form to carve out a slice that skips a
range another sweep already owns — e.g. `scan-issues.sh 14 11` covers issues 11-14
days old and deliberately excludes the last 10 days.

Emits one JSON object per OPEN issue updated in the window (`{number, title, createdAt,
updatedAt, url, labels}`), sorted by issue number. This is a plain `gh issue list`
wrapper — it makes no validity/completion judgment, so it is safe to re-run and diff.

### 2. Cheap local reconcile and PRS ratings lookup

For every issue number from Step 1:

1. **Doc & Bucket Check:**
   ```bash
   bash "$SKILL_DIR/find-doc.sh" <N>
   ```
   - `bucket: "3-COMPLETED"` → reconcile the current open issue against delivery evidence in Step 3; never exclude on folder location alone.
   - `bucket: "2-WORKING"` with `has_contract: true` → preflight contract exists; route through Step 3 for freshness check.
   - `bucket: "1-INBOX"` with `has_contract: true` → a capture that carries a contract and has not started; route it through the Step 3 freshness check and reuse it if it is current, instead of writing a second one.
   - `bucket: null` or `has_contract: false` → needs full Step 3 check and contract authoring in Step 4.

2. **PRS Ratings Extraction & Validation (GH-108):**
   Query the canonical ledger for existing ratings; capture frontmatter is a read-back display, not a competing rating source:
   ```bash
   python3 "$HARNESS/utils/py/releases_app.py" roadmap list --json   # once; match rows by issue_url
   ```
   There is no `roadmap show` subcommand. Run the listing once, then look each issue up by its full `issue_url` (or by `repo_slug` with `gh_number`). The listing spans every repository the ledger tracks, so a number alone can pick another repository's row. An issue with no row has no stored rating.
   - **Validate & Recompute Stored Ratings**:
     - Verify each axis (`rating_pri`, `rating_sev`, `rating_appeal`, `rating_effort`) is an integer in range `[1, 100]`.
     - Always recompute `calc = rating_pri + rating_sev + rating_appeal + rating_effort` (range `[4, 400]`) rather than trusting stored sums.
     - If `rating_ovr` (`ovr`) is present: verify it is an integer in range `[4, 400]`. If malformed or out of range, preserve its value and mark the item HELD for the operator; never clear it automatically.

**Gotcha to carry into Step 3:** a `grep_present` probe is a *bug marker*. It reads fixed
when the defective text is gone from the file, however the repair is written; a missing
file reads blocked. A `grep_absent` probe is *wording*: it reads fixed only when a chosen
pattern appears, so it rejects a correct repair worded differently. Write a bug marker, or a
probe that runs the behavior, and declare the witness receipt the lane must leave. Use
`grep_absent` only where the issue itself defines those words. Read a stale doc's own probe
definitions before trusting its verdict — don't assume "has a contract" means "verdict is
current."

### 3. Validity / reproducibility / completion / PRS evaluation fan-out (subagents)

For every issue that survives Step 2, spawn subagents (batch in groups of ~5-6 concurrent) to answer, with receipts:

- `gh issue view <N> --json title,body,comments,state,labels,url` — read the actual ask, comments, and any operator-posted scores.
- **Requirement & Blocker Validity Filter:** Apply [`sanity-check`](../../1-hourly/sanity-check/SKILL.md). EXCLUDE requires affirmative evidence of delivery, duplication, supersession or not being a work item. Low risk alone is not exclusion. Unknown reproduction, access, requirements or ownership means HELD with reason and next owner. Apply risk deferral only when explicitly requested for this batch; retain deferred items in Held.
- **Policy forks are held here, not after research.** When an issue offers alternative routes and does not choose one, return `HELD` with the choice and who makes it. Researching it first spends a research child on an item no contract can be written for. An ordinary implementation choice is not a policy fork; it stays with the builder.
- **Ledger & PRS cross-check:** read existing ratings and operator overrides by full issue identity. Follow [start-task's rating policy](../../1-hourly/start-task/SKILL.md#task-rating-policy): four 1–100 axes, appeal 50 unless explicitly set by the operator, higher effort score means cheaper. Preserve existing operator values; do not infer appeal from clarity or change scores to improve rank.
- **Provisional assessment only:** for missing or incomplete ratings return a justified proposal, uncertainty and recurrence evidence/coverage limits. Do not write the ledger, force a rescore or clear an override. Malformed overrides stay HELD for the operator. These Step 3 children do cheap validity triage, not the full medium research checklist for every scanned issue. In an executing mode, only the parent writes a selected item's rating after its real capture exists in Step 4. In `remediate` mode nobody writes it: the draft carries this provisional assessment with `ratings_provisional: true`.
- `git log --all --oneline -i --grep="#<N>\b" --grep="GH-<N>\b"` — commit evidence.
- `gh pr list --state merged --search "<N> in:body"` (and `--search "#<N>"`) — merged PR evidence.
- `gh pr list --state open --search "<N>" --json number,title,state,isDraft,mergeable,reviewDecision,url` — open PR evidence. If an open PR already addresses `#<N>`, classify the issue as `HAS-PR` (do not build a duplicate PR). Route behind/conflicting/failing/stale open PRs to [`pr-minder`](../../2-daily/pr-minder/SKILL.md) and green, review-ready mergeable PRs to [`merge-cleanup`](../../2-daily/merge-cleanup/SKILL.md) (operator-approved landing only; never auto-merge).
- If a capture doc exists (from Step 2), read its own "Status" table and frontmatter.

Return one structured verdict per issue:

```json
{
  "issue": N,
  "decision": "INCLUDE|HAS-PR|HELD|EXCLUDE",
  "next_owner": "parent preparation owner, pr-minder, merge-cleanup, or named decision owner",
  "reason": "...",
  "evidence": ["commit abc123 fixes this", "..."],
  "open_prs": [],
  "already_done": false,
  "duplicate_of": null,
  "needs_contract": true,
  "prs": {
    "pri": 70,
    "sev": 80,
    "appeal": 50,
    "effort": 75,
    "calc": 275,
    "ovr": null,
    "effective_score": 275,
    "is_manual_override": false,
    "provisional": true
  }
}
```

**Prioritization Rules:**
- `effective_score` = `ovr` if present and valid (`[4, 400]`), else recomputed `calc` (`pri + sev + appeal + effort`).
- **Manual override items (`is_manual_override: true`) are operator pins**: rank them at the very front of the candidate queue regardless of arithmetic.
- **High calculated scores (`calc >= 250`, or `sev >= 75` / `pri >= 75`)**: serve as a strong signal to prioritize the candidate into earlier waves.
- `INCLUDE` is provisional eligibility, not preparation completion or admission. `HAS-PR` keeps open-PR survivors out of Step 4–7 build paths and hands them to `pr-minder` or `merge-cleanup` in the Step 8 HAS-PR Ledger. `HELD` keeps the task and reason visible but removes it from the fire list; it is a report disposition, not a new queue state. `EXCLUDE` needs the affirmative evidence above; a failed reproduction alone is HELD.

> **Runtime-aware reproducibility (`runtime:*`-labeled issues only).** If an issue carries a
> `runtime:bash` label, reproduce it under `XYZ_PYTHON=0` before ruling it not-reproducible or
> already-fixed: since the default flipped, a plain repro runs the Python twin, so a Bash-path bug
> won't surface and would be falsely `EXCLUDE`d as "already done." `runtime:python`/`runtime:parity`
> reproduce under the default path. These labels exist only in `xyz-3-agents-swarm`, so this is a
> silent no-op for any other repo the sweep runs against.

### 3.5. Execution mode routing (choose after Step 3 triage)

Step 3 `HAS-PR`, `HELD`, and `EXCLUDE` items do **not** enter execution. For the committed `INCLUDE` survivors (ordered by `ovr` → `calc` → `sev` → `pri`), select one downstream mode — reusing existing owners with zero new queues, runners, or schemas:

1. **`remediate` (prepare-only):** run Step 4's research ([`conveyor`](../../1-hourly/conveyor/SKILL.md) RAW research-depth policy) and draft each item's capture and `Swarm Preflight Contract` in a scratch file outside every checkout (under `$TMPDIR`), run `swarm-preflight.sh --dry-run` on that draft (absolute `--project-doc`, `--target-root "$MARATHON_CLONE"`), and **stop before execution**. This mode writes nothing to the repository and nothing to the ledger: no capture doc, no doc move, no `roadmap pickup`, `rate` or `repoint`, no commit. Its only write is one comment on each item's tracking issue whose first line is `Research draft from /10days prepare-only — not started; no ledger row.`, followed by the draft capture and contract, the provisional ratings, and the dry-run's exit code and evaluated commit. On a rerun, edit the comment that carries that first line instead of adding another. Ledger rows and committed captures are written only when an executing mode (`serial`, `marathon`, or a hand-off to `jog` or `start-task`) takes the item up, starting from that draft. Report ready (dry-run exit 0) versus `HELD` items, with each research-draft comment's URL, and hand off to `jog`, `start-task`, or `marathon` in Step 8.
2. **`serial` (JIT prepare → execute one item at a time):** walk selected `INCLUDE` survivors serially in priority order so an unready or blocked item stays `HELD` while independent survivors continue. Two existing execution owners are supported:
   - **Multi-harness (`conveyor` → `jog` / `kickstart`):** prepare each selected item through Step 4 / `conveyor` to `swarm-preflight` exit 0, then enqueue and execute it serially through [`jog`](../../2-daily/jog/SKILL.md) (`--builder codex|agy --reviewer <distinct>`, optionally supervised under [`kickstart`](../../1-hourly/kickstart/SKILL.md)). Preserve `jog`'s strict deterministic admission — never pass raw prose or uncontracted items to `jog_run.py`.
   - **Direct raw-to-PR (`start-task`, including single-harness setups):** execute each selected survivor serially through [`start-task`](../../1-hourly/start-task/SKILL.md) (fresh sibling full clone off `origin/<base>`, capture + PRS rating, grounded recon, surgical implementation, target-repo checks, ready PR against `<base>`, safe clone retirement).
     - **Narrow single-harness exception:** when and only when the operator explicitly selects `10days` `serial` single-harness mode (for example, a Claude-Code-only machine where cross-model review is explicitly deferred to PR review), that operator selection takes precedence over `start-task` Step 6/8's unavailable-reviewer stop rule (`skills/1-hourly/start-task/SKILL.md:235`) **for that run only**, without modifying `start-task` globally. Target-repository mandatory deterministic tests/gates remain non-negotiable. Every PR and issue closeout comment **must** carry `start-task`'s verbatim disclosure (**Independent review did not run.** plus one factual line stating cross-model review is deferred to PR review), must never claim cross-model approval, must never silently substitute headless Claude as a multi-harness builder, and must never auto-merge.
3. **`marathon` (default — parallel waves):** run Steps 4 → 5 → 6 → 6.5 → 7 as below, strictly over exit-0 preflighted items.

**A preflight run reads the local base branch as committed, not the working tree and not the
remote.** `swarm-preflight.sh` evaluates each probe in a temporary worktree at the contract's
`target.ref`, as that ref resolves in the tree being checked: the `--target-root` clone, else
`SWARM_PREFLIGHT_ROOT` when it is set, else the tool's own clone. A dry-run and Step 6's live run both do this. After a long
sweep the local `development` can be behind the remote, and the run then describes an older tree
without saying so in its verdict. It evaluates the branch the contract's `target.ref` names,
which need not be `$BASE_BRANCH`. Before a preflight run that a claim rests on, fetch in that
clone, then bring that local branch level with the remote: `git merge --ff-only
"origin/<branch>"` from the branch itself, or `git fetch origin "<branch>":"<branch>"` from any
other branch. Run the dry-run with `--format json` and require
`freshness.evaluated_ref_commit` to equal `git rev-parse "origin/<branch>"`. A live run writes
the same field to `freshness.json`, but only when it passes readiness: a dry-run or a blocked
live run writes no file, so read the field from its JSON output. If they differ, the run did not read the remote's
tree: stop and redo it. If they still differ, leave that branch alone and hold the item for the
operator, naming both commits. Otherwise cite the commit you checked.

### 4. Research selected work, then prepare its capture and contract

The parent commits a bounded candidate set from Step 3 in its selection/recon note
before research. Shortlisting is not committed selection; selection is not admission.
For each selected unprepared item, consume [Conveyor's research-depth policy](../../1-hourly/conveyor/SKILL.md#research-depth-and-raw-intake): one read-only medium research child by default, deeper investigation on concrete risk/effort evidence, explicit deferral only on request. Record the numeric deadline and remaining authorized budget before dispatch; exhausted budgets forbid launch. In an executing mode, reuse applicable full preparation through the existing `1-INBOX` / `2-WORKING` `has_contract` freshness route and Steps 5–6. In `remediate` mode, copy a reusable doc into the scratch draft and run only the dry-run described in Step 3.5; Steps 5–6 write a plan and a packet, so `remediate` never runs them. Do not repeat adequate research merely because this is a new sweep.

Research children must not run Conveyor Steps 3–6, write captures or ledger rows,
publish, or execute. The parent alone synthesizes the capture after research and
performs pickup below. An item held during research remains in the note; do not
create a dangling row or fake contract. Step 3 HELD/EXCLUDE items receive no
selection/rating write. Continue independent selected items. Daily-goals intake
belongs to Conveyor; this skill retains its age-window entrypoint.

> **The acceptance criteria are COPIED, never restated (GH-400).** Everything downstream —
> preflight, the packet, the relay file, the builder, the reviewer — reads this doc; the issue
> text itself reaches none of them. So the moment you summarise the acceptance block, your summary *is*
> the contract for the builder and the reviewer; preflight alone compares it with the issue.
> Measured case:
> `rebalance-OS` #202 required a malformed row be *"proven to be either reconciled or surfaced,
> never silently dropped"*; the capture doc this step wrote asked instead to assert *"the actual
> current behavior (drop the row)"*; two independent marathon runs then delivered a test named
> `malformed_source_row_is_dropped`, and every gate reported success. Summarise the *background*
> as much as you like. **Reproduce the `## Acceptance` block byte-for-byte** (re-wrapping to ~80
> columns is fine — nothing else is). `swarm-preflight` now re-fetches the issue and refuses to
> emit a packet on unexplained divergence, so a restatement here does not merely risk a wrong
> build, it hard-fails the lane at Step 6.
>
> Only this checklist is inlined into the builder packet, less the dropped items. While the doc
> has an `## Acceptance` section, a checkbox written anywhere else in it never reaches the
> builder as a criterion. Without that section preflight inlines up to 25 checkboxes from the
> whole doc. To add a criterion, put it in this block itself and declare it as an `[added]`
> entry with its reason: preflight checks each declaration against the block and refuses one
> that does not match. It checks declarations only when it can read the issue's own
> `## Acceptance` criteria. When the issue has no such section or cannot be fetched, preflight
> reports the comparison as `unknown` and checks no declaration; that is not approval.

For each selected item whose research supports preparation:

- **Doc already exists** (1-INBOX, 2-WORKING or 3-COMPLETED): after Step 3 confirms the current ask remains unfinished, reuse the canonical doc and move it to `2-WORKING` through the target repo’s supported lifecycle/repoint procedure if needed. In `remediate` mode leave it where it is and unedited: copy it into the scratch draft and make every change there. Preserve historical delivery evidence and record the remaining or reopened scope; ambiguous identity or scope stays HELD rather than creating a duplicate. Then add a `## Swarm Preflight Contract` block if `has_contract` was false.
  In an executing mode, refresh displayed frontmatter ratings and override fields from the ledger after pickup below; never write proposed scores as authoritative. In `remediate` mode the ratings stay provisional in the draft.
  **If it has no `## Acceptance` section and the issue does, add one — copied verbatim.**
- **No doc exists**: author `PROJECT/2-WORKING/GH-<N>-<slug>.md` in an executing mode. In `remediate` mode write it only as the scratch draft, never in the repository. Use this repo's
  standard capture-doc frontmatter (`gh_issue`, `source`, `title`, `status`, `created`,
  `updated`, `owner`, `doc_type`, `rating` (GH-108: `"pri/sev/appeal/effort <pri>/<sev>/<appeal>/<effort> · calc <calc>"`), `rating_ovr` (nullable integer `4–400`), `is_manual_override` (`true|false`), `ratings_provisional: true`, `goal`), where **`source` is the full tracking-issue URL** so a
  reader can diff the doc against the issue it claims to implement in one step. Give it an `## Acceptance` section copied
  verbatim from the issue's, plus a research-grounded contract. In an executing mode, populate rating display fields only from the post-pickup ledger read-back; in `remediate` mode, from Step 3's provisional assessment, with `ratings_provisional: true`:

  ```markdown
  ## Swarm Preflight Contract
  ```json
  {
    "target":      { "repo": ".", "ref": "development" },
    "gate":        "bash validate.sh",
    "fix_probes":  [ /* supported by the issue and research receipt; detect unfinished behavior */ ],
    "artifacts":   [ /* files the issue names, or the subagent identified as the touch surface */ ],
    "remediation": { "source": "issue#<N>", "criteria": "<one-line SUMMARY for ranking — NOT the definition of done; that is the verbatim ## Acceptance block>" },
    "lanes":       { "agy_safe": [], "orchestrator_only": [ /* kernel/.tick paths, if any */ ] }
  }
  ```
  ```

  **`source:` is always the tracking issue (GH-425).** It must name this repository and the
  `gh_issue` number, not merely an issue with the same number in another repository. When an
  issue originated elsewhere, retain that URL under the established free-text `related:` field
  instead; do not delete it or put it in `source:`. For example:

  ```yaml
  gh_issue: 94
  source: https://github.com/Acme/tracking-repo/issues/94
  related:
    - "https://github.com/Upstream/origin-repo/issues/2 — originating issue"
  ```

  Preflight validates `source:` against the target repository and tracking issue. `related:`
  remains context rather than a new linted schema: it preserves the cross-repo provenance while
  keeping the gate's tracking-issue check deterministic.

  For a `runtime:bash`-labeled issue, set the gate to `"env XYZ_PYTHON=0 bash validate.sh"` so the
  lane verifies against the Bash path the bug actually lives on, not the Python default (again, a
  no-op outside `xyz-3-agents-swarm`, where the label is absent).

  **A gate is a program, optionally followed by a script.** Preflight takes the first word as the
  program: `bash` or `sh` with a script path, a path to an executable, or a program on `PATH`.
  For `bash` or `sh` it takes the first word after the options as a script that must exist, so
  `bash -c` with command text, and a leading assignment, are both refused with exit 5. Prefix
  the assignment with `env`. With `env` first, preflight checks only that `env` is on `PATH`,
  not the script behind it: confirm that the script exists in the swept tree.

  Mark it explicitly in the doc body: *"Contract auto-drafted by /10days from the issue and research receipt — artifacts/lanes not yet operator-verified."* Link the receipt and retain its unknowns; the report in Step 8 must surface every auto-drafted contract by name. Research grounding does not replace preflight, overlap checks or independent review.

- **When a criterion genuinely cannot be carried as written** — unreachable in this repo,
  superseded by later work, or deliberately split across lanes — do **not** quietly rewrite the
  list. Keep the issue's wording and record the delta in a section preflight can check:

  ```markdown
  ## Acceptance — deviations from the issue

  - [dropped] <verbatim issue criterion> — reason: <why>
  - [changed] <verbatim issue criterion> -> <replacement> — reason: <why>
  - [added]   <new criterion> — reason: <why>
  ```

  Each entry needs a real `— reason:`, and the entries must reconcile the two lists **exactly**:
  an entry naming a criterion that is not actually different is rejected, so the section cannot
  become a rubber stamp. This is the only supported way to diverge; there is no env-var bypass,
  because a deviation should live in the doc where the next reader finds it.

- **Audit the guess like `start-marathon` does**: do the declared `artifacts` paths
  actually exist (or, for a new file, does the issue actually call for creating one at
  that path)? Does the set plausibly match the issue's real subject, not a generic or
  copy-pasted guess? A contract that fails this sniff test is a placeholder — its
  collision map cannot be trusted. Mark it HELD with `needs_contract`, reason and next owner in the Held section; remove it from this run’s Step 5 intersection and fire list.

- **One parent-owned pickup, after the capture exists and before Step 5 or execution dispatch.** Executing modes only: `remediate` skips this step and writes no ledger row. Verify the real canonical document path and full issue URL, then preview and apply:

  ```bash
  python3 "$HARNESS/utils/py/releases_app.py" roadmap pickup --issue-num <N> \
    --issue-url <ISSUE_URL> --doc-path <EXISTING_CAPTURE_PATH> --rated <P>/<S>/<A>/<E> --dry-run
  # Inspect the preview, then repeat without --dry-run.
  python3 "$HARNESS/utils/py/releases_app.py" roadmap list --json
  ```

  Never omit `--doc-path` for an item without a capture: the writer can invent a nonexistent path. Pickup preserves an existing row's rating/override. If the existing row is unrated, use `roadmap rate --issue-num <N> --rated <P>/<S>/<A>/<E>` with its retained `--ovr` when present, preview first, without `--force`; hold a refusal instead of bypassing it. A justified re-rate must preserve the operator override explicitly and record why; no automatic forced rescore. Read back the exact issue/row/path and all four scores, then refresh capture frontmatter from that read-back, including preserved overrides. Run `releases_app.py check`. Follow the repo's supported promotion/repoint procedure for `2-WORKING`; legacy repos keep their existing pointer writer. No child or earlier shortlist write substitutes for this step.

### 5. Build and rank the marathon file

```bash
QUEUE_PLAN_ROOT="$MARATHON_CLONE" "$HARNESS/utils/marathon-plan.sh" --write --deep
```

`--deep` delegates to `$HARNESS/utils/swarm-preflight.sh --dry-run` per ready item for an
authoritative freshness verdict while ranking; it does not choose research depth (slower, needs network — that's fine,
`gh`/network access is already required by this point). Writes
`PROJECT/2-WORKING/MARATHON-PLAN-<today>.md` — this is "the marathon file" the
operator's snippet refers to. Read its Held/Flagged section: anything held here drops
out of the fire list in Step 6, with the reason already stated by the planner.

`QUEUE_PLAN_ROOT` binds the planner's roadmap and its output folder to the swept clone; without
it the planner plans the clone it lives in. Its delegated dry-run cannot be bound that way: it
reads each capture and the tree from the clone the planner lives in, and reports only an exit
code, never the commit it read. So call the swept clone's own planner when it has one, and
otherwise drop `--deep` and leave freshness to Step 6. Before dropping an item the planner held
after a dry-run, recheck it with an explicit dry-run, after levelling the branch as described
before Step 4:
`"$HARNESS/utils/swarm-preflight.sh" --project-doc "$DOC" --target-root "$MARATHON_CLONE" --dry-run --format json`.

**`marathon-plan.sh` ranks the ENTIRE ROADMAP ledger, not just this sweep's issues —
filter its waves down to this run's candidate set and order by effective PRS score before treating anything as fireable:**
1. Intersect the plan’s assigned items with this sweep’s committed selected set that completed Step 4 and is not HELD. Drop unrelated, unselected or held issues.
2. Order surviving issues by **effective PRS score**:
   - **Manual overrides (`ovr`)** first — operator front-of-line pins supersede calculated arithmetic.
   - **Highest `calc` sums (`pri + sev + appeal + effort`)** next.
   - Secondary tiebreakers: highest `sev` (severity), then highest `pri` (priority).
3. Respect the planner's zone constraints (kernel ≤ 1 per wave) and wave serialization, slotting the highest-scored candidates into the earliest available wave slots.

### 6. Preflight the fire list — one issue per invocation

```bash
for DOC in <absolute paths of the surviving issues' capture docs>; do
  "$HARNESS/utils/swarm-preflight.sh" --project-doc "$DOC" --target-root "$MARATHON_CLONE"
done
```

**Run it once per issue, never bundled** (`--gh-issue N --gh-issue M` in one call is a
different feature — `merge-contracts.mjs` folds every listed issue into *one* packet, so
a single invalid contract fails the *entire* bundle and stops filtering per-issue; that
is not what this step needs). No `--dry-run` — this run is going to fire, so let it
write the real packet, one per issue. Read the verdict per exit code: `0` ready · `3`
contract missing/invalid · `4` stale/already landed · `5` not marathon-ready · `6`
blocked/missing-target · `7` ambiguous. Exit 4 alone is not delivery evidence: an
invalid or wrong-polarity probe can also produce it. Hold and investigate the actual
reason; only affirmative delivery evidence permits exclusion/proposed closure.
Only exit-0 issues carry into Step 6.5. Every nonzero outcome remains HELD unless
supported exclusion evidence exists, with exit code, reason and next owner in the
Step 8 report. Never silently disappear an issue from the count.

**An `exit 5` reading `acceptance criteria diverge from issue #N` is your own Step 4 output being
rejected (GH-400), not a defect in the issue.** Preflight re-fetched the issue and found the doc's
`## Acceptance` block says something the issue does not. Fix it by going back to the doc and copying
the issue's block verbatim — or, if the difference is deliberate, by declaring it under
`## Acceptance — deviations from the issue` as Step 4 specifies. Do **not** work around it by
deleting the doc's acceptance section (a doc with none, against an issue that has one, is refused
too) and do not drop the issue from the run on these grounds. The check reports `unknown` and does
not block when it simply cannot see the issue (no `gh`, unauthenticated, offline, or an issue with
no `## Acceptance` section), so a green run offline is not evidence the criteria were verified —
the packet says which of the two it was.

### 6.5. Cross-issue artifact-overlap check — before any wave runs concurrently

`marathon-plan.sh` already groups exit-0 issues into waves by disjoint `artifacts`
sets. That grouping is only as trustworthy as the contracts feeding it, and Step 4 can
include auto-drafted ones. Before accepting a wave's concurrency as safe:

- Diff every pair of lanes slotted into the same wave: do their `artifacts` lists
  literally intersect (a bug in the planner or the contract) or does either lane's
  underlying issue body/title mention a file path that appears in the other lane's
  `artifacts`? Either signal is enough.
- Any lane pair with a hit — **serialize them**: move one to the next wave regardless
  of what the planner computed. This costs wall-clock time, not correctness; the
  planner's wave grouping is an optimization, not a safety guarantee, once an
  auto-drafted contract is in the mix.
- Log every serialization decision so Step 8 can report it — a silently-reordered wave
  is still a surprise the operator should see.

### 7. Cut the branch, commit planning artifacts, and execute — no pause (see Guardrails)

**Preconditions & Collision Predicates — verify inside the dedicated full clone workspace:**

```bash
BASE_BRANCH="${XYZ_BASE_BRANCH:-development}"

# 1. Assert not already on a marathon/* branch
CURRENT_BRANCH="$(git branch --show-current)"
[[ "$CURRENT_BRANCH" != marathon/* ]] || { echo "Fatal: already on a marathon branch ($CURRENT_BRANCH)" >&2; exit 1; }

# 2. Assert no active tick locks / claims
ACTIVE_LOCKS="$(ls .tick/locks/ 2>/dev/null || true)"
[[ -z "$ACTIVE_LOCKS" ]] || { echo "Fatal: active tick locks found in .tick/locks/" >&2; exit 1; }

# 3. Assert no foreign untracked marathon plan in PROJECT/2-WORKING
FOREIGN_UNTRACKED_PLANS="$(git status --porcelain --untracked-files=all -- PROJECT/2-WORKING 2>/dev/null | grep -E '^\?\?[[:space:]]+PROJECT/2-WORKING/MARATHON-' | grep -v "MARATHON-PLAN-${SWEEP_DATE}.md" || true)"
[[ -z "$FOREIGN_UNTRACKED_PLANS" ]] || { echo "Fatal: foreign untracked marathon plan found: $FOREIGN_UNTRACKED_PLANS" >&2; exit 1; }
```

If any check fails, stop and report which one, and do not touch the branch.

Then:

1. **Branch Cut & Planning Artifact Commit**:
   - Cut branch from canonical base: `BRANCH_NAME="${packet_suggested_branch:-marathon/10days-${SWEEP_DATE}}" && git checkout -b "$BRANCH_NAME"`.
   - Stage and commit the deliberate intake capture docs (including any `1-INBOX` moves), marathon plan, and updated roadmap ledger:
     ```bash
     git add -A -- PROJECT/1-INBOX PROJECT/2-WORKING releases.db releases.sql
     if [[ -f "ROADMAP.md" ]]; then git add ROADMAP.md; fi
     git commit -m "chore(marathon): initialize 10days marathon plan and roadmap ledger for ${SWEEP_DATE}"
     ```
   - Assert clean working tree before dispatching lane agents:
     ```bash
     [[ -z "$(git status --porcelain)" ]] || { echo "Fatal: uncommitted state remaining after plan commit" >&2; exit 1; }
     ```
   - Ensure the final PR targets `$BASE_BRANCH` (`development`), never `main`.
2. Execute per the proven **Marathon execution pattern (GH-221 builder/orchestrator split)**:
   - **Claude Code is the orchestrator and reviewer**, not a default builder. It plans waves, dispatches builder lanes, and verifies emitted artifacts / test gates.
   - **Agy CLI and Codex CLI are the default headless builders** (`--builder agy` / `--builder codex`, subscription-billed / cost-blind).
   - **Claude CLI is NOT a builder by default** — use a headless Claude CLI builder only with explicit user confirmation/cost acknowledgement.
   - Walk the MARATHON-PLAN doc's waves in order, respecting any Step 6.5 serialization:
     - Within a wave, dispatch one builder turn per lane with `isolation: "worktree"` (or in dedicated disposable sub-clones beneath the full clone) to prevent concurrent lanes from writing over each other. Respect zone caps (kernel ≤ 1 per wave).
     - Each lane agent writes only inside its contract's `artifacts` allowlist.
   - After all of a wave's lane agents return, before merging any lane's worktree
     commit(s), verify that lane's worktree base against the marathon branch's start
     commit: `git merge-base --is-ancestor <marathon-branch-start-sha> <lane-worktree-HEAD>`.
     **Confirmed live 2026-07-17 (GH-225): `isolation:"worktree"` lanes can silently
     branch from a stale historical commit instead of the marathon branch** — do not
     assume the ancestry check will pass. If it passes, fast-forward/merge as normal. If
     it fails, the worktree is based on a stale/unrelated point — **cherry-pick the
     lane's specific new commit(s) onto the marathon branch instead; never `git merge`
     the isolation branch wholesale** in that case, or it silently reintroduces every
     already-superseded file state between the stale base and the marathon branch tip.
     Merge/cherry-pick each lane **one at a time** (not concurrently) so the branch ref
     never has two writers racing it.
   - Once a lane's commit(s) are merged and no unique state remains, remove its
     clean worktree with `git worktree remove <path>`. If removal refuses because
     uncommitted or untracked files remain, preserve the worktree and report its
     path/state for owner reconciliation; never force-remove it. Do this for every lane in the wave, right alongside the
     gate check below — left as-is, a run with several parallel lanes accumulates
     orphaned worktree directories under the repo's git metadata across sessions. A
     removal failure does not stop the run: record the lane, path, and error for the
     Step 8 report and continue.
   - After a wave's merges land, run its gate (the contract's `gate`, default
     `bash validate.sh`) **before starting the next wave.** Running this gate inside the
     full clone folder ensures tests cannot contaminate the primary repo (GH-564). A red gate
     halts wave advancement — do not advance to the next wave or force-merge. Report
     the failure in Step 8 and retain the branch. Only a Flywheel-coordinated run may
     use the bounded recovery contract above before continuing; otherwise leave it
     held for the operator to inspect.
3. Commit per lane/wave with a message referencing the GH issue number(s) it closes.

### 8. Report

One final summary, always — even (especially) on a partial or stopped run:

- **Scan Window & Intake Counts**: N days scanned, total open issues reviewed, and **Mode selected** (`remediate` | `serial` (`conveyor→jog` or `start-task` [single-harness?]) | `marathon`).
- **HAS-PR Ledger**: every `HAS-PR` issue with open PR number(s), current PR state (green/mergeable vs. behind/conflicting/failing/draft), and handoff owner (`pr-minder` or `merge-cleanup`; never auto-merged here).
- **PRS Ratings & Prioritization Table**:
  - Issue number, title, 4-axis ratings (`pri/sev/appeal/effort`), `calc` sum, `ovr` override, effective score, and ranking verdict.
  - Explicitly highlight any **manual overrides (`ovr`)** and high-scoring quick wins.
- **Exclusion Ledger**: affirmative delivery / duplicate / superseded / not-a-work-item evidence.
- **Held**: unresolved reproduction/access/product decisions, requested risk deferral, research/contract/preflight/planner holds, exhausted budgets and unprocessed selected IDs. Keep reason, evidence, remaining budget and next owner/action. Held is not excluded or dispatched.
- **Preparation**: selected set, medium/deep/reuse/explicit-deferral decision and source receipt for each item, rating read-back and preserved overrides. Paper checks prove instruction consistency only; real behavior and runtime admission require their own evidence.
- **A `remediate` run reports what it prepared, not an execution.** In place of ledger read-back
  and the Execution Ledger below, give each item's provisional ratings, research-draft comment URL
  and dry-run outcome (exit code and evaluated commit), and state `not executed`. Executing modes
  report rating read-back under Preparation and fill in the Execution Ledger.
- **Execution Ledger** (executing modes):
  - Included and fired issues, with their issue numbers, branch, and final commit(s).
  - Full clone folder path used for execution.
  - Every **auto-drafted contract**, named individually, flagged for operator review.
  - Every **Step 6.5 serialization** — which lane pairs were pulled out of a concurrent
    wave and why, so a wave that ran slower than expected isn't a mystery.
  - Every gate result per wave (green/red) and, if red, exactly where the run stopped.
  - Every **worktree-cleanup failure** — lane, worktree path, and the `git worktree
    remove` error — if any lane's worktree failed to remove after its merge. Never
    silently ignore a leftover worktree; if none failed, say so explicitly (all
    worktrees removed cleanly).
  - Branch name, and whether it's ready for a PR or still mid-marathon.

Never mask a stopped run as a finished one — an honest partial report is the point of
this whole skill (GUIDING-PRINCIPLES.md §8: the operator decides, but only if they know
what actually happened).

## Bundled deterministic scripts

- [`scan-issues.sh`](scan-issues.sh) — Step 1, the GH window pull. No judgment calls.
- [`find-doc.sh`](find-doc.sh) — Step 2, the capture-doc lookup for one issue number. No
  judgment calls.

Both exist so the mechanical parts of this sweep run byte-identical every time instead
of being re-typed as ad hoc `gh`/`ls`/`grep` one-liners each invocation.
