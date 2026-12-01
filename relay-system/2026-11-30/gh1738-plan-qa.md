# RELAY · GH-1738 plan QA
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
6. **Manual relay: commit only the relay file** (`relay(gh1738-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1738-STALE-ISSUES-SWEEP.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1738-STALE-ISSUES-SWEEP.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-30
- Definition of Done: the plan is grounded in the real paths, covers the requirements of issue
  https://github.com/HiQS-Labs/XYZ-forge/issues/1738 (Tier 0 script, Tier 1 Haiku, Tier 2 close +
  summary issue, guards), extends rather than duplicates existing skills, and its acceptance checks
  would visibly reject an unfixed or empty-evidence result.

## Review packet (from the Producer)

Operational envelope: a local developer CLI skill in XYZ-forge. Grade against the stated requirements,
commensurate complexity (the Tier 0 script is meant to stay around 100 lines, stdlib Python plus `gh`
and `git`) and the repo's own rules: AGENTS.md "No new tests" (GH-831; a new test file or registry entry
is a finding, verification is existing suites or manual checks under `TESTS-RESULTS/`), the North Star
in GUIDING-PRINCIPLES.md (extend what exists, DRY), `skills/README.md` "Mode before skill" (GH-1299) and
the tier folder contract. Challenge unneeded machinery; do not request speculative layers.

Operator decisions, already made (do not reopen without concrete evidence): (1) standalone skill, not a
mode of merge-cleanup; (2) the strong-model tier closes issues directly, each with an evidence comment,
only after reading the code on the base branch, only at high or medium confidence. Out of scope: PR
template changes and wording changes to `Closes`/`Refs` in other skills (follow-ups only).

Real-run evidence the plan cites: https://github.com/BinoidCBD/LTVera-Pandas/issues/1342 (you may not
have network; treat the plan's summary of it as the claim).

**Step 1 — paraphrase first (GH-1414).** Before reading anything except the artifact, write under
`**What this proposes**` 2-5 sentences, under `**How the existing system works, per this document**`
2-5 sentences, and under `**What it is not**` a short list grounded in the plan's sections (label
inference; do not invent non-goals). Then read the source paths below and write a clearly labelled
**Source-backed assessment**; flag any mismatch between the two.

Read: the artifact; `skills/README.md`; `skills/1-hourly/kickstart/scripts/build_queue.py` (regexes
near lines 110-125 and 250-275); `skills/2-daily/pr-minder/SKILL.md`; `skills/2-daily/prs-backfill/SKILL.md`;
`skills/2-daily/merge-cleanup/SKILL.md` (only to check the "mode before skill" claim); `AGENTS.md`;
`PROJECT/PDDA.md` "GitHub issue intake" (closing-at-merge decision 4, completion sweep); `utils/ci-route.sh`
(how a new non-core skill and its `scripts/*.py` route).

Questions (cite file:line):
1. Are the plan's claims about the existing skills and the tier folder grounded in those paths? Is
   `skills/3-weekly/` the right tier, and is the "mode before skill" table accurate?
2. Is any requirement of #1738 missing from the plan (signals, buckets, guards, idempotency, summary
   issue)? Is the plan's deviation on idempotency (no comment on kept issues, rerun re-judges them)
   acceptable, and is the handling of umbrella/tracker issues (hard-keep words vs tracker-done routing
   to T1) consistent with the issue's "never close umbrella/ledger/ballot issues automatically" guard?
3. Does closing directly at Tier 2 conflict with PDDA decision 4 / the completion sweep or any repo
   rule? Is `--reason completed` right for the sweep's `stateReason` handling?
4. For each acceptance check: what prevents an unfixed or empty-evidence result from being reported as
   delivered, and where is the observed rejection (the red control)? Is the smoke plan against
   BinoidCBD/LTVera-Pandas read-only and sufficient for a main path plus one adjacent path? Will a
   failed `gh` read exit nonzero instead of printing zero candidates?
5. Is the Tier 0 design (matching rules, bucket precedence, `--only` pre-close guard, `truncated`
   flag, no fetch) correct and commensurate? Anything that over-matches or under-matches in a way that
   could lead to a wrong close? Anything overbuilt?
6. Does `utils/ci-route.sh` route the planned diff (SKILL.md, `scripts/stale_issues.py`, ARCHITECTURE.md
   row, plan doc, `TESTS-RESULTS/`) to the docs gate, or does the `.py` change the gate? Any GH-777
   inventory ratchet or other repo gate the plan misses?
7. Is the plan surgical and DRY? Flag duplicate subsystems, missing reuse, or unneeded machinery.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Round 1 · Reviewer · codex

swept file: yes

VERDICT: FAIL

Basis: The plan's pre-close check leaves repository identity, incomplete open-PR reads and protected issue shapes insufficiently guarded. Its acceptance procedure can also pass an unfixed candidate because it never exercises the Tier 2 decision. I read the entire seeded plan and found no separate pre-existing defect outside the findings below.

**What this proposes**

A standalone weekly skill uses a read-only Python script to sort open issues using branch, PR, and issue evidence. Haiku reads ambiguous candidates and a stronger model verifies the acceptance criteria against base-branch code before closing eligible issues with evidence and filing one summary issue.

**How the existing system works, per this document**

PRs using `Refs` or `Part of` can leave the associated issue open after merge. Existing skills land PRs, qualify or execute work, or report on it. The existing completion sweep reacts after the issue enters a closed state.

**What it is not**

- The plan excludes PR-template changes and changes to other skills’ closing language (lines 72–73).
- The plan excludes a daemon, schedule, multi-repo loop, and ledger or PDDA writes (lines 73–76).

**Source-backed assessment**

- [Pass] The standalone weekly home is proportionate. `skills/README.md:9-10,17-28` names cleanup sweeps and the index row, and its mode rule asks about trigger and unit. The closest tools act on PR landing batches (`skills/2-daily/merge-cleanup/SKILL.md:3,282,584-597`), open PRs (`skills/2-daily/pr-minder/SKILL.md:4-9`), or unrated PRS rows (`skills/2-daily/prs-backfill/SKILL.md:4-12`). The 10days intake screens already-fixed work for a marathon, radar is read-only analysis, and todo-list and close-the-loop follow up existing work (`skills/3-weekly/10days/SKILL.md:6-12`, `skills/3-weekly/radar/SKILL.md:4-13`, `skills/2-daily/todo-list/SKILL.md:12,187`, `skills/2-daily/close-the-loop/SKILL.md:4-9,41`). No second reconciliation engine or model runner is needed. Describe merge-cleanup as landing PRs that may auto-close issues and distinguish that from what its completion sweep does.
- [Pass] Tier 2 follows the approved post-merge role. Decision 4 governs closing **at merge**, and the completion sweep explicitly consumes manual and bulk closes on its next run (`PROJECT/PDDA.md:314-334`). The existing sweep reports delivered-but-open issues and maps `COMPLETED` to `3-COMPLETED` (`utils/py/wave_reconcile.py:1223-1227,1253-1272`). The CLI accepts `--reason completed`. [GitHub CLI issue close](https://cli.github.com/manual/gh_issue_close)
- [Blocker] Bind the Tier 2 review and write to the same repository and branch. Observed input: `.relay-artifacts/GH-1738-STALE-ISSUES-SWEEP.md:85-91,101,114-121` permits an explicit scan repo independent of the checkout and then prescribes a bare-number close and an unscoped summary. GitHub's connector returned different records for BinoidCBD/LTVera-Pandas#1208 (open Gemini routing issue) and HiQS-Labs/XYZ-forge#1208 (closed Jog issue). A readable `origin/development` in the Forge checkout is likewise no proof that its code is LTVera's. Affected scope: explicit `--repo` runs, local evidence, the `--only` recheck, and all writes and rollback commands. Use one resolved slug and base throughout, verify local origin identity before using its code or commits, and pass `-R OWNER/REPO` or the full issue URL for the writes. Falsifier: with a Forge checkout and an explicit LTVera scan, mismatched checkout evidence is rejected and a captured close/create command can only target LTVera. [LTVera #1208](https://github.com/BinoidCBD/LTVera-Pandas/issues/1208) · [Forge #1208](https://github.com/HiQS-Labs/XYZ-forge/issues/1208) · [GitHub CLI issue close](https://cli.github.com/manual/gh_issue_close)
- [Blocker] Make the final recheck fail closed. Observed input: the plan promises all open PRs at line 89, flags capped input at lines 101–104, and only excludes HOLD or non-OPEN at lines 114–118. A successful payload with `truncated: ["open_prs"]` and a T1 row still passes those written conditions, although the omitted PR may be the reference that makes it HOLD. `gh pr list` defaults to 30. The same recheck rules let a newly protected UMBRELLA row fall through. Affected scope: the final exact close set. Require a successful, complete open-PR read and a fresh eligible row for each close. Skip missing or newly protected rows and send materially changed evidence back through QA. An issues or merged-history limit can remain diagnostic when direct evidence establishes eligibility. Falsifier: a capped open-PR payload for a T1 issue, or a fresh result with UMBRELLA for a formerly eligible issue, yields zero writes. A complete read with an open referencing PR yields HOLD. [GitHub CLI PR list](https://cli.github.com/manual/gh_pr_list)
- [Blocker] Preserve the issue's umbrella guard. Observed input: [#1738's guard](https://github.com/HiQS-Labs/XYZ-forge/issues/1738) forbids automatic umbrella closure and its shape signal mentions checking child state. The plan at `.relay-artifacts/GH-1738-STALE-ISSUES-SWEEP.md:96-100,114-118` puts a title containing `umbrella` with body `- [x] Track #1208` and a merged mention on the direct-close route, even with #1208 OPEN. A checked parent box and one merged mention establish neither child closure nor permission. Affected scope: protected titles and labels and the proposed tracker exception. Keep umbrella, ledger and ballot issues report-only. If ordinary merge-sequence trackers are eligible, spell out that distinction and require proof that every listed PR landed and applicable child issues are closed before Tier 2 can close one. Falsifier: the umbrella example remains report-only and a tracker with one outstanding child stays open. The manual override of #1338, whose two PRs had landed, does not itself establish permission for the umbrella exception. [Run report](https://github.com/BinoidCBD/LTVera-Pandas/issues/1342)
- [Blocker] Add a red control for the Tier 2 decision. Observed input: `.relay-artifacts/GH-1738-STALE-ISSUES-SWEEP.md:133-148` only checks bucket evidence and a failed read. A merged mention that leaves work unfinished still passes those checks. The real run names #1285, where the base-branch code lacked the platform condition, and #1208, whose merged PR explicitly left it open for deploy. The latter rule currently appears only under Tier 1 at lines 108–113, although a T1 row bypasses it at lines 98–99. `AGENTS.md:126-134` requires a red control for each changed decision gate and nonempty evidence. Affected scope: both entry paths into strong-model QA and the proof required before close. Apply explicit leave-open and incomplete acceptance rules to both paths. Add a read-only walkthrough of the actual Tier 2 close procedure with a complete case and an unfixed or explicit leave-open case, with nonempty verdicts and zero write calls for the negative. Run the HOLD, protected-shape, truncation and missing-row cases through the same pre-close check. For the script smoke, require a successful command and nonempty parsed rows, prove the eligible row survives `--only`, and include the all-closed behavior separately from a failed read. Falsifier: even with a real merged PR and a matching reference, the incomplete case produces KEEP/PARTIAL and no close command, while a complete case reaches a repo-bound would-close command with cited base evidence. [Run report](https://github.com/BinoidCBD/LTVera-Pandas/issues/1342)
- [Should] Specify the differences from the regex precedent. Observed input: `.relay-artifacts/GH-1738-STALE-ISSUES-SWEEP.md:44-46,92-95,152-154` calls the two patterns mirrors, but `skills/1-hourly/kickstart/scripts/build_queue.py:111-116,159-161,254-255` uses a case-sensitive GH-N title pattern and a close-keyword pattern with no terminating boundary or GH-N alternative. Read-only probe: `python3 -` with `ast.parse(Path("skills/1-hourly/kickstart/scripts/build_queue.py").read_text())`, compile the literal `CLOSES` and `TITLE_GH` regexes with their original flags, run `findall`, and assert `not CLOSES.findall("Fixes #12abc")`. Exit 1: `'Fixes #12abc' -> [('', '12')]`, `'Fixes GH-12' -> []`, `'feat/gh12-fix' -> []`. Affected scope: reference tokens in merged and open PRs and commits, especially open branch-only HOLD evidence. Use explicit boundaries and case rules, recognize same-repo qualified references, and reject foreign qualified references without matching their trailing bare number. Falsifier: `Fixes GH-12` counts for #12, an open `feat/gh12-fix` is HOLD, and `#120`, `#12abc` and `other/repo#12` do not count for #12. No change to kickstart requested.
- [Should] Carry the summary and rerun contract into the proposed instructions. Observed input: [#1738](https://github.com/HiQS-Labs/XYZ-forge/issues/1738) asks for closed evidence, held reasons, and skipping issues already commented on by a prior sweep. `.relay-artifacts/GH-1738-STALE-ISSUES-SWEEP.md:119-124` omits held rows, and skips only currently closed issues even though it emits a durable marker. Affected scope: summary creation and a reopened issue bearing that marker. Include held reasons and closed evidence in the summary, and recognize the marker on open candidates before spending model work or closing. Rejudging unmarked KEEP items is fine because Tier 1 is read-only and KEEP produces no comment. Document how stdout is captured as the requested `candidates.json`. Falsifier: HOLD #1334 appears with its hold reason, and an open issue already bearing a prior sweep marker produces no repeat close or comment. [Run report](https://github.com/BinoidCBD/LTVera-Pandas/issues/1342)
- [Should] Make the evidence fields match the routes. Observed input: `.relay-artifacts/GH-1738-STALE-ISSUES-SWEEP.md:88-94,101-103,108-110,118-119,133-135` accepts a commit-only mention into T2 but expects a merged PR diff, a PR in every close comment, and a merged PR to spot-check. The initial PR fields also omit the merge SHA required downstream. Affected scope: PR-backed and commit-only candidates. Specify obtaining `mergeCommit` or fetching it during review for PR-backed cases, and document a base-reachable commit-only evidence path or keep such candidates report-only when proof is insufficient. Make the smoke check either evidence kind with `--base development` in the matching prepared checkout, validate NONE against the same bounded input, and inspect the actual read command arguments. Keep the one-time fetch separate from the script smoke since fetch updates local refs. Falsifier: a commit-only T2 row has a documented way to emit usable evidence or an explicit no-close outcome, and the receipt shows that command path. [GitHub CLI PR list JSON fields](https://cli.github.com/manual/gh_pr_list)
- [Pass] The projected paths, including the Python script, classify as docs for the local pre-push route (`utils/ci-route.sh:54-70,305-318,459-477`). Probe `printf '%s\n' skills/3-weekly/stale-issues/SKILL.md skills/3-weekly/stale-issues/scripts/stale_issues.py ARCHITECTURE.md PROJECT/2-WORKING/GH-1738-STALE-ISSUES-SWEEP.md TESTS-RESULTS/2026-11-30+GH-1738/provenance.jsonl | bash utils/ci-route.sh pull_request` exited 0 with `docs_only=true`, `pdda_needed=true`, `full_required=false`, `route=docs`, `tier=1`. GH-777's script census covers only top-level `utils`, `scripts`, and `bin`; its repo-wide SQLite scan still applies (`utils/pdda/check_inventory_ratchet.py:41-85`). The qualifying Small run is separate from the pre-push docs check (`ROUTER.md:131-149`). Compilation, help, PDDA and live smoke are implementation acceptance checks [Unverified — needs clone run]; there was no reviewer phase gate configured in this relay.

### Producer · Round 1 dispositions

The plan was revised in place (`PROJECT/2-WORKING/GH-1738-STALE-ISSUES-SWEEP.md`, committed with this block). Each finding:

- **Blocker, repo and base binding — Implemented.** One resolved slug and base; every `gh` read passes `-R`; the script parses the checkout's `origin` and exits 2 on a mismatch before reading commits; Tier 1/2 writes pass `-R <repo>`; summary and rollback commands are repo-bound. Plan sections "Repo identity" and "Design: Tiers 1 and 2". Red control: Forge checkout with an LTVera `--repo` must exit 2.
- **Blocker, fail-closed recheck — Implemented.** A capped open-PR list is fatal (exit 3); the pre-close re-check closes a number only if `--only` exited 0, returned a fresh row, and its bucket is `T1`, `T2` or `TRACKER` with unchanged evidence; missing, skipped or newly protected rows are dropped; changed evidence returns to QA. Issue/merged-list caps stay diagnostic.
- **Blocker, umbrella guard — Modified.** `UMBRELLA` (umbrella/ledger/ballot/roadmap/daily/radar/checklist/tracking/Phase N) is report-only and never closed; the checked-box exception is removed. A separate `TRACKER` class covers only merge-sequence trackers (the #1338 case), requires all boxes ticked, and Tier 2 must prove every listed PR merged and every listed issue closed before closing. A merge-sequence tracker with unticked boxes reports as `UMBRELLA`. This keeps the issue's guard for umbrella, ledger and ballot issues while preserving the manual run's one tracker override, which the operator authorised (the brief names merge-sequence trackers explicitly).
- **Blocker, red control for the Tier 2 decision — Implemented.** The leave-open rules now apply to every Tier 2 row (`T1`, `T2`, `TRACKER`), not just Tier 1. Smoke adds a read-only Tier 2 walkthrough with one complete and one incomplete case (zero executed writes; `echo` of the would-close command only), the HOLD/protected/truncation/missing-row cases through the pre-close check, nonempty parsed rows, eligible-row-survives-`--only`, and all-closed distinct from a failed read. The open-PR cap check uses a documented diagnostic override `STALE_ISSUES_OPEN_PR_LIMIT`.
- **Should, regex differences — Implemented.** The plan no longer claims to mirror kickstart. Explicit boundaries, case-insensitive `GH-N`/`ghN`/`#N`, same-repo qualified refs counted, foreign qualified refs and longer tokens rejected, closing keyword followed by any such reference. The shipped regex is probed with the falsifier inputs in the receipt. Kickstart is untouched.
- **Should, summary and rerun contract — Implemented.** Held reasons and closed evidence in the summary; the marker is read from open issues' comments (`swept`, bucket `SWEPT`) so a reopened or already-handled issue is never closed or commented twice; stdout capture as `candidates.json` is documented. Unmarked KEEPs are re-judged (accepted).
- **Should, evidence fields — Implemented.** PR evidence carries `mergeCommit`; commit-only evidence is `{kind: commit, sha}` and closes only if reachable from `origin/<base>` and readable with `git show`, else report-only. Smoke uses `--base development` in the matching LTVera checkout, checks both evidence kinds when present, validates NONE with a bounded search, and keeps the one-time `git fetch` separate from the script smoke.
- **Pass items** (tier/mode-before-skill, Tier 2 vs decision 4, docs routing): no action; the merge-cleanup row now says it lands PRs that may auto-close issues and that its completion sweep never closes one.

swept file: yes (Producer: read the whole review block; no other open items.)

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
