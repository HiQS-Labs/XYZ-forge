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
| Plan QA Approved at round 4. Skill, script, index row and manual smoke built. **Final Codex QA FAIL in all four rounds (round 4 operator-authorised, last)**; every finding fixed, the round-3 and round-4 fixes are unreviewed. Draft PR [#1745](https://github.com/HiQS-Labs/XYZ-forge/pull/1745) opened against `development`, not approved; `development` integrated (ledger row replayed via the CLI) | Operator review of the draft PR; decide whether to accept it unreviewed or authorise another review |

## History: plan QA escalated at the round cap (resolved)

Round 3 left two blockers, both about a `TRACKER` class (a narrow exception that let Tier 2 close a
merge-sequence tracker like #1338): its required-child extractor counted every `#N` on a checked
checklist line (a verification line "comment landed SHA on #1251 and #1338" made OPEN #1251 and a
self-reference required children), and the walkthrough never replayed one all-checked tracker with a
child OPEN. Everything else the reviewer checked passed. Resolution (operator, 2026-11-30): remove the
exception, its child extractor and its paired replay. Merge-sequence, ledger, roadmap, ballot and
umbrella issues are report-only; a person closes them by hand and the sweep never auto-closes them.

## Observed problem and evidence

Open issues whose work already merged stay open: PRs say `Refs` / `Part of`, so GitHub never
auto-closes them. On 2026-11-30 an operator swept 75 open issues in BinoidCBD/LTVera-Pandas by hand
([BinoidCBD/LTVera-Pandas#1342](https://github.com/BinoidCBD/LTVera-Pandas/issues/1342)).
A script pass bucketed them without a model: 17 HOLD (an open PR still references the issue),
28 no evidence, 30 mentioned by a merged PR or commit. Three Haiku agents then judged the
mentioned ones; Opus QA closed 3 (#1299, #1250, #1338), kept 15 as partly done, and left the rest
open. A follow-up comment on #1342 closed #1305 as well, for 4 in total. No merged PR in
the last 300 used `closes #N`. QA lessons shape the design: it kept open any issue its merged PR says
is still open (deploy step, tracked separately, remaining parts) or whose code on the base branch was
still missing (#1285), and it treated daily ledgers, ballots and roadmaps as trackers. The two
tracker-shaped closes (#1338 merge-sequence, #1305 roadmap) were human QA judgment calls; v1 leaves
that class to a person (Decisions, item 4).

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
4. Operator decision, 2026-11-30: no auto-close exception for trackers. Merge-sequence, ledger,
   roadmap, ballot and umbrella issues are report-only; a person closes them by hand. This keeps
   #1738's own guard ("never close umbrella/ledger/ballot issues automatically"), and it deletes the
   tracker child extractor, its prose rule and its paired replays rather than refining them. Reversible:
   a later version can add a tracker class with an explicit-subject rule. One extra plan-QA round
   (round 4) was authorised beyond the 3-round cap for this revision only; a fail there stops the task.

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
one by one with `gh issue reopen N -R github.com/OWNER/REPO`; each close comment carries the marker to find them.

## Design: Tier 0 script

`skills/3-weekly/stale-issues/scripts/stale_issues.py`, stdlib plus `gh` and `git`, read-only (no
`gh` write verb appears in it). Usage captured by the SKILL.md as
`python3 -I "$SI" … > temp/stale-issues/candidates.json` (stdout is the JSON; a counts line goes to stderr).

**Repo identity.** One slug is resolved once: `--repo OWNER/NAME`, else `gh repo view` of
`--repo-root` (default cwd). Every `gh` read passes the host-qualified selector `-R github.com/<slug>`, and the output records it as `repo`. Before the
script reads local commits it parses `git -C <repo-root> remote get-url origin` (HTTPS, SCP and ssh://
forms) to `host` and `owner/name`; a mismatch with the resolved repo's host (from `gh repo view`) or slug
exits 2 ("checkout is not <host>/<slug>"), so neither a Forge checkout nor a same-named repo on another
host can supply commit evidence. Only github.com repos are supported: a repo resolved on another host exits 2
(after the checks, every `gh` read, and the JSON `repo` that Tier 1/2 reuse for every `gh` write, carry the
host-qualified selector `github.com/OWNER/NAME`, so no command depends on the CLI's default host). (Added after final QA rounds 1 and 2: the first build compared the slug only.) The base defaults to the repo's default branch (`gh repo view`) and is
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
`#N` not preceded by a word char, `/`, `.` or `-` (so `other/repo#12` and `abc#12` do not count); a
`https://github.com/owner/repo/issues/N` counts like `owner/repo#N` (final QA round 1: an open PR citing the
issue by its URL must still HOLD); a URL for another repo or another host does not;
`GH-N` or `ghN` not preceded by an alphanumeric (so `feat/gh12-fix` and `XYZ-forge-gh12-x` count, `high5`
does not); and a qualified `owner/repo#N` only when it equals the resolved slug. The digits must end at a
non-word char (`#12abc`, `#120` do not count for 12). `closes_kw` is a closing keyword (close/closes/closed,
fix/fixes/fixed, resolve/resolves/resolved), then optional colon and spaces, then such a reference, in a
merged PR body.

**Per-issue signals.** `closes_kw` (merged PR numbers), `mentioned` (merged PR title, body or branch, or a
commit subject), `open_pr` (the same match against open PRs), `unchecked` and `checkboxes` (counts of
`- [ ]` and `- [x]` lines), `swept` (an existing comment contains the marker
`<!-- stale-issues sweep -->`) and `content_sha` (SHA-256 of the title, body and every non-marker comment
body, so any edit or new comment changes it). Evidence entries are `{kind: "pr", number, sha, body_sha}`
using the PR's merge commit and a hash of its title and body (final QA round 2: an edited PR changes the
evidence, so the pre-close re-check sends it back to QA), or `{kind: "commit", sha}`.

**Buckets, first match wins:**

1. `HOLD`: `open_pr` non-empty.
2. `SWEPT`: marker present (a reopened or already-handled issue is never closed or commented twice).
3. `UMBRELLA`: report only, never closed by the sweep and never sent to a model. Title or labels match
   umbrella/ledger/ballot/roadmap/daily/radar/checklist/tracking/tracker/`merge[- ]sequence`/Phase N. An over-match only makes an issue report-only, never closed.
   The row keeps its `checkboxes` and `unchecked` counts, so the summary can point a person at
   fully-ticked ones to close by hand.
4. `T1`: `closes_kw` non-empty and `unchecked==0`: straight to Tier 2.
5. `T2`: any mention (including `closes_kw` with unticked boxes): Tier 1 (Haiku), then Tier 2.
6. `NONE`.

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
- **Leave-open rules (apply to every Tier 2 row, whichever tier sent it: `T1` or `T2`).**
  Verdict is `PARTIAL` or `KEEP` when: the merged PR or the issue says the issue stays open, leaves a
  deploy step, is "tracked separately" or lists remaining parts; any acceptance item has no matching
  code on `origin/<base>` (the #1285 case: a condition still missing); unticked boxes remain; or evidence
  is only a commit whose change cannot be read. Merged is enough; deployed is not required.
- **Tier 2** (Sonnet or Opus only; a Haiku-class session stops after writing the Tier 1 report):
  1. For every `T1` row and every Tier 1 `CLOSE`, read the issue body and comments and the evidence
     bodies (not only Haiku's referral), apply the leave-open rules, and check the acceptance list
     against the code on `origin/<base>`; spot-check a sample of Tier 1 `KEEP`s. Record, per row, the
     reviewed `content_sha`, the reviewed `base_sha` and the cited file:line.
  2. Evidence for a commit-only row: the commit must be reachable (`git merge-base --is-ancestor <sha>
     origin/<base>`) and `git show` must show the change; otherwise the row is report-only.
  3. **Fail-closed pre-close re-check.** Fetch the base again, then run Tier 0 again with the same
     `--repo`, `--repo-root` and `--base` as the review (never re-resolved from the cwd) and
     `--only <close set>`. A number may be closed only if that run exited 0, its `repo` and `base` equal the reviewed ones, it returned a fresh row for the number, and the
     fresh bucket is `T1` or `T2` (not `HOLD`, `SWEPT`, `UMBRELLA`, `NONE`) with the same
     evidence and the same `content_sha` as reviewed. A missing or skipped (non-OPEN) row is dropped. A
     changed bucket, evidence or `content_sha` (any edit to the issue or a new comment) goes back through
     step 1. If the fresh `base_sha` differs from the reviewed one for any reason (a newer tip, a rollback or a
     rewritten branch), repeat the acceptance check against the code at the fresh base before closing (final QA round 4:
     the earlier wording covered only an advance); a row whose acceptance code is not on the fresh base is dropped.
  4. `gh issue close N -R <repo> --reason completed --comment <evidence>` for high or medium confidence
     only. The comment starts with `<!-- stale-issues sweep -->` and gives the PR or commit, SHA and
     file:line on the base branch.
  5. File one summary issue in `<repo>` in the compact house format (FYI line first): per-tier counts
     (so the funnel's savings show), the closed list with evidence, the held list with each hold reason
     (the open PR), the partial/kept list with reasons, `SWEPT` rows counted, and the `UMBRELLA` rows
     listed with their ticked/unticked counts, calling out fully-ticked ones for a person to close by
     hand. Detail in `<details>`.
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
     present; spot-check with `gh` one issue per bucket present (HOLD: an open PR names it; T1/T2:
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
     missing/skipped (state CLOSED); and a merge-sequence-titled issue whose boxes are all ticked and
     whose merged PRs are all landed (bucket `UMBRELLA`, listed for hand-close, zero would-close). Each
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
- 2026-11-30 numbers: this plan cites #1342 (3 closed: #1299, #1250, #1338) and its follow-up comment
  (#1305 closed too, 4 in total), per the operator's correction.
- The two tracker-shaped closes in that run (#1338, #1305) would be report-only under v1; the sweep
  surfaces them for hand-close instead. That is a deliberate narrowing, not a regression.

## Rating rationale

2026-11-30: rated 40/25/50/70. Severity low: a missing convenience, no data loss or blocked work.
Priority modest: an operator-requested skill with a real-run need. Appeal neutral 50. Effort 70:
one script of about 100 lines plus a SKILL.md. Recurrence: one manual sweep on 2026-11-30 in one
repo; trend unknown. No override score.

## Review and evidence

- Plan QA: `relay-system/2026-11-30/gh1738-plan-qa.md`. Round 1 FAIL, round 2 FAIL, round 3 FAIL (cap, escalated), round 4 PASS and Approved (attested by relay-drive, reviewed head dbbcaea6; one nit on sanitised replay inputs, adopted: the retained receipts hold no source-repo titles or bodies).
- Built: `skills/3-weekly/stale-issues/SKILL.md`, `skills/3-weekly/stale-issues/scripts/stale_issues.py` (119 lines, stdlib plus `gh`/`git`, no `gh` write verb), Skills Index row in `ARCHITECTURE.md`. No test file, `validate.sh` entry or registry entry (GH-831).
- Smoke: `TESTS-RESULTS/2026-11-30+GH-1738/` (`SUMMARY.md`, `smoke-output.txt`, `replay-output.txt`, `provenance.jsonl`, plus the recorded `cases.sh`, `replay.sh` and the throwaway `fake-gh`). PASS.
- Follow-ups for the PR (out of scope here): none of the PR templates or other skills' `Closes`/`Refs` wording changed. A later version could add a tracker class with an explicit-subject rule, and a rerun skip list if re-judging unmarked KEEPs proves costly.

## Final QA status: FAIL x4, unreviewed fixes (draft PR)

Final QA (`relay-system/2026-11-30/gh1738-final-qa.md`): round 1 FAIL (3 blockers: re-check bound to cwd and
default base, open-PR issue URL bypassing HOLD, origin identity by owner/name only), round 2 FAIL (2 blockers:
edited PR body not part of the evidence comparison, host dropped from reads and writes), round 3 FAIL
(2 blockers: evidence kept only the first ten PRs; the host-qualified selector not carried into the commands),
round 4 FAIL (operator-authorised last round: one blocker, a changed base SHA incl. a rollback must force an
acceptance re-read at the fresh base, plus a nit on stale selector wording). Each finding was reproduced by the
reviewer from the code, accepted and fixed (code, SKILL.md, receipts). **The round-3 and round-4 fixes were not
re-reviewed**; no round 5 was authorised. The PR is therefore a draft and is not approved or ready.

## Lessons Learned (For Future Agents)

Pending until the PR is final.
