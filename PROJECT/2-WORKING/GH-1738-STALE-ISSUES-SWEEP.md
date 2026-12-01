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
| Intake registered and rated; recon done; plan revised twice after Codex plan QA rounds 1 and 2 (both FAIL, all findings adopted). Round 3 (the cap) ended FAIL, STATUS Escalated, on the `TRACKER` rule only. **No implementation written.** | Operator decision on the tracker rule (see "Blocked: plan QA escalated"), then one more plan-QA round, then build |

## Blocked: plan QA escalated at the round cap

Round 3 left two blockers, both about the `TRACKER` class (the narrow exception that lets Tier 2 close a
merge-sequence tracker like #1338): its required-child extractor counts every `#N` on a checked
checklist line (a verification line "comment landed SHA on #1251 and #1338" makes OPEN #1251 and a
self-reference required children, so the plan's own precedent fails its own rule), and the walkthrough
never replays the same all-checked tracker with one child OPEN. Everything else the reviewer checked
passed (placement, repo binding, protected classes, marker, summary, evidence, docs routing).
Recommended resolution (Easy to reverse, simplest): drop `TRACKER` from v1. Every `merge[- ]sequence`
title becomes report-only `UMBRELLA` with a `tracker_done` flag (all boxes ticked) so the operator can
close it by hand; this also matches #1738's own guard ("never close umbrella/ledger/ballot issues
automatically"). It removes the extractor, the prose rule, `checklist_refs` and the tracker replays.
The alternative keeps the exception and needs an explicit-subject rule for checklist items plus the paired
open-child/terminal-child replay. Either way another plan-QA round, outside the default 3-round cap,
needs the operator's go-ahead.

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
`<!-- stale-issues sweep -->`), `checklist_refs` (`TRACKER` rows only) and `content_sha` (SHA-256 of the
title, body and every non-marker comment body, so any edit or new comment changes it). Evidence entries are `{kind: "pr", number, sha}` using the PR's merge
commit, or `{kind: "commit", sha}`.

**Buckets, first match wins:**

1. `HOLD`: `open_pr` non-empty.
2. `SWEPT`: marker present (a reopened or already-handled issue is never closed or commented twice).
3. `UMBRELLA`: report only, never closed by the sweep. Title or labels match
   umbrella/ledger/ballot/roadmap/daily/radar/checklist/tracking/Phase N.
4. Every title matching `merge[- ]sequence` is assigned here, so none can fall through to T1/T2:
   `TRACKER` if `checkboxes>0` and `unchecked==0` (after rules 1-3, so an umbrella-worded or held
   tracker never lands here); otherwise report-only `UMBRELLA` (unticked boxes, or no checklist at all,
   so its scope is not machine-readable). The tracker's **required set is its checklist lines**: the
   script emits `checklist_refs` (the `#N` on `- [x]` lines). Tier 2 must prove each is a merged PR or a
   closed issue before closing. A reference outside the checklist (prose) does not join the required set,
   except that an open PR or issue the prose describes as in scope, or whose scope is ambiguous, keeps
   the tracker open; one described as held, excluded or removed is ignored. This conservative rule is
   what #1338 needs (its checklist all ticked, the open PR #1314 named in prose as held).
5. `T1`: `closes_kw` non-empty and `unchecked==0`: straight to Tier 2.
6. `T2`: any mention (including `closes_kw` with unticked boxes): Tier 1 (Haiku), then Tier 2.
7. `NONE`.

Output: JSON with `repo`, `base`, `base_sha`, `generated_at`, `counts`, `truncated`, `skipped` and
`issues[]` (`number`, `title`, `bucket`, signals, evidence). Counts also go to stderr.

## Design: Tiers 1 and 2 (SKILL.md instructions)

Both tiers use the resolved `repo` and `base` from the JSON. Every `gh` write passes `-R <repo>` (or the
full issue URL) and every code read is against `origin/<base>` of a checkout whose origin matches `repo`
(the script already refused a mismatch).

- **Tier 1** reads `T2` rows only: at most 3 read-only Haiku agents at medium effort where the invoking
  harness supports an effort setting, about 25 issues each. Each reads the
  issue body and comments and the evidence (`gh pr view` body and diff for `pr` entries, `git show <sha>`
  for `commit` entries) and returns one JSON line per issue: `CLOSE | PARTIAL | KEEP`, confidence,
  evidence. No comments, labels or closes. The leave-open rules below are in its prompt too.
- **Leave-open rules (apply to every Tier 2 row, whichever tier sent it: `T1`, `T2` and `TRACKER`).**
  Verdict is `PARTIAL` or `KEEP` when: the merged PR or the issue says the issue stays open, leaves a
  deploy step, is "tracked separately" or lists remaining parts; any acceptance item has no matching
  code on `origin/<base>` (the #1285 case: a condition still missing); unticked boxes remain; or evidence
  is only a commit whose change cannot be read. Merged is enough; deployed is not required.
- **Tier 2** (Sonnet or Opus only; a Haiku-class session stops after writing the Tier 1 report):
  1. For every `T1` and `TRACKER` row and every Tier 1 `CLOSE`, read the issue body and comments and the
     evidence bodies (not only Haiku's referral), apply the leave-open rules, and check the acceptance list
     against the code on `origin/<base>`; spot-check a sample of Tier 1 `KEEP`s. Record, per row, the
     reviewed `content_sha`, the reviewed `base_sha` and the cited file:line. `TRACKER`: verify each
     `checklist_refs` entry is a merged PR or closed issue with `gh`, and apply the prose rule above.
  2. Evidence for a commit-only row: the commit must be reachable (`git merge-base --is-ancestor <sha>
     origin/<base>`) and `git show` must show the change; otherwise the row is report-only.
  3. **Fail-closed pre-close re-check.** Run Tier 0 again with `--only <close set>`. A number may be closed
     only if that run exited 0 with no `truncated` open-PR condition, returned a fresh row for it, and the
     fresh bucket is `T1`, `T2` or `TRACKER` (not `HOLD`, `SWEPT`, `UMBRELLA`, `NONE`) with the same
     evidence and the same `content_sha` as reviewed. A missing or skipped (non-OPEN) row is dropped. A
     changed bucket, evidence or `content_sha` (any edit to the issue or a new comment) goes back through
     step 1. If `base_sha` advanced, re-read each cited file:line at the new base first.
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
   - Tier 2 walkthrough (manual, read-only, no code added): the historical issues #1299 and #1250 are
     closed now, and #1250 had unticked items, so they are used only for the base-code evidence read
     (`git show origin/development:<file>` at the cited file:line), not as OPEN cases. The OPEN
     decision path is replayed from captured inputs: a throwaway `gh` shim kept in the receipt directory
     (about 25 lines, printed in the receipt; never installed or registered) serves JSON captured from the
     real `gh` for one eligible case modelled on #1299 (state OPEN, merged PR #1300 with its merge commit,
     a closing keyword, an acceptance list, no open PR). A live OPEN eligible `T1`/`T2` row from the main
     run is used instead when one exists. The SKILL.md Tier 2 steps 1-5 are then followed by hand for:
     the positive; an incomplete variant (acceptance item without base code, as #1285); a leave-open
     variant (body edited to add "Leave this open until rollout", so `content_sha` changes and the row
     returns to QA, which emits no close); HOLD (an open PR now references it); newly protected (title
     now contains "roadmap", bucket `UMBRELLA`); capped (`STALE_ISSUES_OPEN_PR_LIMIT=1`, exit 3);
     missing/skipped (state CLOSED); and the merge-sequence cases: a zero-checklist title with an OPEN
     child (`UMBRELLA`, no close) and an all-terminal checklist tracker (reaches QA as `TRACKER`). Each
     decision prints `echo gh issue close N -R <repo> --reason completed …` only for a passing row.
     -> positive: survives `--only`, prints one repo-bound would-close command citing base file:line;
     every variant: nonempty verdict and evidence, zero would-close commands; nothing is executed against
     GitHub.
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
