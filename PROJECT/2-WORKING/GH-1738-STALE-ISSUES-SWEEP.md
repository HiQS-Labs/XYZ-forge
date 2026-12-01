---
title: "GH-1738: stale-issues skill, a funnel for closing already-landed issues"
status: "Working"
created: 2026-11-30
updated: 2026-11-30
owner: Claude
gh_issue: 1738
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1738
goal: A standalone skill that finds open issues whose work already merged, with a deterministic script tier first so models only judge the ambiguous remainder.
doc_type: feature
---

# GH-1738 — stale-issues skill

## Status

| What was just completed | What's next |
|---|---|
| Intake registered and rated; recon done; plan revised after Codex plan QA round 1 (FAIL, all findings adopted) | Plan QA round 2, then build the skill and smoke it |

## Observed problem and evidence

Open issues whose work already merged stay open: PRs say `Refs` / `Part of`, so GitHub never
auto-closes them. On 2026-11-30 an operator swept 75 open issues in BinoidCBD/LTVera-Pandas by hand
([BinoidCBD/LTVera-Pandas#1342](https://github.com/BinoidCBD/LTVera-Pandas/issues/1342)).
A script pass bucketed them without a model: 17 HOLD (an open PR still references the issue),
28 no evidence, 30 mentioned by a merged PR or commit. Three Haiku agents then judged the
mentioned ones; Opus QA closed 3, kept 15 as partly done, and left the rest open. No merged PR in
the last 300 used `closes #N`. Two QA lessons shape the design: QA overrode Haiku's KEEP on a
merge-sequence tracker whose PRs had all landed and whose boxes were all ticked (#1338), and kept
open any issue its merged PR says is still open (deploy step, tracked separately, remaining parts)
or whose code on the base branch was still missing (#1285).

Base: `origin/development` at 977cbdf5. Prior-art scan found no existing skill or script that
closes landed-but-open issues. Nearest neighbours, checked per GH-1299 (mode before skill):

| Skill | Why it cannot carry this |
|---|---|
| `merge-cleanup` | Unit is a PR landing batch and clones. It lands PRs that may auto-close issues; its completion sweep files docs after an issue closes and never closes one itself. Its 92K SKILL.md and 208K driver are the wrong weight for a read-mostly sweep; the operator chose standalone. |
| `10days` | Checks "already fixed" only to qualify issues for a marathon it then executes; never closes. |
| `pr-minder` | Unit is open PRs; closing is explicitly excluded. |
| `todo-list`, `close-the-loop` | Comment on issues a run touched; never close, never scan the backlog. |
| `radar` | Report-only SDLC coach; does not verify landed code or close. |

Reused, not rebuilt: `gh` and `git` only. The reference and closing-keyword matching is written for
this script with its own boundary rules (below); `skills/1-hourly/kickstart/scripts/build_queue.py`
(`CLOSES`, `TITLE_GH`) is a precedent, not a model: its patterns are case-sensitive for `GH-N`, have no
terminating boundary (`Fixes #12abc` matches 12) and do not recognise `gh12` branch names or `GH-N`
after a closing keyword. Kickstart is not changed. No new `utils/py` entry (frozen by the GH-777
inventory ratchet; skill scripts live with the skill, as in `prs-backfill` and `pr-minder`).

## Decisions

1. Standalone skill (operator default, plan QA round 1 confirmed). Tier folder `skills/3-weekly/`:
   `skills/README.md` defines it as "cleanup sweeps", and `10days`, `radar`, `marathon-cleanup` and
   `merge-cleanup-deep` live there. `2-daily` is landing and driving work.
2. Tier 2 closes directly, with an evidence comment each, only at high or medium confidence and
   only after reading the code on the base branch. Closes use `--reason completed` so the existing
   `stateReason` completion sweep files the capture doc correctly. This is post-merge reconciliation,
   not the "close at merge" of PDDA decision 4, which governs the merge step.
3. Closing is the Costly part (visible to others; reopenable in one click, so Easy to reverse).
   Guards: one resolved repo slug and base used for every read and write; a fail-closed pre-close
   re-check (Tier 2, step 3); HOLD never closed; protected classes report-only.

## Smallest bet and non-goals

Outcome sought: operators stop spending model tokens judging issues a 100-line script can settle,
and stop leaving landed work open. Smallest viable bet: one SKILL.md plus one stdlib script
(`stale_issues.py`, about 100 lines) that does Tier 0 only; Tiers 1 and 2 are instructions in the
SKILL.md run by the invoking model with its own agent tool. Rejected: a mode of `merge-cleanup`
(operator choice, weight); a Python orchestrator that spawns models (needs credentials and a
runner, and the harness already provides Agent); an LLM-only fan-out (the 2026-11-30 run showed
about 60% of issues settle with no model).

Non-goals: no new tests or suite (GH-831); no PR-template change; no change to how other skills
word `Closes` / `Refs` (noted as follow-ups in the PR); no daemon, schedule or multi-repo loop; no
comments on issues the sweep keeps open (an unmarked KEEP is simply re-judged on a rerun: Tier 1 is
read-only, so that costs tokens, not state); no ledger or PDDA writes (the existing completion sweep
reacts to the closed issue state); no change to kickstart.

Rollback: delete the skill folder and its Skills Index row. Issues the sweep closed are reopened
one by one with `gh issue reopen N -R OWNER/REPO`; each close comment carries the marker to find them.

## Design: Tier 0 script

`skills/3-weekly/stale-issues/scripts/stale_issues.py`, stdlib plus `gh` and `git`, read-only (no
`gh` write verb appears in it). Usage captured by the SKILL.md as
`python3 -I "$SI" … > temp/stale-issues/candidates.json` (stdout is the JSON; a counts line goes to stderr).

**Repo identity.** One slug is resolved once: `--repo OWNER/NAME`, else `gh repo view` of
`--repo-root` (default cwd). Every `gh` read passes `-R <slug>`, and the output records it. Before the
script reads local commits it parses `git -C <repo-root> remote get-url origin` to `owner/name`; a
mismatch with the resolved slug exits 2 ("checkout is not <slug>"), so a Forge checkout can never supply
commit evidence for an LTVera scan. The base defaults to the repo's default branch (`gh repo view`) and is
used for the merged-PR query and `git log origin/<base>`.

**Pulls.** Open issues (`number,title,body,labels,comments`, limit N, default 75; `--only N,M` fetches
each with `gh issue view` instead and skips any no longer OPEN); merged PRs into base
(`number,title,body,headRefName,mergeCommit`, limit 300); all open PRs (`number,title,body,headRefName`,
limit 1000); `git log origin/<base>` as `sha subject` (max 3000). The script never fetches; the SKILL.md
tells the operator to `git fetch origin <base>` first, and the output records `base_sha`. A merged list or
issue list that hit its limit is named in `truncated` (diagnostic: "no evidence" proves less). An **open-PR
list that hit its limit is fatal** (exit 3), because an omitted PR might be the one that makes an issue HOLD.
Any failed `gh`/`git` call, or an empty list from a call that must return rows, exits nonzero with the
reason; it never prints a clean zero. An empty open-issue list is a valid result only when the call
succeeded (`counts` all zero, exit 0); `--only` on numbers that are all closed prints an empty `issues`
and a `skipped` list, exit 0, distinct from a failed read.

**Reference matching.** One regex finds same-repo references with explicit boundaries, case-insensitive:
`#N` not preceded by a word char, `/`, `.` or `-` (so `other/repo#12` and `abc#12` do not count);
`GH-N` or `ghN` not preceded by an alphanumeric (so `feat/gh12-fix` and `XYZ-forge-gh12-x` count, `high5`
does not); and a qualified `owner/repo#N` only when it equals the resolved slug. The digits must end at a
non-word char (`#12abc`, `#120` do not count for 12). `closes_kw` is a closing keyword (close/closes/closed,
fix/fixes/fixed, resolve/resolves/resolved), then optional colon and spaces, then such a reference, in a
merged PR body.

**Per-issue signals.** `closes_kw` (merged PR numbers), `mentioned` (merged PR title, body or branch, or a
commit subject), `open_pr` (the same match against open PRs), `unchecked` and `checkboxes` (counts of
`- [ ]` and `- [x]` lines), `swept` (an existing comment contains the marker
`<!-- stale-issues sweep -->`). Evidence entries are `{kind: "pr", number, sha}` using the PR's merge
commit, or `{kind: "commit", sha}`.

**Buckets, first match wins:**

1. `HOLD`: `open_pr` non-empty.
2. `SWEPT`: marker present (a reopened or already-handled issue is never closed or commented twice).
3. `UMBRELLA`: report only, never closed by the sweep. Title or labels match
   umbrella/ledger/ballot/roadmap/daily/radar/checklist/tracking/Phase N.
4. `TRACKER`: title matches `merge[- ]sequence`, `checkboxes>0` and `unchecked==0` (after rules 1-3, so
   an umbrella-worded or held tracker never lands here). Goes to Tier 2, which must prove every listed
   `#N` landed (merged PR) or is closed (issue) before closing; any outstanding child keeps it open.
   Merge-sequence trackers with unticked boxes report as `UMBRELLA`.
5. `T1`: `closes_kw` non-empty and `unchecked==0`: straight to Tier 2.
6. `T2`: any mention (including `closes_kw` with unticked boxes): Tier 1 (Haiku), then Tier 2.
7. `NONE`.

Output: JSON with `repo`, `base`, `base_sha`, `generated_at`, `counts`, `truncated`, `skipped` and
`issues[]` (`number`, `title`, `bucket`, signals, evidence). Counts also go to stderr.

## Design: Tiers 1 and 2 (SKILL.md instructions)

Both tiers use the resolved `repo` and `base` from the JSON. Every `gh` write passes `-R <repo>` (or the
full issue URL) and every code read is against `origin/<base>` of a checkout whose origin matches `repo`
(the script already refused a mismatch).

- **Tier 1** reads `T2` rows only: at most 3 read-only Haiku agents, about 25 issues each. Each reads the
  issue body and comments and the evidence (`gh pr view` body and diff for `pr` entries, `git show <sha>`
  for `commit` entries) and returns one JSON line per issue: `CLOSE | PARTIAL | KEEP`, confidence,
  evidence. No comments, labels or closes. The leave-open rules below are in its prompt too.
- **Leave-open rules (apply to every Tier 2 row, whichever tier sent it: `T1`, `T2` and `TRACKER`).**
  Verdict is `PARTIAL` or `KEEP` when: the merged PR or the issue says the issue stays open, leaves a
  deploy step, is "tracked separately" or lists remaining parts; any acceptance item has no matching
  code on `origin/<base>` (the #1285 case: a condition still missing); unticked boxes remain; or evidence
  is only a commit whose change cannot be read. Merged is enough; deployed is not required.
- **Tier 2** (Sonnet or Opus only; a Haiku-class session stops after writing the Tier 1 report):
  1. Re-check every `T1` and `TRACKER` row and every Tier 1 `CLOSE` against the issue's acceptance list by
     reading the code on `origin/<base>`; spot-check a sample of Tier 1 `KEEP`s. `TRACKER`: verify each
     listed PR merged and each listed issue closed with `gh`.
  2. Evidence for a commit-only row: the commit must be reachable (`git merge-base --is-ancestor <sha>
     origin/<base>`) and `git show` must show the change; otherwise the row is report-only.
  3. **Fail-closed pre-close re-check.** Run Tier 0 again with `--only <close set>`. A number may be closed
     only if that run exited 0 with no `truncated` open-PR condition, returned a fresh row for it, and the
     fresh bucket is `T1`, `T2` or `TRACKER` (not `HOLD`, `SWEPT`, `UMBRELLA`, `NONE`) with evidence
     unchanged. A missing or skipped (non-OPEN) row is dropped; a changed bucket or evidence goes back
     through step 1.
  4. `gh issue close N -R <repo> --reason completed --comment <evidence>` for high or medium confidence
     only. The comment starts with `<!-- stale-issues sweep -->` and gives the PR or commit, SHA and
     file:line on the base branch.
  5. File one summary issue in `<repo>` in the compact house format (FYI line first): per-tier counts
     (so the funnel's savings show), the closed list with evidence, the held list with each hold reason
     (the open PR), the partial/kept list with reasons, and `UMBRELLA`/`SWEPT` rows counted. Detail in
     `<details>`.
- Idempotency: a close adds the marker, and `swept` rows are never closed or commented again, including
  a reopened issue; closed issues leave the open list; `--only` skips non-OPEN. Sandbox note: `gh` needs
  the sandbox off for TLS in this environment.

## Ordered implementation and acceptance

1. Write `stale_issues.py`. -> `python3 -I -m py_compile`; `--help` runs; about 100 lines.
2. Write `SKILL.md` (frontmatter `name`/`description`, procedure, guards, not-this-skill). Add the
   Skills Index row in `ARCHITECTURE.md`. -> `utils/pdda/pdda.sh run` zero errors; `utils/ci-route.sh`
   routes the diff to the docs gate (round 1 probed this: `route=docs`, `tier=1`).
3. Smoke, read-only (the script has no write verb; Tier 2 is walked with `echo`, never executed),
   recorded in `TESTS-RESULTS/2026-11-30+GH-1738/` with `provenance.jsonl`. The one-time `git fetch
   origin development` in the LTVera checkout is a separate step from the script smoke.
   - Main path: `--repo BinoidCBD/LTVera-Pandas --repo-root <LTVera checkout> --base development
     --limit 75`. -> exit 0; `issues` nonempty; bucket counts sum to the issue total; `base_sha`
     present; spot-check with `gh` one issue per bucket present (HOLD: an open PR names it; T1/T2/TRACKER:
     the cited PR is merged, with its merge commit; commit-only evidence reachable from base if any row
     has it; NONE: no hit in a bounded `gh pr list --search` / `git log --grep`).
   - Adjacent path A (rerun): `--only` on one row from each of HOLD and an eligible bucket, plus a closed
     number (#1299). -> HOLD stays HOLD; the eligible row survives `--only` unchanged; the closed one is in
     `skipped`; all-closed input exits 0 with empty `issues` (distinct from a failed read).
   - Red controls (each must fail the way the plan says): a Forge checkout with an LTVera `--repo` -> exit
     2, no commit evidence; a wrong repo slug -> nonzero, no JSON counts; a sandboxed TLS failure ->
     nonzero (not "0 candidates"); `--limit 1` with a stub forcing the open-PR cap is not possible
     without a test double, so the cap is checked by running with the internal open-PR limit overridden
     by `STALE_ISSUES_OPEN_PR_LIMIT=1` (documented as a diagnostic knob) -> exit 3.
   - Reference-matching probe on the shipped regex, quoted in the receipt: `Fixes GH-12` and
     `feat/gh12-fix` count for 12; `#120`, `#12abc`, `other/repo#12` and `high5` do not.
   - Tier 2 walkthrough (manual, read-only): follow the SKILL.md Tier 2 steps by hand on one complete case
     (an issue whose code is on base, for example #1299 or #1250, closed in the real run, read
     from base code) and one incomplete case (for example #1285 or #1208, per the run report), printing
     `echo gh issue close … -R <repo>` for the complete case only. -> the incomplete case ends KEEP/PARTIAL
     with zero close commands; the complete case prints a repo-bound would-close command citing base
     file:line; nothing is executed.
4. Existing gates: `utils/ci-route.sh` classification of the real diff, then the classified gate in a
   disposable full clone (docs route expected: `utils/pdda/pdda.sh run`).
5. Final Codex QA, PR to `development`, closeout comment on #1738.

What stops an unfixed candidate being reported as delivered: the script cannot decide that; it only
narrows candidates. The decision is the Tier 2 leave-open rules plus step 3's re-check, exercised by the
walkthrough above (incomplete case rejected, complete case accepted) and by the red controls on the
script's refusal paths.

## Risks

- Regex matching can over- or under-match prose references; both degrade to a model judging or to
  `NONE`, never straight to a close, because Tier 2 re-verifies code and re-runs Tier 0 fail-closed.
- The Haiku and Opus tiers are prose instructions; the script cannot enforce them. The mechanical guards
  are the repo-identity check, the fatal open-PR cap, the `swept` marker and the pre-close re-check.
- A commit-only mention gives weaker evidence than a PR; it closes only if the change is readable and
  reachable from base.
- 2026-11-30 numbers: the brief says Haiku proposed 2 and QA added 2; the evidence issue says 3
  closed (two from Haiku, one tracker override). This plan cites the issue.

## Rating rationale

2026-11-30: rated 40/25/50/70. Severity low: a missing convenience, no data loss or blocked work.
Priority modest: an operator-requested skill with a real-run need. Appeal neutral 50. Effort 70:
one script of about 100 lines plus a SKILL.md. Recurrence: one manual sweep on 2026-11-30 in one
repo; trend unknown. No override score.

## Lessons Learned (For Future Agents)

Pending until the PR is final.
