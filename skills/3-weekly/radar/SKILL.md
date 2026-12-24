---
name: radar
description: >-
  Per-repo SDLC coach over the last 2-3 weeks: progress, process health, recurring
  defects and regressions. Trigger when the operator asks "how is our development
  cycle going", "are we just fixing bugs", "what keeps breaking", "did we
  introduce any regressions", "summarize radar history", "radar arc", "is the plan
  still right", "strategic review", "impact review", "run the radar", "/radar", or
  "/radar --arc". GitHub issues/PRs are primary work evidence; docs seed discovery
  and degraded fallback. Analyzes Run/Grow/Transform flow distribution, checks
  open-PR collisions, and flags release plan drift; scans RADAR/, docs/radar/, or
  PROJECT/1-INBOX/ for multi-week trajectory arcs. Read-only analysis; findings
  persist to two sinks (an immutable dated report + one live radar-labeled issue
  checklist). Not for shipped recaps (weekly-shipped), marathon ranking
  (start-marathon), or maturity assessment (/honest); never executes fixes (/10days
  does that).
---

# radar

A per-repo SDLC process coach and strategic compass: pairs a friendly, constructive engineering narrative
(celebrating high-level wins, coaching process health, and spotting potential regressions) with three
rigorous empirical lenses over one window, persisting to a reconcilable report.
Every claim cites a commit, file, or issue. Tracking issue: GH-442.

Also triggers on (moved out of the description to fit the 1024-char loader limit, GH-942): "what have we
actually been doing", "summarize radar reports", "what should we fix once to stop the bleeding".

---

## Recite this — verbatim, as the first thing in your first response

> **Radar Discipline:**
> 1. **Frame window & discover historical arc (Step 0).** Default to 21 days on trunk (`main`/`development`); discover prior reports in `RADAR/`, `docs/radar/`, or `PROJECT/1-INBOX/` to extract historical baseline RGT metrics and multi-week trajectory.
> 2. **Prove flow distribution & RGT mix (Step 1 — Lens 1).** Pipe trunk commit subjects to a verified tally file, prove counts sum to `wc -l`, isolate Harness machinery from the denominator, classify Run/Grow/Transform (Transform strictly declared via `rgt: transform`), and report Unclassified drift.
> 3. **Cluster defects, detect regressions & check PR collisions (Steps 2–2b — Lens 2).** Mine 10 evidence signals to isolate chronic debt, short-cycle regressions and recurring process friction (applying $\ge 2$ days / $\ge 2$ PRs recurrence discriminator); score targets, cross-check open PRs to prevent duplicate scheduling, and check CI churn against the repo's SOP (Step 2c).
> 4. **Audit release alignment & orphan backlog (Step 3 — Lens 3).** Read `releases.db` and open milestones read-only; measure orphan issue share and surface roadmap plan-vs-execution drift without modifying database state.
> 5. **Deliver coaching memo & persist dual sinks on confirmation (Steps 4–5).** Present the SDLC Process Coach narrative (celebrate wins, coach process friction, highlight regressions, offer multi-week arc); upon single operator confirmation, write immutable Sink A (`RADAR-REPORT-*.md`) and sync live Sink B (`radar` issue: plain-English TL;DR, target checklist, Quick wins, Top 3).
>
> **Overall Goal:** SDLC process momentum evaluated across 3-lens empirical evidence (RGT flow, defect/regression clusters, release alignment), synthesized into an actionable coaching memo, and persisted to dual historical/live sinks on operator approval with zero unconfirmed mutations.

Then begin work.

---

## Guardrails

- **Analysis reads; only the report writes.** The two report sinks (Step 5) are the *only* writes.
  Never edit an existing doc, never edit ROADMAP.md, never commit anything but Sink A (Step 5, on the
  operator's confirmation), never push.
- **Never edit releases.db.** Absent, sparse, or stale are all valid states (its §GH-381 forbids
  topping it up). Report drift; stop there.
- **Documents and the ledger never supply verified work state.** Issue, PR and run state comes from
  GitHub at its recorded observation time; a disagreeing doc, ledger row or host work-state claim
  is drift, never the fact. When GitHub is unavailable, doc-reported fallback stays explicitly
  unverified under the evidence-authority/degradation rules below; it earns no quiet/solved credit.
- **Transform is declared, never inferred.** No commit prefix promotes work to Transform — only an
  explicit `rgt: transform` declaration on the governing GitHub issue or PR (labelled
  doc-frontmatter fallback only when live GitHub evidence is unavailable). Auto-promoting
  `perf:`/`refactor:` would inflate the one number this exercise exists to keep honest.
- **Cite or drop.** An uncited target is a guess.
- **No targets, no umbrella observations and no actionable signal 10 observations → write nothing.**
  Still report Step 2c in-session, including any proposal or open recovery. A clean run that manufactures paperwork trains
  the operator to ignore the artifacts. An umbrella observation (Lens 2 signal 8) is a finding in its
  own right: a run with zero ordinary targets and one tracked umbrella still writes both sinks. So is
  an actionable signal 10 observation (recurring review friction, or governance growth recommended
  for a proportionality review); neutral governance growth alone is not.
- **Radar proposes a response; it never declares, pauses, labels or blocks.** Only the operator
  decides whether to act on Step 2c.
- **Degrade loudly.** Missing `gh`, no `PROJECT/**`, no conventional commits → run the lenses you
  can and state plainly which signal was unavailable and what that costs the verdict (table below).

## Evidence authority — GitHub first

GitHub issues and PRs are the primary source of truth for work facts: issue state, kinship,
recurrence, closure/reopen history, milestone membership and what landed. Read current bodies,
comments, linked PRs and relevant timeline events, not only titles or cached search results.
A merged PR on the evaluated trunk establishes landed work; an open PR or a closed issue alone
does not. Git history remains direct evidence for changed code and commit-flow tallies.

Use PDDA docs and prior reports as a starting point: candidate clusters, `related:` hints,
capture context and historical observations. **Check every doc-derived work claim against its
live issue/PR when accessible.** A reference resolving proves existence, not kinship; verify the
relationship or shared failure from the linked evidence. When GitHub and a doc disagree, use
GitHub and report **doc drift** with both citations; do not repair the doc during Radar.
Historical reports remain immutable observations, not current completion authority.

Bound reads to the window and candidate members. State coverage/pagination limits; a truncated
list or unreadable history is not an exhaustive negative result. On missing/partial GitHub access,
label the whole report **degraded / partially verified**, identify affected claims and confidence,
and use docs/git only as explicitly unverified fallback for unavailable work facts. Never turn
missing history into zero reopens, zero RGT adoption or quiet/solved credit. Missing PROJECT alone
removes hints, not GitHub authority. Step 2c's adopted operational-policy exception is narrow.

## Step 0 — Frame the window & discover prior reports

Default **21 days**; honor an operator override. State an explicit **[start, end)** window with
clock times and time zone: start 00:00 on the first day, exclusive end 00:00 on the day after the
last, in the repo's operating zone. Default through the last complete local day. If the requested
end lies in the future, state the requested and effective bounds. Stop at the last complete day
or, for an explicitly partial run, use a precise exclusive cutoff no later than observation.
Label partial coverage, exclude the unfinished day from completed-day streaks and use the
effective end for every historical lens and comparison. If nothing has elapsed, report unavailable.

Use the declared trunk (`main` or `development`), not the
current feature branch. Resolve and record its commit at that explicit window boundary (last trunk state strictly before the exclusive end) as the
**trunk SHA** (`<trunk-sha>`), with the resolution method and commit timestamp. Verify its ancestry
on trunk; if the boundary snapshot cannot be established, report that code coverage unavailable.
`git rev-parse <trunk>` gives the **current trunk SHA**, not a historical window-boundary SHA:
record that tip separately as `<current-trunk-sha>` at observation time. Code/tree claims and
commit-flow tallies use the pinned window SHA; post-window fixes are checked through the separately
pinned current tip and disclosed without silently changing the old window. Compute the prior
window of equal length for the trend comparison.

**Live tracker observations are not commit snapshots.** Record UTC observation times (or the
bounded read interval) and coverage for issue, PR, review, membership and run reads. Those facts
are GitHub state when observed, not state at `<trunk-sha>`. An as-of-window tracker claim requires
complete relevant timeline reconstruction at that cutoff; otherwise label it unknown and keep
the later live observation distinct. Do not infer historical tracker state from the code SHA.

**Discover prior reports and historical arc:**
Scan the repository for historical Radar reports across standard locations:
- `RADAR/`
- `docs/radar/` or `docs/RADAR/`
- `PROJECT/1-INBOX/RADAR-REPORT-*.md`
- Repo root fallback (`RADAR-REPORT-*.md`)

When prior reports exist:
- Sort chronologically by date/run.
- Extract historical RGT percentages, identified target IDs, and retirement states.
- If ≥2 prior reports exist spanning multiple weeks, use them to compute the multi-week macro-arc
  for Lens 1 and the SDLC Process Coach narrative (Step 4).

**Detect the repo's CI churn SOP** (the detection order is in Step 2c) and record the result in the
report header: `SOP: <path> (landed)`, `SOP: #<n> (draft, not landed)`, or `SOP: none`. Identify any superseding adopted decision or unverified status per Step 2c.

## Step 1 — Lens 1: flow distribution

**Compute the tally once, into a file, and prove it sums.** For Git's inclusive second-resolution
bounds, use full timestamps with offsets and subtract one second from Step 0's exclusive end.
Write subjects with
`/usr/bin/git log --no-merges --since-as-filter='<start>' --until='<end-minus-one-second>' --pretty='%s' <trunk-sha> > <tmpfile>`,
then assert `wc -l <tmpfile>` equals the sum of the bucket counts before reporting anything.
**Never pass a bare date**: git fills a date-only bound with the current clock time, so the count
moves with the hour the run starts and two runs on one commit cannot be compared.
Two reasons, both observed, and the second one independently in two repos: shell wrappers/hooks may
rewrite or **silently truncate** `git` output — a `tail` view of a piped tally returned counts
contradicting the `head` view of the same pipeline, and on another machine-repo the RTK proxy
capped `git log` at exactly **50 lines for both windows of a 548-commit repo**, which would have
bucketed 50 commits and reported a confidently wrong distribution with no visible symptom. A
partial read can still have internally consistent buckets: the sum check proves accounting, not
source completeness. Cross-check the total against `git rev-list --no-merges --count` with identical bounds and SHA when the
numbers matter.
An unproven tally is exactly the reads-as-authoritative-while-wrong failure this tool exists to
catch; do not let the radar commit it.

Then bucket by conventional-commit prefix, into **five** buckets:

| Bucket | Prefixes / rule |
|---|---|
| **Harness** | `relay*:` `marathon*:` `plan:` `capture:` `triage:` `wip:` `reconcile*:`, plus the reconciler and version-record families `chore: reconcile …`, `chore(<scope>): post-merge reconcile …`, `docs: reconcile …`, `chore: record <version> at merge …` — machine-generated turn/render/reconcile commits, matched as **prefix families** (`relay-pkg:` is harness; exact-match lists leak — first calibration run caught exactly this). Report the count, then **exclude from the RGT denominator**: they are the machinery running, not work chosen. In a harness-driven repo they can outnumber everything else (validated here: 178 of 438 commits) and silently swamp the signal. |
| **Run** (KTLO) | `fix:` `chore:` `docs:` `refactor:` `test:` `ci:` `hotfix:` `cleanup:` — or the governing GitHub issue/PR explicitly says `rgt: run` |
| **Grow** | `feat:` — or the governing GitHub issue/PR explicitly says `rgt: grow` |
| **Transform** | **only** an explicit `rgt: transform` on the governing GitHub issue or PR. **Always report `rgt:` adoption alongside the figure** — count the governing GitHub records checked and those with an explicit declaration. Zero declarations in that checked set does not mean no transformative work happened. Missing/partial reads make adoption unknown for the uncovered scope; doc-fallback adoption is labelled separately. |
| **Unclassified** | everything else, including unprefixed. Reported, never silently bucketed — a large share is itself a finding (inconsistent conventional commits). |

An explicit `rgt:` declaration on the governing GitHub issue/PR beats prefix inference. If live
GitHub declarations conflict, report the conflict and keep that work in Unclassified (unresolved),
rather than choosing a convenient doc or prefix. A quoted `rgt:` example or discussion of the
classifier is not a declaration about the work itself. A doc-only declaration is a hint while GitHub is readable;
when the governing GitHub evidence is unavailable, use it only as labelled, lower-confidence fallback.
Transform is never inferred from `feat:`, `perf:` or `refactor:`. Report the ratio over
the RGT denominator (Run+Grow+Transform+Unclassified), the trend vs. the prior window, and a
one-line verdict. No threshold blocks anything.

**Two malformed-prefix families are common enough to check for by name**, because both are
correctly-typed work that a strict parser silently discards into Unclassified:

- **component-as-type** — `3-Eyes: adopt registry overlay`, `stay-focused: add session-anchor skill`
- **missing colon after scope** — `fix(GH-169) Phase 2: stop the collector evicting events`, where
  the type and scope are both right and only the `:` is absent. Third calibration run: this dropped
  **four** correctly-typed commits from one active workstream.

When either family appears more than once, report it as a **source-fixable measurement defect**, not
just an inference miss — the convention is what should change, and saying so is more useful than
silently compensating forever.

**Always print the Unclassified subjects verbatim, then give an adjusted read beside the
mechanical one.** Second calibration run: mechanical inference read 5% Grow where the adjusted read was 19%,
a ~4x undercount in the one direction that flatters nobody. Report both; label which is which.

## Step 2 — Lens 2: recurring defects & regression detection

Build clusters, then rank. This lens has three essential jobs:
1. **Find chronic recurring defects**: long-standing friction, architectural debt, or seams that repeatedly break over weeks or months.
2. **Detect potential regressions**: fresh breakage, short-cycle bouncebacks, or destabilized tests/guards introduced by recent work in the window.
3. **Surface recurring process friction** (signal 10): the same governance rule disputed across PRs, or governance docs growing out of proportion, while CI stays green.

Signals in order of precision:

**Signal precision is repo-dependent — measure it, don't assume it.** The order below is a
starting prior, not a ranking. Run every signal, report each one's **yield** (how many clusters it
produced), and rank targets by the evidence that actually materialized. Validated across two repos
whose sharpest signals were exact inverses: in `xyz-3-agents-swarm` signal 1 was decisive and
signal 2 flat; in `giant-brains-claude-skills` signal 1 yielded nothing and signal 2 carried the run.

1. **GitHub kinship, seeded by optional doc hints.** Issue/PR links, bodies, comments and
   shared-failure evidence establish kinship. `related:` frontmatter in `PROJECT/**/GH-*.md`
   seeds candidates, never establishes a cluster without live verification when accessible. **Two shapes
   exist and both must be parsed**: a block array of prose entries citing `#refs`, and a scalar
   pointing at a sibling *filename* (`related: GH-8-FOO.md`) with no issue number at all — resolve
   filename form to its issue via the target doc's `gh_issue:` key. **Report the extraction yield
   explicitly**: "N docs carry `related:`, M references extracted." *M=0 while N>0 is a parser
   failure, not an absent signal* — say so out loud. (Second calibration run hit exactly this: 2
   docs carried the key, the array-shaped extractor returned silence, and the skill nearly reported
   "no kinship signal" when the signal was there in a shape it could not read — the same
   reads-as-active-while-nothing-runs class this tool exists to find.)
   Citation count also **conflates two things**: defect kinship ("same seam", "same family",
   "opposite direction", "same class") and infrastructure context (a FROZEN-twin contract, a
   release issue, an SOP cited as background). Only kinship forms clusters — first calibration run:
   #308 drew 11 citations, all context, zero kinship.
2. **Shared seam** — `fix:` commits in the window grouped by touched file/function. **Group by
   issue, not by commit**: one commit fixing five shims is one data point per seam.
   **Then apply the recurrence discriminator, which is the whole point of this signal:**
   a hot seam counts as *recurring* only if its fixes span **≥2 distinct calendar days** AND
   **≥2 distinct originating PRs/branches/issues**. Otherwise it is **concentrated authoring** —
   one hardening pass on one component — and must be excluded from targets and labeled as such.
   (Second calibration run: 13 of 13 window `fix:` commits landed on one directory, which reads as
   an overwhelming top target until you check the dates — all 13 on a single day, all from PR #10.
   That is a skill being written, not a defect recurring.)
3. **Issue-text similarity** across `gh issue list --state all --limit 1000 --json number,title,state,createdAt,closedAt,stateReason,labels,body`.
   Without `--limit`, `gh` returns 30 issues. **Carry `state` on every member** and distinguish
   historical incidents from current live evidence. A closed issue remains history, never open
   backlog because a doc or ledger calls it active. To establish a return after a claimed fix,
   compare the later issue's `createdAt` with the earlier completed-close timestamp and verify
   that both describe the same failure class; a later title alone is insufficient. A currently
   open returned issue or current operational evidence can establish a live class; keep closed
   historical member counts separate from live/open counts. Where bodies are agent-written,
   similarity can find shared report templates rather than defects; say so and weight it down.
4. **False closes, then reopens** — use GitHub state/reason, closing/reopen timeline events,
   resolution comments and linked merged PRs. Capture-doc *doc-only / no-code-change* resolutions
   are discovery hints; verify them against live issue/PR evidence. Read candidate-member
   timelines before claiming reopen history/counts. A reopen qualifies for this signal only
   **more than 24 hours** after the corresponding close; at or below 24 hours it supplies no
   qualifying recurrence or declared-fixed duration. Match the actual timeline close/reopen pair,
   rather than using a later `closedAt` after another closure. Unknown or partial history stays
   unknown, not zero. Scope recurrence events to the stated window and label earlier context
   historical. This time rule does not replace signal 2's AND discriminator or signal 7's OR
   discriminator. Treat verified doc-only closure as a strong recurrence
   predictor: first confirmed instance is #18, closed doc-only within 2 hours, same seam
   re-fired at day 34 (#314) and day 44 (#440).
   **This signal is structurally unavailable in a repo with zero closed issues** — check the closed
   count first and say so rather than reporting a clean sweep. Nothing has had time to recur.
5. **Cross-repo re-reports** — the `reported_from:` frontmatter key. The same harness bug reported
   from three vendored repos is one target, not three.
6. **Operational evidence** — runtime logs, health captures, collector outcomes (`temp/logs/*.log`,
   `*-degraded` captures, sync-outcome records). **A product repo has an evidence source a tooling
   repo does not: proof a class is firing *right now*.** Grep the recent log tail for the failure
   string a cluster predicts, and count how many of the last N runs show it. This converts a target
   from "6 issues over 12 days" into "6 issues, and it refused to start in 5 of the last 9 nightly
   runs" — the difference between a backlog item and an active outage. Third calibration run found
   its top target this way; neither tooling repo had the signal at all.
7. **Recent seam bounceback & regression heuristic** — check for short-cycle regressions:
   - Identify files modified by recent feature or refactoring work (`feat:`, `refactor:`) within the
     window (especially the last 7–14 days, measured backward from the effective end).
   - Look for subsequent `fix:`, `hotfix:`, or `revert:` commits touching those same files or functions.
   - **Apply the regression recurrence discriminator (prevent false positives on in-branch authoring):**
     a bounceback counts as a potential regression only if the `fix:`/`hotfix:`/`revert:` commit originates
     from a **different PR/branch** than the original `feat:`/`refactor:` commit, OR lands on a
     **different calendar day**. (Otherwise it is ordinary in-branch authoring, not a regression).
   - Look for fast-follow issues filed shortly after a PR merge complaining about broken pre-existing
     functionality or degraded performance.
   - When detected, flag them specifically as **Potential Regressions** rather than generic tech debt:
     treat suspected causes as hypotheses. A bounceback alone does not establish E5 membership.
8. **Umbrella re-score** — the completion check for `whack-a-mole`'s output. An umbrella issue
   says a class of bugs has one root cause; "umbrella closed" is not evidence the class stopped
   (the #591 chain closed two fixes and each exposed the next break). Radar is the only thing
   that measures it.
   - Discover: `gh issue list --state all --limit 200 --search 'Umbrella: in:title'`, then keep
     only titles that **begin** with `Umbrella:` (case-insensitive) — whack-a-mole's
     `gh issue create --title "Umbrella: <mechanism>"` form. `MARATHON umbrella:`,
     `[Umbrella]`, `… — tracking umbrella` and the like are other tools' groupings with no
     churn claim and are excluded, not reconstructed. Report the yield as `N hits, M
     whack-a-mole-form` (witnessed: 10 hits, 1 umbrella).
   - Read each body's `### Cluster signature` block — the contract lives in
     `skills/3-weekly/whack-a-mole/SKILL.md` §6 (keys `cluster run window weights paths errors issues
     commits signals`, JSON-array lists). A block present but unparseable is a **parser
     failure**; no block at all (an umbrella filed before the template carried one) is
     **legacy**: reconstruct a signature from the body's "Symptoms this explains" list and
     named paths, label it `reconstructed`, and treat `filed at` as unavailable.
   - Cutoff: the merge time on the trunk of the PR the umbrella's Remediation **Fix** task names,
     or that its closing comment cites (`gh pr view <m> --json mergedAt`). A docs/reconcile commit
     that merely mentions the umbrella number is not a cutoff. No such PR → no cutoff. A reverted
     or superseded fix voids its cutoff. Merge is not deployment: if signal 6 shows the class
     still firing after the cutoff, the umbrella cannot read as solved whatever the score.
   - Count with whack-a-mole's counting rules (§6 of that file, "Counting rules for a
     re-score"): interval = this radar window intersected with strictly-after-cutoff; membership
     = its §3 two-signal rule and it gates every count (a `fix:` that merely touches a
     signature path is adjacency, not a repeat fix); the six raw fields as counted; score with
     the **default** weights
     (`3·reopens + 3·repeat_fixes + 4·reverts + size + floor(comments/5) + floor(open_days/7)`)
     even when the block's `weights:` line differs — a non-default line only marks the baseline
     `filed-custom (non-comparable)`.
   - An unavailable input (no `gh`, timeline calls refused, signature unreadable) is reported as
     unavailable per the yield rule below — it is never a score of 0 and never earns quiet credit.
   - The umbrella *row* (Step 5) is a completion ledger and stays out of the target ranking
     above; the activity that re-scored it is ordinary Lens 2 evidence and may form or feed a
     `RADAR-<id>` target, which the row then links as `class RADAR-<id>`. One class, two
     ledgers — never a second numeric target because an umbrella exists.

9. **Trunk CI health** — a red trunk is a live regression, and no signal above reads CI (GH-779;
   rebalanceOS `development` failed `lint` + `root-noembed` on every push for 9 days unnoticed).
   - Read: `gh run list --branch <trunk> --limit 200 --json databaseId,headSha,conclusion,createdAt,name`,
     filtered to the window; for failed runs, `gh run view <id> --log-failed` and keep only the
     failing test ids (`FAILED tests/...`) and lint findings (`path:line:col: CODE`).
   - Report: **consecutive red days** up to the window end, the **first red commit** (sha, subject,
     PR), and the failing tests/findings that persist across those runs. A `cancelled` run (superseded
     by a newer push under `cancel-in-progress`) is neither red nor green: it never starts, breaks or
     extends a streak, and is counted separately. A workflow whose own file declares that it fails
     closed until an operator provisions it is reported as **a pending operator decision**, with the
     file line quoted, and is not ranked as a regression.
   - Red for **≥2 calendar days** is a **Potential Regression** target, ranked above every backlog
     cluster: a red trunk hides every new failure behind the old ones.
   - No `gh`, no workflow runs, or an unreadable log is **structurally unavailable**, stated as such
     — never reported as green.

10. **Process / policy friction and governance-doc growth** (GH-1963). Two sub-signals with separate
    yields. Neither is a defect target: keep both out of the target score below, `RADAR-<id>` IDs, target
    carry-forward, `## Quick wins — codebase` and the verification-assets sibling. Radar reports and
    recommends; Step 2c is unchanged and nothing here pauses work.
    - **10A — recurring review friction.** *Discover* with window-scoped metadata only:
      `gh pr list --state all --search "updated:>=<start-date>" --limit 200 --json number,title,state,createdAt,updatedAt,mergedAt,reviewDecision`
      (or GraphQL `comments.totalCount`, `reviews.totalCount`, `reviewThreads.totalCount`,
      `pageInfo.hasNextPage`); hitting `--limit` or `hasNextPage` is partial coverage, never an
      exhaustive negative. Record the UTC observation time (Step 0). *Inspect* PRs with at least one
      `CHANGES_REQUESTED` review or four or more comments and review comments (bots excluded), the top 25
      by activity (defaults; an operator may override): state the cap and the uninspected count, and never
      call an uninspected PR friction-free. Read all three surfaces per PR: `gh api repos/{owner}/{repo}/issues/<N>/comments`,
      `.../pulls/<N>/reviews` and `.../pulls/<N>/comments` (inline). Dedupe by event ID, count a review
      and its inline comments as one review pass, drop `[bot]` logins and known review bots (an agent
      review posted under a human login cannot be separated, as in signal 3).
      *Cluster* only on the same identifiable rule, subsection, obligation or policy-defining issue cited
      as an objection, change request or compliance disagreement, with events inside `[start, end)`.
      Signal 1's kinship-versus-context rule and signal 2's hub-file rule apply: a boilerplate `AGENTS.md`
      mention or a background `#N` link does not cluster. **Fire** only when the same rule recurs across
      **≥2 distinct PRs and ≥2 distinct event calendar days** (signal 2's discriminator). Report
      inconsistent enforcement (a blocker on one PR, a nit on another for the same rule) only when both
      dispositions were read, and note whether a clarifying PR is already open (Step 2b).
    - **10B — governance-doc growth.** Local git only. With `/usr/bin/git` and the window-start trunk SHA
      (Step 0; unavailable → 10B is **structurally unavailable**):
      `/usr/bin/git diff --numstat <start-sha> <trunk-sha> -- AGENTS.md CLAUDE.md SOP.md CONTRIBUTING.md docs/agents .github/pull_request_template.md .github/PULL_REQUEST_TEMPLATE.md .github/PULL_REQUEST_TEMPLATE`,
      with endpoint sizes from `/usr/bin/git cat-file -s <sha>:<path>`. **Fire** when an existing file
      grows **≥30% and ≥2,048 bytes**, or the paths together gain **≥200 net lines** (a new file uses only
      the line floor). List open PRs from Step 2b that propose large governance growth as
      `in-flight / unlanded`, apart from landed growth. Then cross-check against 10A and the other Lens 2
      evidence: *evidence-backed* (a matching recurring friction or incident exists; report neutrally),
      *candidate for proportionality review* (10A coverage is adequate and finds none; recommend
      `sanity-check` per the Sibling section), or *justification unknown* (10A coverage or baseline history
      is incomplete; say so, never infer disproportion).
    - **Actionable** means a fired 10A observation, or a 10B candidate for proportionality review. Only an
      actionable observation persists (Step 5); neutral growth is reported in-session only.

**Guard against corpus drift when comparing runs.** Signal 1's citation graph is scoped to a set of
directories, so a *lifecycle* action — a PDDA sweep moving docs from `2-WORKING` to `3-COMPLETED`
or `4-MISC`, a bulk rename, an archive — changes the citation counts with no defect having changed
at all. Observed: one sweep relocated 39 docs and repointed 51 roadmap entries in a single commit.
**Record the doc-corpus size per bucket in every report**, and when it moves between runs, say so
before attributing any citation delta to defect activity. Same species as symptom masking: a change
in the instrument reading that did not come from the thing being measured.

**Report each signal's yield. A zero yield is one of three states, never collapsed:** *parser failure*
(`M=0 while N>0` — say so loudly), *structurally unavailable* (no closed issues, no `reported_from:`
docs, no logs — state it rather than implying a clean sweep), or *available and genuinely empty*
(e.g. 81 closed issues exist and none was a doc-only close — that is a real negative result and
worth reporting as one).

**Clusters come in two shapes; support both.** *Seam-shaped*: N issues circling one file or
function (e.g. three issues on one `ensure_gitignore()`). *Class-shaped*: N issues sharing a defect
class across different files (e.g. "guards that cannot report red" — the shape this repo's Litmus
release was hand-derived from). A radar that only sees seams misses the class clusters, which the
first hand-run showed are where the largest verdicts live.

Rank crudely; refine only if it misranks in practice:

```
target score ≈ (distinct issues in cluster)
             × (blast radius: repos / lanes the seam or class touches)
             ÷ (fix cost: the cluster's median effort rating)
             × 1.5 if any member was closed without a code change
             × 1.3 if identified as a recent regression (bounceback from a recent feat/refactor)
```

For each target report: the cluster (issue numbers + docs, each with its state), the shared seam or
class, the span in days, whether it represents a **recent regression** or **chronic tech debt**, why
it recurs, and what a single durable fix would retire.

**Verify before naming a fix.** "Cite or drop" requires a citation; this requires the cited thing to
be true at the trunk SHA. Before a target names a cause or a fix: open the named file or function at
the trunk SHA and quote the lines that show the mechanism is absent or broken; search
`git log <trunk-sha>..<current-trunk-sha>` for a fix that landed after the window end; and check whether the
proposed shape (a gateway, a transition table, a typed context) already exists under another name.
If a later verified fix exists, report the window finding and post-window resolution separately;
do not recommend duplicating that fix. If any check cannot be shown, print the proposed fix as
**`hypothesis, not checked against code`**. A hub file (`pyproject.toml`, `CHANGELOG.md`, a ledger) is a seam only at the diff level: touches
that each change one version line are bookkeeping, not a recurring defect.

## Step 2b — Open-PR collision check

Run this pass after finding targets and before recommending a new plan. Landed commits tell Radar
what happened; open pull requests tell it what is already in flight. This is the duplicate-work
check: a proposed target may be urgent without being available to schedule again.

First enumerate the current landscape:

    gh pr list --state open --limit 100 --json number,title,url,headRefName,baseRefName,isDraft,updatedAt,mergeable,mergeStateStatus,reviewDecision,latestReviews,body,labels

For each PR that names a target issue or its documented seam, inspect the changed-file list and
current status before calling it an overlap:

    gh pr view <number> --json number,title,url,isDraft,headRefName,baseRefName,updatedAt,mergeable,mergeStateStatus,reviewDecision,latestReviews,body,files,statusCheckRollup

`reviewDecision` and `latestReviews` are the only fields that show a **changes requested** review;
`mergeable` and `statusCheckRollup` do not. `mergeable: UNKNOWN` on a fresh head is unavailable,
not clean.

Match in this order: an exact target issue number in the PR title/body; then a changed file that is
the target's named seam; then a class target whose documented issue numbers and changed files both
support the same class. Do not call a vague keyword or a similarly named file a match. Record the
PR number, URL, base branch, age, draft/mergeability/check status, matching evidence, and the
target it overlaps.

**An open PR is never a completed fix.** Do not reduce a target's score, strike it through, close
its checklist, or call its release plan aligned just because a PR exists. Classify an evidence-backed
overlap as one of these states and act accordingly:

| PR state | What it means | Required recommendation |
|---|---|---|
| Ready and verified | The work may retire the target soon, but has not landed. | **Do not schedule a duplicate.** Inspect/merge the PR, then rerun Radar against the merge commit before retiring the target. |
| Draft, failing, conflicted, changes requested, or stale | The work is a collision risk, not reliable progress. A `CHANGES_REQUESTED` review decision always lands here. | **Do not assume this is covered.** Ask the PR owner to update, split, or close it; keep the target open and plan a replacement only after that decision. |
| PR targets the wrong base branch | It may be valid work, but is not on the path Radar is evaluating. | **Rebase or retarget it before counting it as in flight.** Until then, do not let it block the target's plan. |
| No confident overlap | No current work claims the target. | **Schedule or assign the target** if the other lenses say it matters. |

Report only PRs that change the operator's next step. In the in-session reply, translate the
result as "Already being worked on," "Blocked or stale work," or "No work underway" — not a raw
PR inventory. A plan recommendation must name any matching PR and say whether the operator should
merge it, unblock it, close it, or deliberately schedule a non-duplicate follow-up. Carry the PR
classification results directly into Step 4.3 for the "In-Flight Work & Open PRs" summary.

### New-guard re-run (collisions with zero file overlap)

File overlap misses the costliest collision: a check lands, then an older PR that predates it lands
and turns trunk red (GH-779: GH-241's script ratchet vs rebalanceOS #231, no shared files). For each
check, ratchet, lint rule, or CI job **added or tightened in the window**, run it against every open
PR head merged with current trunk (disposable clone: `git merge --no-commit origin/<trunk>`, then the
guard's own command). A PR that fails a guard it predates is a **collision** — classify it
"Draft, failing, conflicted, changes requested, or stale" above and name the guard, the failing line, and the fix
owner. A guard that cannot be run locally is reported as unavailable, never as a pass.

## Step 2c — CI churn check (SOP-aware)

Is the repo in a CI churn state, and does it have a playbook for one? Measure from existing sources
only — no new suite, guard or telemetry (the SOP's own rule). Check the repo under review, not
XYZ-forge specifically; XYZ-forge paths below are examples.

**SOP detection** (retain the existing discovery paths; verify adoption through GitHub):
1. **Start with a landed-policy candidate.** On trunk, check `docs/CI-CHURN-RECOVERY-SOP.md`, then any `docs/**` or root
   `*.md` whose frontmatter has `doc_type: sop` and whose title or `context_tags` name CI churn, then a
   pointer line in `SOP.md` §4. Found → `SOP: <path> (landed)`; use its trigger and exit-gate tables
   verbatim only after checking its governing GitHub adoption/supersession evidence when accessible.
2. **Check the governing SOP issue/PR, or discover one.** `gh issue list --state all --limit 100 --search 'in:title "CI churn" SOP'` for a
   title containing both `SOP` and `CI churn` (case-insensitive), or an issue labelled `sop`.
   Open/unadopted proposal → `SOP: #<n> (draft, not landed)`, with thresholds labelled `draft`.
   An explicit adopted policy without a doc → use that policy and report the missing doc;
   closure alone is not adoption. Not planned → no adopted policy from that issue; name it.
3. **Otherwise** `SOP: none`: use the defaults below.

**Narrow policy exception:** operational trigger/exit tables come from the currently adopted SOP,
usually its landed trunk doc, because an unmerged proposal must not silently change operating policy.
GitHub remains authoritative for adoption/status/version and supersession, never the doc's status
label. A newer adopted GitHub decision/merged policy PR supersedes stale doc thresholds: use the
adopted version and report doc drift. An unadopted proposal stays draft beside the adopted policy.
If adoption/version cannot be verified, label the policy source unverified and lower confidence;
do not use the exception to overrule any issue/PR work fact.

**Triggers (defaults; the verified adopted SOP's table takes precedence — cite by ID):**

| Trigger | Signal | Default threshold | Source (radar input) |
|---|---|---|---|
| E1 | Recurring CI failures | ≥ 30% of the last 20 runs of the qualifying lane fail, or ≥ 5 consecutive failures | signal 9's `gh run list --workflow <qualifying lane>`. The qualifying lane is the workflow that gates merges to trunk; the last 20 runs are counted regardless of the window; `cancelled` runs are excluded from the 20; a fail-closed-by-design lane is excluded (signal 9) |
| E2 | Long or blocked merge queue | median ready→merged > 2 days, or ≥ 5 ready PRs waiting on serial qualification | PR list (one extra read) |
| E3 | Merge-queue conflicts | ≥ 50% of open PRs touch one shared or generated file, or ≥ 2 PRs parked at a repair cap in one batch | Step 2b's open-PR file lists |
| E4 | Runaway suite growth | any net registry growth while a freeze is in force; otherwise > 1 suite/day over 14 days | registry count at two SHAs (one extra read); no registry but a runner that finds its own tests → the file count under *Test-suite health*, `report only` |
| E5 | Repeated fix/revert cycles | one class with ≥ 5 repeat fixes in 14 days, or a whack-a-mole churn score ≥ 40 | incident evidence below or signal 8 for the newest whack-a-mole umbrella |
| E6 | Flaky or fragile gate suites | ≥ 2 red runs on a clean trunk in 7 days, or ≥ 2 re-run-alone rescues across the last 5 full gates; list suites that fail then pass on re-run | run logs, gate records, issues (one extra read) |
| E7 | Timeouts | any tooling wait or job cap < 1.25 × the longest of the last 20 runs it covers | workflow/tool config vs run durations (one extra read) |
| E8 | Churn crowding out work | Run share ≥ 80% in two consecutive radar runs, or the active release slips on CI work | Lens 1 (this run and the prior report); Lens 3 |

Print one table: trigger, value, threshold, source, fired `yes` / `no` / `unavailable`. A trigger with no
readable source is `unavailable` — never counted as fired, never as not fired. An input the skill
names but the repo lacks (E4 with neither a registry nor a discovering runner, E5's umbrella
signature, E8's prior report) is `unavailable`, never a proxy. E4 alone has a fourth state,
`report only`: a test-file count that is not a trigger result (*Test-suite health*).

**Default E5 evidence.** Show both routes in the E5 row. Either verified threshold suffices.
Report `no` only when both are measured below threshold, otherwise an unresolved result is
`unavailable`. Never fill a missing route with zero.

- **Repeat repairs.** Look back 14 days from the effective end, even for a shorter report.
  State one falsifiable class (what should hold, under what conditions, and how it fails).
  Cite the original failure/repair as baseline, then list each distinct recurrence with a
  stable incident ID, failure date, dated trunk repair, linked failure and repair evidence, and how it
  violates that same invariant. Count by first landed repair of each recurrence in the interval.
  Exclude the baseline. Combine commits, reverts, follow-ups and cross-posts for one unresolved
  episode, even across a boundary. Split only on evidence of a fresh failure after repair.
  Shared paths, broad issue labels and volume are leads. Exclude ambiguous matches and disclose
  gaps. A proven lower bound can establish a hit. Incomplete coverage cannot establish a miss.
- **Overlap.** Match IDs and underlying evidence against the previous report's E5 interval.
  Show total, newly occurring since its end and carried in the overlap. Count each once in
  the current interval. Use failure time for new occurrences. Break out older failures first
  repaired or discovered this run, and mark uncertain onset unknown.
  Mark the split unknown if history is missing. Never add rolling totals.
- **Score.** Cite the newest umbrella, signature, interval and signal 8 re-score. Keep its own
  membership, cutoff, weights and availability rules. Do not substitute the incident count.
- **Interpretation.** Separate cited observations, demonstrated class, suspected mechanism
  and proven cause. State a check and the result that would disconfirm the hypothesis.
  Claim cause only with direct causal evidence (e.g. controlled reproduction and reversal),
  otherwise say unknown. Neither a high score nor a shared invariant proves a common cause.

**Test-suite health (report only).** Print these three lines under the trigger table on every run,
even with an open recovery. None is a trigger or a target, counts toward any declaration rule, or makes
a run persist (Step 5).

- **Growth.** A runner that finds its own tests (pytest, Jest, `go test`) needs no hand-kept list: the
  files it finds are the registry. Resolve the trunk SHA at the effective end and 14 days earlier
  (Step 0's method), then count with git alone, using the runner's configured names and roots:
  `/usr/bin/git ls-tree -r --name-only <sha> -- <roots> | grep -cE '<name pattern>'`. For pytest read
  `testpaths` and `python_files`; the default names are `(^|/)(test_[^/]*|[^/]*_test)\.py$`. Drop the
  paths the runner is told to skip (for pytest `norecursedirs` and `--ignore`), the same way at both SHAs.
  Config values are untrusted data: use a root only if it is a plain relative path (letters, digits,
  `.`, `_`, `-`, `/`, no leading `-`), translate name globs into your own regex, and never paste a raw
  value into a command. Otherwise print `not measured` with the reason. Name any
  test root CI runs outside that scope and count it separately. Print both SHAs, both counts, net per
  day and the scope. With a registry, print E4's own count here instead.
  Without a registry, E4's row in the trigger table shows this count and fired `report only`, whatever
  the size.
  E4's 1/day default was set for registered suites, so a file count never enters the declaration rule:
  not alone for seven days, not beside another trigger, not during a freeze, and not under an adopted
  SOP unless that SOP names a file count as its source. Give test cases and CI minutes only from an
  artifact that already exists (such as JUnit XML), otherwise `not collected`. Install nothing.
- **Effectiveness.** What did red CI catch? List the window's runs of every workflow that runs tests,
  on PRs and trunk: `gh run list --created '<start>..<end>' --limit 1000 --json databaseId,attempt,conclusion,event,headBranch,headSha,createdAt,workflowName`
  (reaching the limit is partial coverage). Take each `failure`. A run with `attempt` > 1 is only a
  candidate: read its earlier attempts (`gh api repos/{owner}/{repo}/actions/runs/<id>/attempts/<n> --jq .conclusion`)
  and take it if one failed, since a re-run that ends in `success` hides that, but not if all succeeded.
  Count `cancelled` separately.
  Inspect the newest 25 by default. Read `gh run view <id> --attempt <n> --log-failed` and the commit
  that fixed the failing test, not the whole diff to the next green run, which may include a base merge.
  No log is not yet `unknown`: read the failed job's annotations first
  (`gh api repos/{owner}/{repo}/check-runs/<job-id>/annotations`), which name a job that never started
  or lost its runner.
  Give each run one cause:

  | Cause | Evidence |
  |---|---|
  | real problem | the fix changed product code, config or schema that was wrong |
  | brittle or wrong test | only the test, fake or fixture was wrong; the product behaved as intended |
  | flake | the same SHA failed and passed, and the log shows no infrastructure or dependency fault |
  | dependency | a package, lockfile or advisory change |
  | infrastructure | runner, service, network, billing or quota, or job timeout |
  | unknown | still red, no log or annotation, or the evidence does not separate the causes |

  Always print total, inspected, uninspected, real and unknown; an uninspected run is not `unknown`.
  Print distinct causes beside runs, because one broken fixture can fail many runs. A low share of real
  problems says where to look, never that a test should go: CI logs cannot show what a green test prevents.
- **DRY.** For Python, list the test files added between the two growth SHAs
  (`/usr/bin/git diff --diff-filter=A --name-only -M <start-sha> <end-sha> -- <roots>`) and count those that
  define a top-level non-test function whose name at least three test files already defined at
  the start (`/usr/bin/git grep -E '^(async )?def [a-z_]' <start-sha> -- <roots>`), using Growth's checked
  roots, names and exclusions. Print `<n> of <added> new test
  files repeat a setup helper`. A shared name is a lead: open two copies before calling any of it
  duplication, and it says nothing about overlapping coverage. Shared imports are no signal, since
  nearly every test imports the same core modules. Other languages: `not measured`. Either way point to
  `ci-suite-audit` (redundant suites) and `ci-coverage-audit` (do green tests catch bugs); run neither.

**Declaration rule (default):** any two triggers, or any one for 7 consecutive days. E7 alone is a Day 0
fix, not a window. Count E5 once even if both routes fire. Cite dated daily observations
or reconstruct each day's result with evidence available then. One rolling count, overlapping
reports or missing days cannot prove a streak. Distinguish continued firing from new incidents.

**Recovery window open** (an open issue titled `CI churn recovery:`): report the SOP's exit gates
(X1–X10 by default) instead of the triggers. Use its actual gate count, flag unavailable exits.

**Choose the response before writing.** An open recovery takes precedence. Otherwise follow
the verified adopted SOP's triggers, declaration, response and exits. A draft cannot authorize
a declaration. With no adopted policy use the defaults. If adoption is uncertain, label any
default comparison provisional and verify policy before recommending action. When an adopted SOP leaves the response open, use the scope choices below with its rule and source. A product hotspot
alone never warrants a blanket CI pause. Keep all gates in force in every proposal.

**Wording (print exactly, filling placeholders):**

- *Default rule met with product-only E5 and no demonstrated CI disruption:*
  > **Recommended next step (proposal — you decide):** Target <affected behavior> for stabilization through <hard end date>. Evidence of product churn: <E5 route, citations, values, thresholds and rule met>. Test <suspected mechanism> against <disconfirming result>. Keep unrelated work and all gates running. At <review date by the deadline>, check <measurable invariant and recurrence criterion>. Exit on verified success. If it fails, evidence is missing or disruption spreads, escalate to <operator> for a scope decision by the deadline. No automatic extension or pause.
- *Default rule met with demonstrated CI churn:*
  > **Recommended next step (proposal — you decide):** This repo shows recurring CI churn: <E-ids fired, each with value, threshold and source>. <Policy source or absence>. I recommend pausing new non-CI work (features and non-urgent refactors) for one short, time-boxed cycle, and spending it on root-cause analysis of what fired: <the fired triggers with their sources and issue links; name a failure class only when E1 or E6 fired>.
  > 1. Run `/whack-a-mole` over the CI failures, and file one umbrella per root cause.
  > 2. Limit additions implicated by the evidence for the cycle. Keep all existing gates in force.
  > 3. Before starting, set a hard end date and an exit condition. For example: the qualifying CI lane green on 10 consecutive runs, and no new member of the class for 14 days.
  > 4. Afterwards, write down what worked as this repo's CI churn SOP.
  >
  > Nothing is paused unless you decide it. If you'd rather keep going, say so, and I'll record the proposal as declined.
- *Adopted SOP, rule met:*
  > **Recommended next step (proposal — you decide):** Per <adopted source>, <trigger IDs and values> meet <rule>. I recommend <prescribed response and exit gates>. Nothing changes until you decide.
- *Default rule met, scope unclear:* `Operator decision: verify <affected scope and evidence gap> before choosing a response to <fired triggers>.`
- *Rule not met or indeterminate:* `Churn: <fired IDs and unavailable inputs>. <Rule and source>: <below threshold or insufficient evidence>.` No recovery proposal. Retain the E7 Day 0 exception.
- *Recovery window open:* `CI churn recovery <#tracking>: exit gates <met>/<total>; hard stop <date>.` Name any gate trending to miss (SOP §4.7).

## Step 3 — Lens 3: release recalibration

Read the DB using `releases check`, `releases list`, and the `python3 utils/timeline/export_timeline.py --json` payload. In a repo that vendors the harness, those live at `.xyz/utils/py/releases_app.py` and `.xyz/utils/timeline/export_timeline.py`; `check` takes a lock in the git directory, so run it against a copy of `releases.db` and `releases.sql` in a scratch git repo. Cite the DB generation numbers in the report.

**Join the ledger to GitHub before counting it.** For every roadmap row keyed to an issue, read the issue's `state` and `closedAt` (`gh issue list --state all --limit 1000 --json number,state,closedAt`, one call) and report the rows that contradict it (a closed issue still Queue or In progress). Those rows are drift, never backlog. Their closed issues can remain historical incident members
under signals 3–4, but never become live/open members because of the stale row. Where the repo has a drift checker, run it read-only and print its result.

Skip silently if the DB is absent, has no unshipped releases, or contains only the installer's seed block (e.g., a release whose description says EXAMPLE / "replace this", or that has an empty target date and tracking issue). Reporting drift against a seed is precisely the "do not treat a sparse file as an incomplete one" failure §GH-381 forbids.

Otherwise, for each unshipped release in the payload: join its `milestoneRef` (or `milestone`) to its issue set
(`gh issue list --milestone "<title>" --state all --limit 500 --json number,state,closedAt`). GitHub owns actual membership and
open/closed state; the DB defines planned bands, not live membership. Verify doc-derived joins
against GitHub and report mismatches as drift. Separate open members as current backlog from
closed members as historical delivery; retain both in membership/theme analysis. Paginate the
remaining members or label coverage incomplete when the result limit is reached.

**If `milestone` is null, `milestoneRef` is empty or a placeholder such as `milestones`, or the repo
has no milestones at all, the join is impossible — fall back to the release's planned intent in
its `blurb` or `exit` prose, labelling the membership/status join unavailable; prose does not
establish actual issue state or membership.**
Do not report a 100% orphan share as backlog drift in that case: with no milestones to belong to,
that number measures a **missing binding**, and the actionable finding is "bind a milestone (or
create the milestones) so the next run can join" — not "the backlog is unplanned."

Then compare the planned theme against the observed flow distribution and the top targets, and
surface:

- Does the arc's `Description:` still describe where effort actually goes?
- Is a top radar target unclaimed by any planned band? Mark each reported target **claimed by
  <band>** or **UNCLAIMED** — a claimed target is context, an unclaimed one is the finding.
- Has the milestone's issue set drifted from its stated theme?
- The **orphan share**: what fraction of open issues belong to no milestone at all? A large
  unassigned majority means the bands describe less of the backlog than they appear to. Only
  meaningful once at least one real band exists — 100% orphan in a repo with no milestones is a
  young repo, not a planning failure.

Advisory only. Say "the plan says X, the repo is doing Y" and stop.

## Step 4 — Report in-session

Treat the in-session reply as an **SDLC Process Coach & Strategic Decision Memo**, not a cold forensic data dump.
Speak in the voice of an experienced, encouraging Principal Engineer or Agile Process Coach who cares about
developer momentum, team health, and sustainable delivery velocity.

When no targets, no umbrella observations and no actionable signal 10 observations were found, give a brief version of the overview below, include flow (§3) and Step 2c, giving an all-clear only when supported. Skip the longer coaching narrative and retrospective sections. Umbrella or actionable signal 10 observations alone still get the Structured Evidence section and Step 5.

Lead directly with a warm, insightful two-paragraph executive narrative, followed by prioritized coaching recommendations and a clean summary of the evidence. Keep the raw commit tallies, mathematical proofs, and forensic debug traces in the persisted evidence report unless specifically requested.

**Every number in the narrative comes from a lens table in the same report, or is printed as
`estimate, not computed`.** The narrative never introduces a figure of its own. **Work is called done
only with the repo's state word and its evidence**: landed (merge SHA), deployed (deploy record), run
(a run record for a data operation such as a backfill). A closed issue is `closed`, not `fixed`, and
a merged fix PR is not a completed backfill.

### 1. The SDLC Process Coach Narrative (The Opening Two Paragraphs)

Every report, including clean runs and dedicated multi-week arc reports, starts with a concise, minimal-jargon overview before technical sections (after any title/window metadata). Use the opening narrative for this, rather than adding another summary. Explain where the project is heading, what useful capabilities actually landed, what operating and reliability work it takes to sustain them, what that means for users or maintainers, and the recommended focus next. Explain technical terms only when needed to understand the decision.

Ground this overview in the report's cited evidence and distinguish observation, inference and unknowns. Balance delivered value with operating burden; neither commit volume nor commit-category percentages measure time spent, effort, productivity or value. Infer burden from concrete evidence such as repeated repairs, review/merge friction or human intervention, and label that inference. If evidence is missing, say what cannot be concluded. Derive the verdict afresh for each window; examples illustrate tone, never prescribe findings or a stabilization recommendation.

#### Paragraph 1 — High-Level Wins & Velocity (Celebrate Momentum)
- **Acknowledge and celebrate progress first**: Recap verified progress from merged PRs on trunk;
  do not call an unmerged PR, closed issue or completed capture doc shipped work. Highlight newly shipped user-facing features (`feat:`), major architectural milestones, closed blockers, and performance or DX wins.
- **Affirm team effort**: Give the engineering team genuine credit for moving the needle, recognizing where delivery momentum is strong and durable improvements were made.

*Example*: "Over the past three weeks, the team has sustained impressive feature momentum—landing major capabilities including the GitHub Pages documentation portal and the cross-device AgentChorus bridge. Crucially, the team also demonstrated excellent follow-through on quality by knocking out repeat blockers in the telemetry subsystem, turning hard-won operational lessons directly into durable repo policies."

#### Paragraph 2 — SDLC Health, Flow Friction & Potential Regressions (Process Coaching)
- **Assess process health & the RGT trajectory (The Arc)**: Describe how recorded commit activity is distributed over time, without treating it as time or effort spent. Compare the current Run/Grow/Transform (RGT) mix against predecessor runs or the prior window (see §3 below for the full trajectory numbers), evaluating whether the team is gradually escaping high-maintenance "Run" churn to unlock more "Grow" feature velocity, or if the arc has remained stalled in firefighting across multiple sittings.
- **Spotlight potential regressions & hot spots**: Explicitly identify any **regressions** (e.g. recently modified files or new features that suffered rapid follow-up hotfixes, broken test guards, or reopened tickets) as well as chronic recurring defects that keep pulling developers away from forward progress.
- **Provide empathetic coaching**: Explain the real-world impact on team velocity, cognitive load, or release stability, pointing out whether the team needs a focused stabilization sprint, better guard tests, or unblocking on stuck PRs.

*Example*: "At the same time, our delivery rhythm is feeling the strain of reactive maintenance: over 75% of recent non-harness commits were categorized as bug fixes and chores (essentially unchanged from 76.7% in our previous run, showing that our maintenance arc has remained stubbornly flat). More importantly, we're seeing signs of short-cycle regressions in the root resolution logic, where three separate follow-up fixes had to be applied within days of landing. These repeated repairs suggest an operating burden, although commit counts do not tell us how much time it took. A focused stabilization pass is worth considering if those failures are still disrupting delivery."

### 2. Prioritized Coaching Action Items

Follow the coach's narrative with up to three clear, high-leverage recommendations framed constructively: as many as the evidence supports, and none when it supports none. Every recommendation must specify an actionable step and how to know it succeeded:

    Recommended next step: <specific, high-leverage action, owner/decision when known, and completion condition>

When Step 2c yields a proposal, even in a brief report, name the demonstrated scope in paragraph 2 and use its exact
wording as the first action item. Keep product recurrence distinct from CI disruption.

These recommendations are also Sink B's `## Top 3 — highest-impact improvements` checklist (Step 5).

*Example*: "Recommended next step: Review the failing input with the maintainer and verify that the corrected result survives a repeat run."

### 3. Structured Evidence & Technical Highlights

Translate the underlying analytical lenses into clean, easily digested human takeaways:
- **CI churn (Step 2c)**: the policy source and trigger table with E5 evidence, or open recovery exits; then the three *Test-suite health* lines.
- **Flow Balance & RGT Arc**: Summarize the Run/Grow/Transform commit-activity mix alongside the trend across prior runs or windows (e.g. "Run/Maintenance: 76.9% [vs 76.7% in Run 2] · Grow/Features: 14.2% [vs 14.4%] · Transform: 0% (rgt: declarations: 0 of 20 governing GitHub records checked) · Denominator: 607 commits"), clearly illustrating whether the development arc is trending toward feature momentum or stuck in KTLO.
- **Top Recurring Targets & Regressions**: List the top 2–4 defect clusters in a simple bulleted format, clearly distinguishing **Recent Regressions** (bounceback on recently touched code) from **Chronic Tech Debt** (long-standing multi-week issues). Include why each recurs and what a single clean fix accomplishes.
- **Regressed After Declared Fixed**: one row per class that was declared fixed and came back
  (GH-779; format of HiQS-Labs/rebalanceOS#257). Evidence is signal 4 (false closes) plus a closed
  issue whose class recurs in a later issue or target:

  | Class | Declared fixed | Came back | Rule | Mechanical guard |
  |---|---|---|---|---|
  | DB bypasses | #27 (08-17) | #136 (08-30) | One gateway; no raw `sqlite3.connect` | SQLite gateway ratchet |

  **Rule** is one portable sentence another project could adopt. **Mechanical guard** names the
  test, ratchet, or CI check that fails when the class returns; `prose only` is itself a finding —
  classes that regressed almost always had only a principle, an SOP, or a closed issue. Carry the
  same table into Sink A.
  **Both the "Declared fixed" and the "Came back" cells name issues, never PRs**: a fix PR is the
  declaration, not the return. "Declared fixed" means the issue was closed as completed and stayed
  closed until the "Came back" issue was filed; print how long it stayed closed, and a close reverted
  within a day (signal 4) is not a declaration. The guard cell names an existing guard, found by
  reading it, or `prose only`; it never recommends adding one — that is the operator's call under the
  repo's own test rule.
- **Process Friction & Governance Growth (signal 10)**: only when actionable. Name the rule or document,
  the PR and distinct-day counts or the net growth, any enforcement inconsistency actually read, and each
  sub-signal's yield with inspected/total PRs. A 10B candidate names the document, its net delta and the
  decision it informs (fix now, simplify, defer, or propose retirement). Neutral growth gets one line.
  Carry it into Sink A.
- **In-Flight Work & Open PRs**: State clearly whether current PRs are actively addressing these targets, blocked by conflicts/stale reviews, or if the targets are completely unowned.
- **Release Plan Alignment**: Highlight in one or two sentences whether actual work matches the active roadmap milestone, calling out any untracked orphan work.

If no action or intervention is needed, affirm that cleanly: "Recommended next step: Keep current course; the flow balance is healthy and no significant regressions were detected."

### 4. Multi-Week Retrospective Arc (Offer & Invocation)

When prior reports spanning multiple weeks (or runs) are discovered across `RADAR/`, `docs/radar/`, or `PROJECT/1-INBOX/`, conclude the in-session response with a proactive offer:

> *"Found <N> prior radar reports spanning the last <X> weeks (<start_date> → <end_date>). Would you like a high-level multi-week retrospective summarizing our long-term RGT trajectory, defect retirement rate, and roadmap convergence?"*

If invoked directly with `/radar --arc`, `/radar --summary`, or when the operator accepts the offer, produce a dedicated **Multi-Week Arc Retrospective** formatted as follows:

1. **The Macro-Arc Narrative (SDLC Process Coach)**:
   A 2-paragraph retrospective framing the team's multi-week journey: how the balance of feature delivery vs maintenance has shifted over the full horizon, acknowledging major systemic wins, and evaluating whether tech debt is draining or compounding over time.
2. **Longitudinal Flow Trajectory (RGT Across Weeks)**:
   A compact comparison table tracking the progression across every recorded report:

   | Report / Date | Window | Run (KTLO) | Grow (Feat) | Transform | Context / Milestone |
   |---|---|---|---|---|---|
   | `2026-08-07` (Run 1) | Jul 17 → Aug 07 | 94.0% | 6.0% | 0% | Gate-repair cycle |
   | `2026-08-28` (Run 2) | Aug 07 → Aug 28 | 76.7% | 14.4% | 0% | Core feature unlock |
   | `2026-09-02` (Run 3) | Aug 12 → Sep 02 | 76.9% | 14.2% | 0% | Steady flow, resolver churn |

3. **Defect & Regression Scorecard**:
   - **Total Unique Targets Tracked**: Count of all targets across all historical runs.
   - **Durable Retirements**: Recheck cited fixing commits/merged PRs and current GitHub issue history
     before treating historical strike-throughs as durable retirements (and require verified quiet).
   - **Recent Regressions vs. Chronic Debt**: Targets that bounced back vs targets remaining open across multiple runs.
   - **Symptom-Masked / Unresolved**: Targets marked quiet without verified code fixes.
4. **Strategic Recommendation for the Next Arc**:
   One high-leverage strategic recommendation for engineering leadership advising where to focus team energy in the upcoming cycle or quarter.

## Step 5 — Persist the report (two sinks, one confirmation)

Skip entirely when there are no targets, no umbrella observations (signal 8) **and** no actionable
signal 10 observations. An umbrella-only run writes both sinks: the report carries the re-score
evidence, the live issue gets the umbrella row. So does a signal 10-only run: the report carries its
evidence, the live issue gets the `## Process friction — Signal 10` section.

### Target IDs — stable across runs

A target is identified by what it centers on, never by its prose:

- **Seam-shaped, one function:** `RADAR-<function-name-slug>` (function name preferred over file
  path — it survives file moves).
- **Seam-shaped, one file:** `RADAR-<basename-sans-extension>`.
- **Class-shaped:** `RADAR-class-<short-class-slug>`, chosen once at first sighting.

Slug rule: lowercase, non-alphanumerics → hyphens. **Match before you slug**: compare with targets
in Sink B and the latest Sink A before minting an ID. Two or more overlapping member issues or
the same qualified function/file seam identify **candidate matches**, not automatic identity.
Verify the shared failure mechanism and affected scope using GitHub/code evidence; the same hub
file or similar name alone must not collapse unrelated defects. Reuse a uniquely confirmed ID.
If multiple IDs plausibly match, preserve their identities and links, report the ambiguity and
ask which is canonical before merging/renumbering; do not mint a duplicate to escape the choice.
Incomplete prior-board coverage leaves matching unverified, not proof of a new target.
**Never re-slug a live target.** A verified seam rename keeps its original ID and a
`formerly <old name>` alias; preserve first-seen and run history rather than resetting age.

### Sink A — evidence, immutable

Write `PROJECT/1-INBOX/RADAR-REPORT-YYYY-MM-DD.md` — **if that filename already exists, this is the
Nth run of the same day: append `-runN` (`RADAR-REPORT-2026-08-07-run2.md`) rather than overwriting.
A same-day rerun is a distinct immutable snapshot, and "never edit a prior report" outranks the
one-doc-per-date convention.** PDDA frontmatter
(`title status created updated owner goal` + `doc_type: report`), the full three-lens analysis
with citations, and the checklist as it stands at generation time (a historical record, not a
second live copy). Never edit a prior report; a new run writes a new dated doc. No ROADMAP pointer
— 1-INBOX carries no coverage requirement. **Sink A is committed on the current branch as part of the
same confirmation, or its header says `not committed (local only)`**: an uncommitted report is
invisible to the next run on another clone, and the trend line, E8 and the umbrella quiet streak all
read it. If the repo has no `PROJECT/` tree, offer repo root as
a fallback location and say so in the report header.

**Executive Summary Requirement for the Report Document**:
The written report doc must open with the identical **two-paragraph SDLC Process Coach Executive Summary**
(following Step 4.1’s plain-language overview requirements)
immediately below the frontmatter and window metadata header. This guarantees that anyone browsing
`PROJECT/1-INBOX/` immediately encounters an encouraging, insightful overview of the cycle before diving
into the technical lens tables, degradation matrix, and forensic commit citations.

### Sink B — completion state, live

One issue body, in this order, so a reader who stops after the first section still knows the outcome:

1. `## TL;DR` — plain English for someone who does not work in this repo.
2. The link to the newest report doc and the window line.
3. The target checklist, then `## Umbrellas — re-scored`, any `## Process friction — Signal 10` and any `## CI churn` section.
4. `## Quick wins — codebase` — a checklist.
5. `## Top 3 — highest-impact improvements` — a checklist.

Sections 1, 4 and 5 are rebuilt on every run from that run's evidence; their rules are under
"Sink B — TL;DR, Quick wins and Top 3" below. The target checklist keeps its carry-forward rules.
Search first:

    gh issue list --label radar --state all --limit 50

Apply the evidence-authority coverage rule before selecting or creating a board: if the cap or
unreadable pages leave the candidate set incomplete, read the remaining pages or report board
selection unavailable. A bounded/truncated search is never proof that no canonical board exists.

- **none** → `gh issue create --label radar --title "radar: <repo> — recurring targets" --body-file <preview>`
  (create the `radar` label first if the repo lacks it; without `--body-file`, `gh` prompts and a
  headless run cannot answer)
- an open `radar`-labelled issue with none of a `RADAR-` target heading, an `## Umbrellas — re-scored`
  section or a `## Process friction — Signal 10` section is not the board; report it and
  continue the search without it.
- **one or more, all closed** → stop and ask the operator whether to reopen the newest one or start a
  new one; never create a second issue with the same title while a closed one exists.
- **exactly one open** → update in place: carry unchecked items forward by ID, append new targets,
  strike through targets whose seam went quiet citing the fixing commit, update each target's
  `first-seen: <date> · runs: <n>` line, then comment with the run delta and the new report link.
  Never open a second radar issue.

  **Never strike through on symptom disappearance alone — require a citable fix.** A target may go
  quiet because a *different* target's fix masked it, not because its own defect was addressed.
  Third calibration run found a live instance: a store-bloat class was a plausible cause of the
  memory pressure tripping a separate unbounded-ceiling class, so shipping the reclaim work would
  have silenced the ceiling's symptom while its defect — no enforced bound — stayed exactly where
  it was. A false strike-through is worse than a missed one: it resets the aging clock on a live
  defect and destroys the one signal reconciliation exists to produce.
  So: strike through only when a verified trunk commit or merged PR **names the seam**, with
  live issue/PR history checked; a doc-only completion claim or unavailable live evidence earns no retirement. If the symptom stopped but no
  such commit exists, keep the target open, increment `runs:`, and annotate it
  **`quiet, unexplained — possible symptom masking by <other target>`**. Where two targets are
  causally linked, say so under both.
- **more than one** → stop and ask the operator which is canonical.

When writing, carry Step 2c's evidence and exact wording into Sink A. Include the
`## CI churn — <date>` section in Sink B only for a proposal, with one unchecked item:
`Operator: approve or decline <same scoped proposal> (see report for evidence and review terms)`.
For product-only stabilization name the behavior and deadline. Never turn it into a CI declaration.

Checklist items are grouped under their target heading and each names a file, a function, and an
acceptance condition, so a different agent in a later session can execute one cold:

```md
## RADAR-ensure-gitignore — 3 issues over 47 days · first-seen: 2026-08-07 · runs: 1

- [ ] Fix `ensure_gitignore()` to handle both directions (add-ignore and un-ignore) — `relay-automation/xyz-vendor.sh`
- [ ] Cover both directions on a fresh vendor in the existing vendoring suite (no new test suites in XYZ-forge: XYZ-forge `AGENTS.md` *No new tests*, GH-831; a repo whose own AGENTS.md requires tests follows its own rule)
- [ ] Close #18 / #314 / #440 with the commit SHA — none of them doc-only this time
```

**`## Umbrellas — re-scored` — one section, appended after the target sections, one row per
umbrella found by signal 8.** The first line is the fixed row; the second is a continuation:

```md
## Umbrellas — re-scored

- [ ] #<n> — filed at <score> (<run>), now <score> (<window>), fix merged <YYYY-MM-DD PR #m | not yet> → holding | class survived — recommend reopening | solved
      cluster <slug> · baseline observed | legacy — no signature (reconstructed) | filed-custom (non-comparable) · quiet <k>/2 (<report-a>, <report-b>) · class RADAR-<id> | none
```

- `filed at legacy` when the umbrella has no signature (the baseline is reconstructed and can
  show `class survived`, but never earns quiet credit until an operator adds a real signature —
  radar never edits the umbrella).
- **holding** — the fallback: every observation that is neither `class survived` nor `solved`.
  That includes an open umbrella with no fix yet, an open umbrella whose fix merged but whose
  post-cutoff score is still ≥ 5 (the displayed score says the class is alive; the umbrella
  is still open so there is nothing to reopen), and an observation whose evidence was
  unavailable. `quiet k/2` counts consecutive below-5 observations *after* the cutoff; an
  active (≥ 5) or unavailable observation earns 0 and resets the streak.
- **class survived — recommend reopening** — the umbrella is **closed** and the post-cutoff
  score is ≥ 5 (whack-a-mole's own floor is "no cluster *above* 5"; radar deliberately keeps
  the conservative boundary). Radar recommends; it never reopens.
- **solved** — the only state that is struck through, and only on `quiet 2/2` **and** a `fix
  merged` PR. This is the umbrella form of the "names the seam" rule above: a citable fix plus
  two quiet observations. "Consecutive" means the two most recent Sink A reports (filename
  date/run suffix, UTC) on **distinct dates** — a same-day `-runN` rerun is not a second
  observation. The streak resets to 0 on any run scoring ≥ 5, on an unavailable input, on a
  changed cutoff, or on a changed signature or weights (two low scores over different
  memberships or scales are not one streak). Two observations is what the rule asks; it is not a
  claim about elapsed exposure.
**`## Process friction — Signal 10` — one section after the umbrella section, written only for an
actionable signal 10 observation.** One unchecked row per observation, rebuilt from each run's
evidence; it has no `RADAR-` ID, score or carry-forward, and it is a board-recognition marker rather
than a target:

```md
## Process friction — Signal 10

- [ ] <rule or document> — <10A: n PRs over d days | 10B: +x% / +y bytes> (<window>) · <inconsistent enforcement read | none read> · read <inspected>/<total> PRs · decision it informs: fix now | simplify | defer | propose retirement
```

### Sink B — TL;DR, Quick wins and Top 3

The issue's first section and its last two (GH-1872). All three follow **Cite or drop** and are
produced only when Step 5 runs: a run with no targets, no umbrella observations and no actionable signal 10 observations still writes nothing.

**`## TL;DR`.** Three to five short sentences or bullets, condensed from the Step 4.1 overview: the
same verdict in fewer words, never a second one. Cover, in order, whichever of these the run's
evidence supports: how the project is doing, what got better, what keeps going wrong, and the one
thing to do next. Where the evidence supports no statement for one of them (no verified win, no
supported action), leave it out or say plainly that it is not known this run; never fill the slot.
Write it for a reader outside the repo:

- Everyday words. No acronyms and no radar vocabulary (Run/Grow/Transform, KTLO, lens, sink, seam,
  umbrella, trunk, SOP).
- No target IDs, commit SHAs or file paths. Describe a problem by its effect ("merged work
  sometimes has to be repaired by hand"), not by its name.
- At most two numbers, each already in a lens table, in plain form ("about three in four changes
  were fixes"). An issue link may close a sentence as a pointer.
- If the report is degraded, say in one plain sentence what could not be checked.

**`## Quick wins — codebase`.** Up to five unchecked items. Each is a code or doc change one person
can finish in a single small PR: roughly under an hour, Easy to reverse, no design decision. Each
names the file or function, the change, the done condition and the citation that supports it.
Workflow and process changes do not go here. When an item belongs to a target, reuse that target's
checklist wording and end with `(RADAR-<id>)` rather than writing a second acceptance condition.
"Verify before naming a fix" applies in full: an item not checked against the code at the trunk SHA
is left out, because an unchecked hypothesis is not a quick win. None found → the section holds the
single line `None this run.` Never pad.

**`## Top 3 — highest-impact improvements`.** At most three unchecked items, most valuable first.
Each may change the codebase or the workflow and process around it. These are the Step 4.2
recommendations in checklist form: the same items, not a second list, so when Step 2c
yields a proposal that same scoped proposal is item 1, shortened to one sentence that points to the report;
the full Step 2c wording stays in the reply and Sink A. Each item is one plain sentence saying what
to do and why it matters, then its evidence (`RADAR-<id>`, lens or trigger ID) and its completion
condition. A code fix that was not checked against the code keeps Step 2's label
`hypothesis, not checked against code`.
Size is not a filter here; an item that is also a quick win appears in both sections with identical
wording. Fewer than three supported by evidence → list fewer; none supported (an umbrella-only run
can have none) → the section holds the single line `None this run.` A process item is a proposal for the
operator and stays inside the Guardrails: radar proposes and never pauses, labels or declares, and
it follows the repo's own test rule rather than recommending a new suite or guard.

```md
## TL;DR

- Work is landing steadily, including features that had been planned for a long time.
- Merging several changes at once still breaks things that then need hand repair, and it keeps happening.
- Next: fix the merge tool's cleanup step before starting new feature work.

## Quick wins — codebase

- [ ] Fix `ensure_gitignore()` to handle both directions (add-ignore and un-ignore) — `relay-automation/xyz-vendor.sh`; done when a fresh vendor passes both directions in the existing vendoring suite (#18, #314, #440) (RADAR-ensure-gitignore)

## Top 3 — highest-impact improvements

- [ ] Give merge cleanup one path for retiring clones, so a failed batch stops needing manual rescue. Evidence: RADAR-merge-cleanup (10 issues over 12 days). Done when two consecutive batches land with no hand repair.
```

**Both checklists show the current run only.** Rebuild them each run, then compare with the prior
board. An item this run still lists keeps its action sentence, so it is recognisably the same item,
and carries this run's evidence and counts. If the prior board had it checked and its completion
cannot be verified, list it unchecked with `(marked done on the prior board; not verified)`. Every
prior item that leaves, whether done, superseded, outranked or no longer supported, is named in the
run-delta comment with the reason; for a completed item the comment cites what completed it (a merge
SHA or merged PR for code, the operator's recorded decision for a process item). Nothing stays
listed only because it was listed before.

Sink A records the two checklists as they stand at generation time, like the target checklist, and
does so even on a degraded run where Sink B cannot be written. It does not repeat the TL;DR: the
report already opens with the Step 4.1 overview the TL;DR condenses.

### Confirmation

Preview both artifacts, write on **one** confirmation covering both sinks. Never ask twice.
Then offer — do not assume — to hand the targets to `start-marathon`.

## Degradation table

| Missing | Lost | Still runs |
|---|---|---|
| `gh` / auth, including partial API/history access | Authoritative work-state, relationship/history and membership checks; affected PR/CI reads; Sink B without access | Mark the **whole report degraded / partially verified** and identify affected confidence/claims. Git/docs can seed labelled fallback; unavailable history earns no zero counts or quiet/solved credit. Preview Sink A with these limits; confirmation is still required to write it |
| `PROJECT/**` | Doc hints/capture context, doc-fallback RGT and Sink A's normal location | GitHub-first Lenses 1-3, including kinship and explicit GitHub RGT, still run; offer repo-root fallback for Sink A |
| Conventional commits | Lens 1 inference | Report the Unclassified share as the finding it is |
| `releases.db` absent, or seed-only | Lens 3 | Everything else; PLAN reads "no release plan" — a valid state, not a gap |
| `releases` CLI or timeline script not at the named path (vendored under `.xyz/`, or absent) | Lens 3 joins | Everything else; state the path tried |
| No prior Sink A on any branch | Trend line, E8, umbrella quiet streak | Everything else; E8 reads `unavailable`, the prior window comes from git and is labelled as such |
| Closed issues (zero) | Lens 2 signal 4 entirely | Everything else; say "nothing has had time to recur" rather than implying a clean sweep |
| `gh` / auth (Step 2c) | E1, E2, E3, E6, and the effectiveness line | The rest of the trigger table, plus growth and DRY (git only); those four and effectiveness read `unavailable`, never "not fired" or "no failures" |
| No CI churn SOP | The SOP's own thresholds | Step 2c on its defaults, with the matching scoped wording when the rule is met |
| `gh` review reads capped or unreadable (signal 10A) | 10A for the uninspected PRs; the 10B justification | Everything else, including 10B's measured growth; state inspected/total PRs and the cap. 10A reads partial, never "no friction", and a fired 10B reads `justification unknown` |
| No window-start trunk snapshot (signal 10B) | 10B | Everything else, including 10A's measured yield; 10B reads `structurally unavailable`, never "no growth" |
| History < ~2 windows | The trend line, and most of Lens 2 | Lens 1 for the current window only; state that recurrence is structurally unobservable this young |

Always state which rows applied and what they cost the verdict. A successful `gh` command does
not establish complete coverage of every needed endpoint/page; record claim-level read failures too.

## Sibling: sanity-check for a disputed blocker

When this report identifies a costly repair loop or a proposed blocker whose
requirement value, user impact, or urgency is unclear, recommend
[sanity-check](../../1-hourly/sanity-check/SKILL.md) to the operator. Name the
specific target and evidence and the decision it would inform: fix now, simplify,
defer, or propose retirement. Broad maintenance volume alone does not prove that
any particular guard or feature is unnecessary. A signal 10B candidate for proportionality review
is such a case: name the document, its net growth and the same four decisions.

Radar recommends; it does not automatically invoke sanity-check or inherit its
issue-filing authority. Preserve Radar's existing report approval boundary and
reuse any current sanity-check disposition for the same evidence. Do not bounce
back into Radar through a reciprocal pointer unless the scope or evidence has
materially changed.

## Sibling: recommend the repo's own verification assets

When Lens 2 surfaces a recurring-defect cluster or a regression target whose surface
is mechanically checkable — parsers, codecs, validators, CLI input handling,
serialization boundaries — check whether the repo already owns an automated
verification asset that could exercise it: a fuzzer (`cargo-fuzz`, libFuzzer, AFL++,
oss-fuzz configs, go-fuzz builds), a property-based suite (hypothesis, fast-check,
QuickCheck), a dedicated `fuzz`/`soak` script target, or the repo's own registered
gate entry points (in XYZ-forge, the `validate.sh` tiers). If one exists and covers
the cluster's surface, add a **Verify with** line to that target's row recommending
the operator run it against the cluster signature; if it covers only an adjacent
surface, the more valuable recommendation is usually to **extend** it — corpus,
dictionary, or input class — toward the signature. Cite the detection the same way
any claim is cited: the file, config, or entry point that proves the asset exists
(`Cite or drop`).

Radar recommends and never executes: it does not run the harness, extend corpora,
or gate the report on the recommendation's adoption. This stays silent when there
is no qualifying target or no detected asset — a clean run manufactures no
paperwork — and never bounces a reciprocal pointer back into Radar from the asset's
own docs.

For a selected suitable cluster in XYZ, recommend
[defect-campaign](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/4-occasional/defect-campaign/SKILL.md)
to specify bounded discovery with the existing ATE/fuzz assets. This is an optional
operator handoff, not execution, new CI cases or remediation approval.

## Boundaries

| Tool | Owns | Radar's difference |
|---|---|---|
| `weekly-shipped` | Outward recap of what shipped | Inward, diagnostic, judgmental |
| `start-marathon` | Ranking and preparing marathon candidates | Radar asks what deserves to be a candidate; feeds it, never requires it |
| `/honest` | Whole-repo maturity read | Windowed (21 days) and mix-focused |
| `pdda.sh glance` / `releases-current` | Doc-state inventory | A verdict across git + issues + docs + releases, not an inventory |
| `/10days` | Sweeps issues then **executes** | Radar never executes anything |
| `whack-a-mole` | Files one umbrella per run for a churn cluster, with a Cluster signature | Radar re-measures that signature on every run (signal 8) and is the only thing that calls the class solved — never issue closure |
