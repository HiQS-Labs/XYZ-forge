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
| Intake registered and rated; recon done; plan drafted | Codex plan QA, then build the skill and smoke it |

## Observed problem and evidence

Open issues whose work already merged stay open: PRs say `Refs` / `Part of`, so GitHub never
auto-closes them. On 2026-11-30 an operator swept 75 open issues in BinoidCBD/LTVera-Pandas by hand
([BinoidCBD/LTVera-Pandas#1342](https://github.com/BinoidCBD/LTVera-Pandas/issues/1342)).
A script pass bucketed them without a model: 17 HOLD (an open PR still references the issue),
28 no evidence, 30 mentioned by a merged PR or commit. Three Haiku agents then judged the
mentioned ones; Opus QA closed 3, kept 15 as partly done, and left the rest open. No merged PR in
the last 300 used `closes #N`. Two QA lessons shape the design: QA overrode Haiku's KEEP on a
merge-sequence tracker whose PRs had all landed and whose boxes were all ticked (#1338), and kept
open any issue its merged PR says is still open (deploy step, tracked separately, remaining parts).

Base: `origin/development` at 977cbdf5. Prior-art scan found no existing skill or script that
closes landed-but-open issues. Nearest neighbours, checked per GH-1299 (mode before skill):

| Skill | Why it cannot carry this |
|---|---|
| `merge-cleanup` | Unit is a PR landing batch and clones. Its docs sweep and PDDA say it never closes an issue. Its 92K SKILL.md and 208K driver are the wrong weight for a read-mostly sweep; the operator chose standalone. |
| `10days` | Checks "already fixed" only to qualify issues for a marathon it then executes; never closes. |
| `pr-minder` | Unit is open PRs; closing is explicitly excluded. |
| `todo-list`, `close-the-loop` | Comment on issues a run touched; never close, never scan the backlog. |
| `radar` | Report-only SDLC coach; does not verify landed code or close. |

Reused, not rebuilt: `gh` and `git` only. The closing-keyword and `GH-N` regexes mirror
`skills/1-hourly/kickstart/scripts/build_queue.py` (`CLOSES`, `TITLE_GH`) but are not imported:
cross-skill imports are for large shared engines, and these are two one-line patterns.
No new `utils/py` entry (frozen by the GH-777 inventory ratchet; skill scripts live with the skill,
as in `prs-backfill` and `pr-minder`).

## Decisions

1. Standalone skill (operator default, plan QA found no counter-reason). Tier folder
   `skills/3-weekly/`: `skills/README.md` defines it as "cleanup sweeps", and `10days`, `radar`,
   `marathon-cleanup` and `merge-cleanup-deep` live there. `2-daily` is landing and driving work.
2. Tier 2 closes directly, with an evidence comment each, only at high or medium confidence and
   only after reading the code on the base branch. Closes use `--reason completed` so the existing
   `stateReason` completion sweep files the capture doc correctly.
3. Closing is the Costly part (visible to others, reopenable in one click, so Easy to reverse).
   Guards: Tier 0 re-run on the exact close set immediately before closing (`--only`); HOLD is
   never closed; report-only classes below.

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
comments on issues the sweep keeps open (so a rerun re-judges them; accepted cost, a skip list can
follow if the cost shows); no ledger or PDDA writes (the existing completion sweep reacts to the
closed issue state).

Rollback: delete the skill folder and its Skills Index row. Issues the sweep closed are reopened
one by one with `gh issue reopen`; each close comment carries the marker to find them.

## Design: Tier 0 script

`skills/3-weekly/stale-issues/scripts/stale_issues.py`, stdlib plus `gh` and `git`, read-only.

- Inputs: `--repo OWNER/NAME` (default: `gh repo view` of the cwd), `--repo-root` (git checkout for
  commit subjects, default cwd), `--base` (default: the repo's default branch), `--limit N`
  (default 75), `--only N,M` (re-check exact issues: refetch, skip any no longer OPEN).
- Pulls: open issues (`number,title,body,labels`); merged PRs into base
  (`number,title,body,headRefName`, limit 300); all open PRs; `git log origin/<base>` subjects.
  The script does not fetch; the SKILL.md tells the operator to `git fetch origin <base>` first and
  the output records `base_sha` so staleness is visible.
- Per issue it computes `closes_kw` (merged PR body has close/fix/resolve + `#N` or `GH-N`),
  `mentioned` (`#N`, `GH-N`, `ghN` in a merged PR title, body or branch, or a commit subject),
  `open_pr` (same match against open PRs), `shape` and `unchecked` / `checkboxes` counts.
  Matching ignores cross-repo `owner/repo#N`.
- Buckets, first match wins: `HOLD` (open_pr); `UMBRELLA` (title or labels match
  ledger/ballot/roadmap/daily/radar, always; or umbrella/checklist/tracking/tracker/Phase N unless
  `checkboxes>0`, `unchecked==0` and a merged PR is mentioned, which routes to `T1`); `T1`
  (closes_kw, `unchecked==0`) straight to Tier 2; `T2` (any mention, including closes_kw with
  unchecked boxes) to Haiku; `NONE`.
- Output: JSON on stdout (`repo`, `base`, `base_sha`, `generated_at`, `counts`, `truncated`,
  `issues[]` with bucket and evidence PR/commit ids); counts line on stderr. A list that hit its fetch
  limit is named in `truncated`, because "no evidence" then proves nothing. A failed `gh` or `git`
  call or an empty issue list exits nonzero with the reason; it never prints a clean zero.

## Design: Tiers 1 and 2 (SKILL.md instructions)

- Tier 1: only `T2` rows, at most 3 read-only Haiku agents, about 25 issues each. Each reads the
  issue body and comments and the evidence PRs' bodies and diffs, and returns one JSON line per
  issue: `CLOSE | PARTIAL | KEEP`, confidence, evidence (PR, SHA, file:line). Rules baked into the
  prompt: a PR that says the issue stays open, leaves a deploy step, is tracked separately or lists
  remaining parts means `PARTIAL` or `KEEP`; merged is enough, deployed is not required.
  No comments, labels or closes.
- Tier 2 (Sonnet or Opus only; a Haiku-class session stops after writing the Tier 1 report):
  re-check every `T1` row and every Tier 1 `CLOSE` against the issue's acceptance list by reading
  the code on `origin/<base>`, spot-check a sample of `KEEP`s, re-run Tier 0 with `--only` on the
  close set (any `HOLD` or non-OPEN is skipped), then
  `gh issue close N --reason completed --comment <evidence>` for high or medium confidence only.
  The comment carries a marker `<!-- stale-issues sweep -->`, the PR, merge SHA and file:line.
  Then file one summary issue in the compact house format (FYI line, closed list, partial list with
  reasons, per-tier counts so the funnel's savings show; detail in `<details>`).
- Idempotency: closed issues leave the open list, so a rerun cannot re-close; `--only` skips an
  issue that is no longer OPEN. Sandbox note: `gh` needs the sandbox off for TLS in this
  environment.

## Ordered implementation and acceptance

1. Write `stale_issues.py`. -> `python3 -I -m py_compile`; `--help` runs; about 100 lines.
2. Write `SKILL.md` (frontmatter `name`/`description`, procedure, guards, not-this-skill). Add the
   Skills Index row in `ARCHITECTURE.md`. -> `utils/pdda/pdda.sh run` zero errors.
3. Smoke, read-only against BinoidCBD/LTVera-Pandas, recorded in
   `TESTS-RESULTS/2026-11-30+GH-1738/` with `provenance.jsonl`:
   - main path: `--limit 75` on the real repo. -> counts sum to the issue total; spot-check one
     issue per bucket with `gh` (HOLD has an open PR naming it; a T2/T1 row's PR exists and is
     merged; a NONE row has no hit in `gh search`); `base_sha` present.
   - adjacent paths: (a) `--only` on a HOLD row, a T1/T2 row and a closed issue number (#1299,
     closed in the real run) -> HOLD stays HOLD, the closed one is skipped; (b) a wrong repo or a
     sandboxed TLS failure -> nonzero exit, no JSON counts. This is the red control: the empty/failed
     read must not look like "0 candidates".
   - Never close, comment or label during smoke. Receipt: the script contains no `gh` write verb
     (grep for `close`, `comment`, `edit`, `create` against its `gh` calls).
4. Existing gates: classify the diff with `utils/ci-route.sh`, run the classified gate in a
   disposable clone (docs route expected: `utils/pdda/pdda.sh run`).
5. Final Codex QA, PR to `development`, closeout comment on #1738.

Acceptance check for "what stops an unfixed candidate being reported delivered": step 3's spot
checks plus the red control; the script is the only machine-checked part, so its failure paths are
the ones exercised.

## Risks

- Substring and regex matching can over-match (`#12` inside a longer token is excluded by a digit
  boundary) or miss prose references; both degrade to a model judging, never to a close, because
  Tier 2 re-verifies code.
- The Haiku and Opus tiers are prose instructions: the script cannot enforce them. The one
  mechanical guard is the pre-close `--only` re-run.
- 2026-11-30 numbers: the brief says Haiku proposed 2 and QA added 2; the evidence issue says 3
  closed (two from Haiku, one tracker override). This plan cites the issue.

## Rating rationale

2026-11-30: rated 40/25/50/70. Severity low: a missing convenience, no data loss or blocked work.
Priority modest: an operator-requested skill with a real-run need. Appeal neutral 50. Effort 70:
one script of about 100 lines plus a SKILL.md. Recurrence: one manual sweep on 2026-11-30 in one
repo; trend unknown. No override score.

## Lessons Learned (For Future Agents)

Pending until the PR is final.
