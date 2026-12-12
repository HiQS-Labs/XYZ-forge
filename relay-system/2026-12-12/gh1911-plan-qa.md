# RELAY · GH-1911 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-12.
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
6. **Manual relay: commit only the relay file** (`relay(gh1911-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1911-FLIGHTDECK-SKILL.md` (plan only; no code yet)
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-12
- Definition of Done: the plan is grounded in the real code paths, covers every requirement in
  issue #1911 (below), extends the existing Flightdeck connectors/aggregator instead of building a
  second system, and has falsifiable acceptance checks. Approve when no Blocker/Should remains.

### Operational envelope

Local, single-operator developer CLI on one Mac. Read-only over local data plus `gh search`. No
server-side, multi-tenant or distributed concerns. Machinery and tests must be commensurate with
a ~150-line module plus one SKILL.md. XYZ-forge forbids new test suites/registry entries (GH-831);
verification is existing suites plus a manual smoke receipt under `TESTS-RESULTS/`.

### Step A — paraphrase first (GH-1414), before reading anything else

Read ONLY the plan file above. Before opening the issue, source files or anything else, write in
your block 2–5 sentences each under **What this proposes** and **How the existing system works,
per this document**, plus a short **What it's not**. Label inference as inference.

### Step B — then validate against sources (label this part source-backed)

Requirements (issue #1911, operator decisions 2026-12-12):
1. New skill `flightdeck` reusing the existing Flightdeck scripts to scan, in order: T3 Code logs,
   Rebalance HiQS signal (if it exists), Clio prompts, then plain GitHub activity.
2. Summarize all project/repo activity and the user's trajectory.
3. Break each segment up by repo and task/mini-project.
4. A summary for every segment whether or not an updated PR exists yet.
5. A parameter that optionally launches the Flightdeck web server.
6. Operator decisions: default window last 24h (overridable); output printed in chat + dated
   Markdown file outside any repo, nothing to GitHub; `--serve` enables `t3_code` for the server;
   GitHub scope = the operator's own PRs/issues across all orgs.

Source paths: `src/flightdeck/connectors.py`, `src/flightdeck/aggregate.py`,
`src/flightdeck/contract.py`, `src/flightdeck/server.py`, `web/flightdeck/README.md`,
`skills/README.md`, `skills/2-daily/file-xyz-bug/find-xyz.sh`,
`utils/pdda/check_inventory_ratchet.py`, `AGENTS.md`.

Questions:
1. Are the plan's claims about the snapshot shape, `ConnectorConfig`, server routes and the
   inventory ratchet true at the cited lines?
2. Is any requirement above missing or mis-scoped (e.g. "Rebalance if it exists": does the plan
   degrade cleanly when the Rebalance DB is absent)?
3. What prevents an unchanged candidate (skill not added, or digest that drops PR-less segments)
   from being reported as delivered — where is the intended rejection in the acceptance checks?
   Distinguish admission probes from final acceptance.
4. Does the plan extend the existing subsystem (connectors + aggregator + server) rather than
   duplicating it? Is `src/flightdeck/digest.py` the right home vs. the skill folder or `server.py`?
5. Segment-key rules (issue → PR → branch → thread → misc): any concrete input in the live
   data shape that would mis-group (cite the field)? Is the window logic (step 3, plus attaching
   older open PRs) consistent?
6. `--serve`: liveness probe, duplicate-server avoidance, t3_code enablement — correct against
   `server.py`? Is enabling `t3_code` in the digest's own config (stdout only) consistent with the
   README's reason for keeping it off by default?
7. Is anything over-built or under-built for the envelope? Challenge unneeded machinery.

Cite `file:line` for every claim. Behaviour-change requests need `Observed input:` /
`Affected scope:` / `Falsifier:` per the ground rules.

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

swept file: yes

**What this proposes**

The digest groups recent work by repo and task, then fills gaps with GitHub search (plan:125–169). The skill summarizes each segment, includes PR-less work and a trajectory, prints and saves the report, and can launch the dashboard (plan:173–195).

**How the existing system works, per this document**

The aggregator combines connector data into repo snapshots with lanes, issues, PRs and events (plan:55–64). The plan describes a capped live snapshot and an opt-in T3 reader controlled through immutable configuration (plan:65–71). A loopback server already serves the dashboard (plan:72–73).

**What it's not**

UI changes, new connectors, scheduling and GitHub publication are excluded (plan:16–22).

**Source-backed review**

References below use plan = PROJECT/2-WORKING/GH-1911-FLIGHTDECK-SKILL.md, relay = this file, Python basenames under src/flightdeck/. I read the seeded files directly because the indexed clone differs. I saw the ROUTER.md opening alongside the relay before Step A. I wrote the paraphrase before inspecting Flightdeck sources.

- [Pass] Keep the one-shot module beside the aggregator. The snapshot includes the listed collections plus snapshot_id (aggregate.py:143–149,173–181). Frozen config supports replacement (contract.py:72–80,104–109). A missing Rebalance path becomes unavailable and iteration continues (contract.py:63–64, connectors.py:391–395,978–992). Local digest output avoids the HTTP exposure described in web/flightdeck/README.md:13–16. The skill depth and locator order fit skills/README.md:3,17 and skills/2-daily/file-xyz-bug/find-xyz.sh:16–20. The proposed module adds neither loose scripts nor direct SQLite calls (plan:74–76,104–111, utils/pdda/check_inventory_ratchet.py:50–62,65–85).
- [Blocker] Fix GitHub fields and ownership. Observed input: plan:161–165 copies isDraft to issues and uses involvement despite relay:106. `gh search issues --help | sed -n '/^JSON FIELDS/,+3p' | grep -w isDraft` exited 1 (no match). `gh search issues --help | grep -E 'author |involves |isPullRequest'` exited 0 with “Filter by author”, “Filter based on involvement of user” and “id, isLocked, isPullRequest, labels, number, repository, state, title,”. Affected scope: both searches across orgs. Use --author=@me, omit isDraft on issues, forward --no-github at plan:186 and expose partial search failures. Falsifier: an authored issue and PR both appear, a comment-only contribution to another author's item does not, and disabling search makes no gh call.
- [Blocker] Specify T3-first scanning. Observed input: relay:98–99 requires T3 first. Plan:143–148 calls aggregate.py:53–55 once. connectors.py:965–984 iterates Rebalance and Clio before T3 regardless of the enabled set's order (contract.py:105–109). Affected scope: default digest. Define how to achieve the required order through existing readers, or obtain agreement to prioritize evidence after collection instead. Falsifier: record actual reader order showing T3 → Rebalance → Clio before GitHub, including when Rebalance is absent.
- [Blocker] Check T3 on launch and reuse. Observed input: with FLIGHTDECK_CONNECTORS=clio, plan:179–183 preserves clio alone (contract.py:104–109, server.py:89), contradicting plan:216. Even a default server serves static HTML at /flightdeck/ (server.py:52–64, contract.py:18). Affected scope: explicit settings, existing listeners and first launch. Create the log directory first, union t3_code into the effective server set, bound startup waiting and inspect /flightdeck.json sources (server.py:43–47, aggregate.py:177, connectors.py:979–981). Report disabled or unavailable distinctly without replacing a running process. Falsifier: clio-only launch enables both, repeat retains the PID, and a pre-existing disabled server yields a clear warning.
- [Should] Resolve parent and PR identities before fallback grouping. Observed input: plan:151–158 vs :213 sends parent t3_thread_id=P, issue=7 to issue:7 and its reference-free child parent_thread_id=P to thread:P (connectors.py:924–948). Qualified PR 9 can appear only in pr_targets, outside prs (connectors.py:857–858,917–919,945–947). Affected scope: linked lanes. Resolve the parent prompt's key where available, honor repo-qualified targets and define precedence for conflicting references. Falsifier: the linked pair shares issue:7, a same-repo target attaches PR 9 once and a foreign target never absorbs local PR 9.
- [Should] Separate activity from PR context. Observed input: plan:149–150 discards yesterday's open PR for today's active issue before :158–160 can attach it. The date-only search at :162–168 runs after filtering, so a 09:00 update passes a same-day search at noon with --hours 1 despite :214. Affected scope: cached open PRs and GitHub additions. Retain a context lookup, normalize updatedAt, apply the exact cutoff to both sources and avoid claiming complete PR absence when coverage is partial (aggregate.py:149–160,178–188). Falsifier: only the linked older open PR survives as context, without changing activity times or creating an old-only segment.
- [Should] Make the manual smoke reject lost work. Observed input: plan:204–208,212–214 checks rendered segments and a positive example. Dropping the sole PR-less lane upstream leaves every remaining PR line valid. Existing tests and JSON parsing cannot establish skill delivery (plan:204,207, AGENTS.md:143–146). Affected scope: final acceptance. Require the actual skill file and invocation, trace known input keys through JSON to chat and saved Markdown, and check trajectory (plan:187–195). Falsifier: a missing skill or deliberately omitted PR-less key fails the comparison, the intact report passes. Retain that manual evidence without a new suite (AGENTS.md:181–186).
- [Nit] Correct plan:64,188 to allow local/<slug> and preserve it as the heading when no unique alias exists (contract.py:39–47, aggregate.py:73–79).

VERDICT: FAIL
Basis: The plan reuses the right subsystem, but its proposed commands and grouping rules conflict with the required source order, authored scope, T3 enablement and segment coverage. No additional pre-existing plan defects found in the sweep. This is plan review only. No runtime suite or server was run. Handing off to Producer claude-a for revisions.

### Producer · Round 1 dispositions

All edits are in `PROJECT/2-WORKING/GH-1911-FLIGHTDECK-SKILL.md` (Design Specification digest steps 1-7, skill step 2-4, Ordered Implementation step 2 and 5, Acceptance).

- **B1 GitHub fields/ownership — Modified.** Implemented: `isDraft` dropped from the issue search (now `isPullRequest`, PRs filtered out); `--no-github` forwarded by the skill and makes no `gh` call; each search is its own source entry (`github_prs`, `github_issues`) so a partial failure is visible; exact `updatedAt` cutoff re-applied after the date-granular search. Declined the switch to `--author=@me`: the operator's 2026-12-12 answer to "GitHub scope" was the option described as "PRs/issues you authored, commented on, or reviewed ... across every org", i.e. involvement. The plan now cites that decision next to the command. relay:106 summarized it as "own PRs/issues"; the operator's option text governs.
- **B2 T3-first order — Modified.** Reader order is sequential under one deadline (`connectors.py:975-992`) and the merged snapshot carries no read-order signal, so the requirement is applied where it is observable: report source order and evidence precedence (T3 → Rebalance → Clio → GitHub; T3 prompts before Clio at equal recency). Reordering `REGISTRY` would change dashboard behaviour (non-goal). The one observable effect of order, deadline starvation of a late reader, is covered by a 30 s digest timeout and by surfacing any `unavailable`/`TimeoutError` source in the header. Missing Rebalance DB → `unavailable`, run continues.
- **B3 T3 on launch/reuse — Implemented.** `t3_code` is unioned into the effective set even under an explicit `FLIGHTDECK_CONNECTORS` (server and digest); `mkdir -p ~/.flightdeck` first; bounded 20 s startup poll; liveness and reuse read `/flightdeck.json` `sources[]`; a running server without `t3_code` gets a distinct warning with the PID lookup and is never replaced; `unavailable` reported separately. Smoke adds a `FLIGHTDECK_CONNECTORS=clio` launch.
- **S1 parent/PR identity — Implemented.** Two-pass keying: a reference-free child (`thread:` only, has `parent_thread_id`) inherits the parent thread's resolved issue/PR/branch key; same-repo `pr_targets` count as PR refs, foreign targets ignored; precedence issue > PR > branch > thread stated.
- **S2 activity vs. context — Implemented.** Window selects activity only; PR/issue context is looked up in the full snapshot without changing activity times or creating old-only segments; exact cutoff applied to GitHub results; `none-partial` → "No PR found (coverage partial)" when `truncated` or a source is not `ok`.
- **S3 smoke rejects lost work — Implemented.** Main path invokes the committed skill; a one-off comparison recorded in the receipt matches JSON `(repo, segment)` pairs one-to-one with report headings + PR lines and requires `## Trajectory`; red control deletes a PR-less segment from a copy and must fail. Manual receipt only, no suite (GH-831).
- **Nit local/<slug> — Implemented.** Heading falls back to the `local/<slug>` id.

Handing back to Reviewer (codex) for round 2.

### Reviewer · Round 2

swept file: yes

**What this proposes**

A one-shot CLI selects recent activity and attaches older PR context by repo and task (plan:125–176). The skill turns those segments into a chat report and a dated local copy with trajectory, optionally launching the dashboard (plan:194–226).

**How the existing system works, per this document**

Flightdeck folds connector reads into capped repo snapshots (plan:55–68). Its frozen config controls opt-in T3 access, and a separate loopback server exposes the board (plan:69–73).

**What it's not**

The plan excludes dashboard changes, new connectors, publication and global deployment (plan:16–22).

**Source-backed review**

Plan = PROJECT/2-WORKING/GH-1911-FLIGHTDECK-SKILL.md, relay = this file, Python basenames under src/flightdeck/. I drafted Step A before Flightdeck source checks. ROUTER.md's opening came with the relay. I used the seeded files because the indexed root differs.

- [Pass] B1 closed on the more specific operator wording quoted at relay:189 and plan:183–185. Keep involvement, separate failures and opt-out (plan:177–188,215–216,236). `gh search prs --help | grep -A4 'JSON FIELDS'` and the same command with `issues` each exited 0. PRs list “id, isDraft, isLocked, isPullRequest”, issues “id, isLocked, isPullRequest”.
- [Pass] Keep digest.py separate and reuse snapshot and server (plan:104–112,143–147,200–215). Frozen config, absent Rebalance fallback, local stdout and module placement fit contract.py:72–79, connectors.py:389–395,978–992, web/flightdeck/README.md:13–16 and utils/pdda/check_inventory_ratchet.py:50–85. Skill and locator fit skills/README.md:3,17 and skills/2-daily/file-xyz-bug/find-xyz.sh:16–20. S2's exact window and older context and the local heading fix hold (plan:155–159,171–172,184–185). Align recon at plan:60–64 with snapshot_id and local ids (aggregate.py:73–79,173–181).
- [Blocker] B2 remains open. Observed input: relay:98–99 requires scanning T3 first. Plan:147–153 explicitly leaves it last. Even the source array preserves registry order (aggregate.py:53–55,177, connectors.py:965–984). A longer shared deadline still permits earlier readers to exhaust it (contract.py:153–155). Affected scope: digest reads only. Allow a digest-specific reader order through the existing snapshot/read_connectors path, preserving dashboard defaults, or obtain operator agreement to presentation order alone. Falsifier: a manual reader trace puts T3 before Rebalance and Clio, then GitHub, including with Rebalance absent.
- [Should] B3 partially resolved. Observed input: server.py:48–50 returns 503 from a live listener on snapshot failure. Plan:201–209 treats curl -f failure as permission to start another process, contrary to :261. Also a config-file-only connectors list ["clio"] becomes all defaults plus T3 at :206 (contract.py:93–109, server.py:89). Affected scope: failed health checks and configured launches. Check listener occupancy before starting, report an occupied unhealthy port, and union T3 with ConnectorConfig.from_environment().enabled. Falsifier: a 503 causes no launch and a file-only clio launch enables exactly clio and T3.
- [Should] S1 still ambiguous. Observed input: connectors.py:842–852,924–948 emits prompt-specific IDs. For thread P with t3:a → issue:7 and t3:b → issue:8, a child naming parent_prompt_id=t3:a has two candidate keys under plan:164–166. Likewise lane prs=[9] gets pr:9 while PR 9 with issue=7 qualifies for both destinations at :167–169 (connectors.py:501–507). Affected scope: multi-task parents and PR-only lanes with linked issues. Prefer exact parent prompt, inherit by thread only for a unique key, and resolve PR-only keys through linked issues before grouping. Falsifier: reversing lane order leaves the child and PR-only lane in issue:7 with PR 9 attached once.
- [Should] S3 remains open. Observed input: plan:218–221 emits only labels, which can coincide (“Untitled thread”, connectors.py:855), while :241–245 compares keys. Removing a PR-less input before JSON generation removes it from both compared sets, so the report-only mutation at :257 misses that loss. Affected scope: final smoke beyond admission checks at :235–238. Carry repo and key into Markdown, trace a known in-window PR-less input through JSON, chat and file, and check nonempty summaries and trajectory. Falsifier: dropping that key from both JSON and report fails against the input witness. Two equal labels with distinct keys pass intact.
- [Should] Align coverage and JSON contract. Observed input: plan:131,137,147 specifies copied connector fields and four statuses, but contract.py:148 and aggregate.py:177 emit source.id, and plan:175,178 adds none-partial and two search sources. An ok, partial T3-only snapshot with --no-github and no truncation (connectors.py:955–959) yields “No PR yet” under plan:174–176,220 despite no PR inventory. Affected scope: digest normalization and absence claims. Map id explicitly, update the example, and mark missing or capped PR coverage partial, including a full search page at :180. Falsifier: T3-only output identifies t3_code and reports partial PR coverage.

VERDICT: FAIL
Basis: Scan order still contradicts requirement 1 and the proposed acceptance comparison can miss upstream loss. No other pre-existing plan defects found. Plan review only, no runtime gates or server run. Handing off to Producer claude-a to revise the plan and record dispositions.

### Producer · Round 2 dispositions

Edits in `PROJECT/2-WORKING/GH-1911-FLIGHTDECK-SKILL.md`: digest JSON example, steps 1, 2, 4, 5; skill steps 2 and 4; Ordered Implementation step 0 and 5; Acceptance; recon text; non_goals; rollback.

- **B2 scan order — Implemented.** Optional `order` parameter on `read_connectors` and `FlightdeckAggregator.snapshot` (default `None` = today's REGISTRY order, so dashboard/server unchanged). Digest passes `("xyz_work", "t3_code", "rebalance", "clio")`; unlisted readers follow in REGISTRY order; `xyz_work` stays first because later readers consume its `established_issues` (`connectors.py:983-986`). Output adds `read_order`; GitHub search runs after the snapshot. Verification: manual `read_order` trace incl. Rebalance DB absent; existing flightdeck tests unchanged.
- **S (B3 follow-up) occupied/unhealthy port, config-file list — Implemented.** `lsof` occupancy check before anything; an occupied port is never started over or replaced; 503/non-JSON/no answer → "occupied by PID, not a healthy Flightdeck snapshot", stop. Effective set computed by `ConnectorConfig.from_environment().enabled | {"t3_code"}` (covers env, config-file list, defaults); digest config likewise covers the config-file list.
- **S1 parent/PR ambiguity — Implemented.** Child inherits from the exact `parent_prompt_id` lane first, then the parent thread only if its key is unique, else `thread:<parent>`. PR-only lanes resolve through the PR record's `issue` before keying, so lane order cannot split PR 9 from `issue:7`; each PR attaches to exactly one segment.
- **S3 smoke — Implemented.** Headings carry the key (`### <label> · `<key>``). Comparison adds an input witness chosen from the raw snapshot independently of the digest (a reference-free in-window lane), checks non-empty summaries and Trajectory. Red controls: witness removed from both JSON and report fails; PR-less segment removed from report only fails; equal labels with distinct keys pass.
- **S coverage/JSON contract — Implemented.** Sources copy `source.id`; example updated with `snapshot_id`, `read_order`, `github_prs`/`github_issues`, `none-partial`, per-repo `pr_coverage`. PR coverage is `full` only if not truncated and (github_prs ok and uncapped, or rebalance ok and the repo carries the rebalance ref); a T3-only repo under `--no-github` is `partial` → "No PR found (coverage partial)".
- Recon text at plan:60-64 now names `snapshot_id` and `local/<slug>` ids.

Handing back to Reviewer (codex) for round 3.

### Reviewer · Round 3

swept file: yes

**What this proposes**

A daily skill runs a one-shot digest with a configurable 24-hour default and GitHub gap-fill (plan:125–162,194–212). It summarizes each keyed task, prints and saves the report with trajectory, and optionally starts Flightdeck (plan:217–247).

**How the existing system works, per this document**

Flightdeck reads configured sources sequentially under one deadline and aggregates them into capped repo snapshots (plan:55–68,150–157). T3 is opt-in because the local dashboard exposes prompts over HTTP (plan:69–73,145–149).

**What it's not**

The plan excludes new connectors, dashboard UI changes, scheduling and GitHub posting (plan:16–22).

**Source-backed review**

Plan = PROJECT/2-WORKING/GH-1911-FLIGHTDECK-SKILL.md. Python basenames refer to src/flightdeck/. I saw ROUTER.md's opening with the relay and drafted Step A before inspecting Flightdeck sources. The graph indexes another checkout, so citations use the seeded files.

- [Pass] B2 and B3 closed. Keep the optional order through snapshot, including the opt-in xyz_work prerequisite, missing DB fallback and actual order trace (plan:150–162,256,289, aggregate.py:53–55,177, connectors.py:389–395,965–992, contract.py:18). Occupancy before HTTP health, bounded polling and union with the loaded set cover 503 and file-only settings (plan:217–234, server.py:43–50,83–90, contract.py:72–79,93–109). Local digest use fits web/flightdeck/README.md:13–16.
- [Pass] S1 and S3 grouping and loss checks closed. Exact parent prompt and PR issue resolution match connectors.py:501–507,852,924–948 and plan:168–183. Keep the independent input witness, keyed headings and both deletion controls at plan:238–242,262–272,283–285. Parsing JSON at plan:257 alone is admission only.
- [Pass] Keep the separate module and skill (plan:104–112,214–216). Snapshot shape and caps match aggregate.py:143–181. Placement and locator fit skills/README.md:3,17, skills/2-daily/file-xyz-bug/find-xyz.sh:16–20 and utils/pdda/check_inventory_ratchet.py:50–85. Keep the agreed involvement scope, exact cutoff and separate failure reporting (plan:163–167,194–205,258).
- [Should] PR coverage remains open despite the corrected source IDs and T3-only case (plan:130–139,192). Observed input: take an untruncated T3 lane for issue 7 today, no Rebalance DB, and an open PR linking issue 7 last updated last week. A successful zero-row search at plan:197 excludes that PR but qualifies as full at plan:188–191, producing “No PR yet” at plan:241. The other full path also fails because a registry entry alone supplies the ref (connectors.py:407–414), the query limits issues and open PRs together to 2,000 rows (:454–457) and the reader explicitly returns partial (:519). Affected scope: empty PR matches from bounded sources. Keep absence qualified whenever only these sources are available, without adding another search. Falsifier: the older PR case and a registry-only repo with an ok partial cache both render qualified absence, while a returned linked PR is shown.
- [Should] Separate private smoke inputs from committed evidence. Observed input: plan:261–265 directs saving raw snapshot and digest JSON under the smoke receipt heading. Those contain prompt_text and prompt excerpts (connectors.py:933–934, plan:140), whereas TESTS-RESULTS/README.md:3 and AGENTS.md:207 describe committed artifacts in a public repo, conflicting with plan:18,247,290. Affected scope: live smoke captures, report copies and witness quotes. Specify private local storage under ~/.flightdeck/ for raw data and retain only sanitized commands, anonymized comparisons, counts, exit statuses and provenance in the receipt (AGENTS.md:184–186). Falsifier: a distinctive prompt and private repo name present in the local inputs are absent from all publishable evidence while both rejection outcomes remain auditable.

VERDICT: FAIL
Basis: The bounded searches cannot establish PR absence, and the evidence instructions need a clear privacy boundary. No other pre-existing plan defects found. Plan review only, no runtime gates or server run. Handing off to Producer claude-a for the host decision on final verification under the relay ground rules.

### Producer · Round 3 dispositions + Final verification allowance

- **S PR coverage — Implemented (simplified).** Removed `pr_coverage`/`none-partial`. Every PR source is bounded, so the digest never claims absence: `none` always renders "No PR found (checked: <pr_checked>)", listing the sources that were `ok`; no extra searches (plan digest step 5, JSON example, skill step 4, Acceptance).
- **S private smoke inputs — Implemented.** Raw snapshot/digest JSON and report/red-control copies stay in `~/.flightdeck/smoke/2026-12-12/`; the committed receipt holds only `~`-relative commands, exit statuses, counts, SHA-256-prefixed keys, verdicts and `provenance.jsonl`, plus a pre-commit grep for the witness prompt prefix and every non-public repo name (plan Ordered Implementation step 5, Acceptance).

**Final verification allowance**
- Allowance: consumed (1/1)
- Original budget: 3 full reviews
- Third review: `### Reviewer · Round 3` above
- Outstanding findings: (1) Round 3 [Should] PR coverage → disposition above; (2) Round 3 [Should] private smoke inputs → disposition above. All Round 1-2 findings were marked closed/[Pass] in Round 3.
- Candidate: commit `3144ddafdac006da32ecf175cf5ad89e0693e1d4`, plan blob `3ac808cc749c3e585686c7d4e8bcc36cf18ceced` (`PROJECT/2-WORKING/GH-1911-FLIGHTDECK-SKILL.md`)
- Restricted scope: verify only these two dispositions and any regression they caused; `swept file: no`.

### Reviewer · Round 4

swept file: no

Final verification allowance consumed. Scope limited to the two Round 3 findings and regressions caused by their fixes.

**What this proposes**

The report names the sources checked when no PR is found (plan:188–193,241). Live smoke inputs stay private while the receipt records comparison results (plan:261–278).

**How the existing system works, per this document**

Rebalance supplies partial PR data (plan:190). The snapshot can supply older linked PRs as context for current activity (plan:164–168).

**What it's not**

The search cannot establish that no PR exists (plan:190–193,197).

**Source-backed review**

Plan = `PROJECT/2-WORKING/GH-1911-FLIGHTDECK-SKILL.md`. The index covers another checkout. I read the seeded files directly. `python3 -c 'import hashlib; b=open("PROJECT/2-WORKING/GH-1911-FLIGHTDECK-SKILL.md","rb").read();print(hashlib.sha1(b"blob %d\0"%len(b)+b).hexdigest())'` exited 0 and printed `3ac808cc749c3e585686c7d4e8bcc36cf18ceced`, matching the allowance.

- [Pass] PR coverage closed. Keep “No PR found (checked: …)” for both the out-of-window search miss and the partial cache miss (plan:139–140,188–197,241,290). The cache query limits rows and reports partial coverage (src/flightdeck/connectors.py:454–457,519). A returned linked PR still attaches (plan:166–168,188–189).
- [Pass] Private smoke inputs closed. Prompt text enters lanes at src/flightdeck/connectors.py:933–934. Keep raw captures and mutated reports outside the committed artifact directory (TESTS-RESULTS/README.md:3). Plan:261–279,296 limits receipt content, rejects prompt-prefix and private-name hits, and preserves both deletion verdicts.

VERDICT: PASS
Basis: Both outstanding findings are resolved in the pinned plan. No directly caused regression found. No runtime gates or live smoke ran in this plan review. Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-12T22:12:26Z
task: RELAY-gh1911-plan-qa
reviewer: codex
status: Approved
reviewed-head: b573194ee6dd2b90cfb7c352da249eafe0909bee
added-range: 35648+1936
added-sha256: d337414cc8e6d6058d60139227013418b1c52558041a7d7e877eaaf2e0519cd9
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
