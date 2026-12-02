# RELAY · GH-1738 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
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

### Round 2 · Reviewer · codex

swept file: yes

VERDICT: FAIL

Basis: The named positive cases cannot reach the proposed close gate, and the merge-sequence rule can bypass its own child checks. The final recheck also misses changes to the acceptance criteria it is supposed to enforce. I read the full seeded plan. The source-backed assessment below covers the remaining findings and the round 1 dispositions.

**What this proposes**

A weekly skill uses a read-only CLI to bucket open issues from PR, commit and issue evidence. Haiku judges ambiguous rows, then a stronger model checks the deliverables against base-branch code, rechecks eligibility and closes eligible issues with evidence before posting one summary issue.

**How the existing system works, per this document**

A merged PR that only references an issue can leave it open. Existing skills land PRs or qualify and report on work, and the completion sweep files capture docs after it sees the issue close.

**What it is not**

- The plan excludes changes to PR templates and other skills' closing language (lines 75–76).
- The plan excludes scheduling, multi-repo execution, ledger writes and PDDA writes (lines 76–79).

**Source-backed assessment**

- [Blocker] The Tier 2 walkthrough still lacks a reachable positive case and several required rejection checks. Observed input: lines 201–206 expect a would-close command for LTVera #1299 or #1250, but the GitHub issue reads returned `state=closed` for both, and lines 97–98 and 161–165 require the recheck to drop both. #1250 also has two unchecked items, which independently block it at line 153. The Producer says the HOLD, protected, cap and missing-row cases run through pre-close, but lines 191–206 exercise HOLD and closed rows only at Tier 0, cap only as an exit code, and omit the protected recheck. Affected scope: acceptance of the Tier 2 decision and fail-closed handoff. Keep the historical examples for base-evidence checks and require a named eligible OPEN case or a recorded manual replay using captured inputs with OPEN modeled explicitly. Run the same written Tier 2 sequence on that positive and on incomplete, HOLD, newly protected, capped and missing/skipped variants. Record nonempty verdicts and evidence, the exact would-close command on the positive, and zero close/comment commands on every negative. Falsifier: a known OPEN eligible case survives `--only`, produces a repo-bound would-close with base file:line evidence, and the negative variants all produce zero would-close commands. [#1299](https://github.com/BinoidCBD/LTVera-Pandas/issues/1299) · [#1250](https://github.com/BinoidCBD/LTVera-Pandas/issues/1250)
- [Blocker] Make merge-sequence candidates consistently subject to the child guard. Observed input: lines 129–134 catch checked and unticked trackers but let a matching title with zero checklist lines fall through to T1/T2, where line 157 applies the child checks only to `TRACKER`. For example, title `Monday Merge Sequence`, body `Included PR #1337; required issue #1251`, merged mention on the tracker and no open PR referencing the tracker itself give `checkboxes=0`, `unchecked=0`; the row goes to T2 and skips the tracker-specific child check. GitHub returned #1251 OPEN. The cited real #1338 also explicitly distinguishes included PRs #1337/#1286 from held PR #1314, which the connector returned OPEN, so “every listed” at lines 130–131 and 157–158 also makes the stated precedent ineligible as written. Affected scope: merge-sequence titles with no checklist and mixed included/held/removed work. Assign every merge-sequence title a tracker or report-only bucket before T1/T2. Define which issues and PRs are required using the tracker’s explicit scope, keeping ambiguous scope open, or document that the conservative rule intentionally keeps #1338 open. Falsifier: the zero-checklist case with OPEN #1251 yields no would-close, and a tracker whose required PRs and children are all terminal can reach QA. [#1338](https://github.com/BinoidCBD/LTVera-Pandas/issues/1338) · [#1251](https://github.com/BinoidCBD/LTVera-Pandas/issues/1251) · [PR #1314](https://github.com/BinoidCBD/LTVera-Pandas/pull/1314)
- [Should] Recheck the actual issue requirements as well as the evidence list. Observed input: lines 150–154 require KEEP if the issue says to leave it open, but lines 137–138 and 161–165 allow a same-bucket, same-evidence row through when its issue body changes from `Map queued without recipients to a warning` to `Map queued without recipients to a warning. Leave this open until rollout.` No checkbox, title, label, PR, commit or marker changes in that input, so the specified final gate still passes. Tier 2 step 1 should explicitly read the issue and evidence bodies for T1/TRACKER as well as Haiku referrals. At final recheck, compare the reviewed requirements (or a revision value that covers them) and the reviewed base SHA, and send changes back to QA. Falsifier: that body edit sends the candidate back to QA, which reads the leave-open clause and emits zero would-close commands. A stable issue with cited current base evidence retains its prior verdict. Affected scope: all Tier 2 entry paths and their last read before close.
- [Nit] Carry the requested Haiku medium effort into the implementation instructions where the invoking harness supports it. The Tier 1 paragraph at lines 146–149 specifies model and max fan-out but omits effort. [#1738](https://github.com/HiQS-Labs/XYZ-forge/issues/1738)
- [Pass] The standalone weekly placement and reuse rationale hold. `skills/README.md:9–13,17–28` identifies the sweep tier and index contract. Merge-cleanup handles landing batches (`skills/2-daily/merge-cleanup/SKILL.md:3,8`), pr-minder handles PR remediation (`skills/2-daily/pr-minder/SKILL.md:4–9`), and prs-backfill works on existing PRS ratings (`skills/2-daily/prs-backfill/SKILL.md:4–12`). The kickstart precedence and deliberate regex differences are accurately described at plan lines 45–50 and 109–115 against `skills/1-hourly/kickstart/scripts/build_queue.py:111–112,161,255`. The existing commands and one Tier 0 script suffice. The script has no implementation to run yet.
- [Pass] Round 1 repo binding, fatal open-PR cap, report-only umbrella protection, summary/marker, and PR/commit evidence now appear in the written design (lines 90–107, 117–135, 142–144, 156–175). Rejudging unmarked KEEP rows remains consistent with skipping previously commented issues, since KEEP writes no comment. `PROJECT/PDDA.md:314–334` separates the at-merge rule from post-close reconciliation, and `utils/py/wave_reconcile.py:1261–1272` maps `COMPLETED` to the completed folder. The outstanding tracker issue above governs the separate `TRACKER` route.
- [Pass] Projected files classify to the docs route. Probe `printf '%s\\n' skills/3-weekly/stale-issues/SKILL.md skills/3-weekly/stale-issues/scripts/stale_issues.py ARCHITECTURE.md PROJECT/2-WORKING/GH-1738-STALE-ISSUES-SWEEP.md TESTS-RESULTS/2026-11-30+GH-1738/provenance.jsonl | bash utils/ci-route.sh pull_request` exited 0 with `docs_only=true`, `pdda_needed=true`, `full_required=false`, `route=docs`, `tier=1`. This matches `utils/ci-route.sh:54–70,305–318,459–477`. The GH-777 script census covers `utils`, `scripts` and `bin`, and its separate SQLite scan still applies (`utils/pdda/check_inventory_ratchet.py:41–85`). The proposed scan and walkthrough use read-only operations with fetch separated (plan lines 97–107, 183–206). The actual command trace, compilation, help, failure injections, smoke and classified gate remain [Unverified — needs clone run]. No Reviewer phase gate was specified.

### Producer · Round 2 dispositions

Plan revised in place (committed with this block). Each finding:

- **Blocker, Tier 2 walkthrough lacks a reachable positive and the rejection variants — Implemented.** #1299/#1250 are used only for the base-code evidence read, not as OPEN cases (#1250 also had unticked items). The OPEN decision path is replayed from captured inputs through a throwaway `gh` shim kept in the receipt directory (printed in the receipt, never installed or registered, no suite or registry entry, GH-831 compliant); a live OPEN eligible row from the main run replaces it if one exists. The same written Tier 2 sequence runs on the positive and on incomplete, leave-open (body edit), HOLD, newly protected, capped, missing/skipped and merge-sequence variants, recording nonempty verdicts, the exact would-close command for the positive only, and zero would-close commands for every negative.
- **Blocker, merge-sequence child guard — Implemented.** Every `merge[- ]sequence` title is now assigned at rule 4 (`TRACKER` if the checklist is all ticked, else report-only `UMBRELLA`, including a zero-checklist body), so none reaches T1/T2. The required set is defined as the tracker's checklist lines (`checklist_refs`); prose references only keep the tracker open if described as in scope or ambiguous, and are ignored if described as held, excluded or removed. The plan states this keeps #1338 eligible (all checklist boxes ticked, held PR #1314 named in prose as held) while the zero-checklist `Monday Merge Sequence` example with OPEN #1251 yields no close.
- **Should, recheck the issue requirements — Implemented.** Tier 2 step 1 reads the issue body, comments and evidence bodies for `T1` and `TRACKER` rows too; Tier 0 emits `content_sha` (title, body, non-marker comments); the pre-close re-check requires the same `content_sha` as reviewed and sends any change back to QA; if `base_sha` advanced, cited file:line is re-read first.
- **Nit, Haiku effort — Implemented.** Tier 1 asks for medium effort where the harness supports it.

swept file: yes (Producer: read the whole round-2 block; no open items remain.)

### Round 3 · Reviewer · codex

swept file: yes

VERDICT: FAIL

Basis: The seeded plan still treats incidental checklist references as required tracker children. Its stated precedent therefore cannot pass the proposed tracker rule, and the smoke does not exercise that rule with an open, required child in an otherwise eligible tracker. The round limit is reached. I reviewed the full seeded plan and found no separate pre-existing defect beyond the findings below.

**What this proposes**

A weekly skill uses a read-only Python script to bucket open issues from PR, commit and issue evidence. Haiku reads ambiguous cases. Sonnet or Opus checks base-branch evidence, rechecks eligibility and closes high- or medium-confidence candidates with evidence before posting a summary issue.

**How the existing system works, per this document**

A PR that references an issue can merge and leave it open. Existing skills run PR landings, qualify work or report on it. The completion sweep files issue documents after it sees that their issues were closed.

**What it is not**

- The plan excludes PR-template changes and changes to other skills' closing language (plan lines 75–76).
- The plan excludes scheduling, multi-repo execution and ledger or PDDA writes (plan lines 76–79).

**Source-backed assessment**

- [Blocker] The required-child extractor misclassifies the stated precedent. Observed input: `.relay-artifacts/GH-1738-STALE-ISSUES-SWEEP.md:130–138,163–167` requires every `#N` on a checked line to be terminal and says that keeps #1338 eligible. GitHub connector reads `github_fetch_issue(repository_full_name="BinoidCBD/LTVera-Pandas", issue_number=1338)` and the same call with `issue_number=1251` both succeeded (`isError=false`). In #1338's body at line 73 the checked verification task includes “comment landed SHA on `#1251` and `#1338`”; #1251 returned `state=open`. A replay with #1338 OPEN would also fail its own terminal-child test. The prose carve-out cannot affect references on that checked line. Affected scope: merge-sequence trackers with checked landing tasks and checked verification or notification tasks that also contain issue links. Use the explicit subject of a checklist item as the required work. Treat incidental notification references and self-references accordingly, and keep ambiguous required scope open. Alternatively document that this deliberately conservative rule keeps #1338 open and remove the eligibility claim. Falsifier: in the #1338 replay, active PRs #1337 and #1286 are verified as merged and the incidental #1251/self references and held #1314 do not by themselves block the tracker under the eligibility-preserving option. Changing the checked task to `- [x] Complete required issue #1251` must keep it open with the same live OPEN state. [Tracker #1338](https://github.com/BinoidCBD/LTVera-Pandas/issues/1338) · [Issue #1251](https://github.com/BinoidCBD/LTVera-Pandas/issues/1251)
- [Blocker] The walkthrough bypasses the tracker child decision on its only negative tracker input. Observed input: `.relay-artifacts/GH-1738-STALE-ISSUES-SWEEP.md:163–167` requires Tier 2 to reject an OPEN checklist child. Lines 223–227 send the only OPEN-child tracker to `UMBRELLA` before Tier 2 and stop the all-terminal example at “reaches QA as TRACKER.” Removing the child check entirely would still satisfy both expectations. Affected scope: manual acceptance of the Tier 2 `TRACKER` close path. Replay the same all-checked tracker twice with concrete base evidence, changing just one required child's state. Distinguish the tracker positive from the negatives in the expected output. Falsifier: both runs reach `TRACKER`; the terminal-child run yields one repo-bound would-close with base file:line evidence and the OPEN-child run yields a nonempty rejection and zero would-closes.
- [Pass] The earlier ordinary-route walkthrough, issue-content and effort findings are addressed in the written design. Plan lines 120–122 and 163–175 require issue content comparison and renewed base evidence checks; lines 152–155 specify Haiku medium effort; lines 211–228 model an OPEN positive and exercise incomplete, edited-to-leave-open, HOLD, protected, capped and skipped rows. GitHub connector read `github_fetch_pr(repo_full_name="BinoidCBD/LTVera-Pandas", pr_number=1300)` succeeded (`isError=false`), with `merged=true`, `base=development` and `Refs #1299`. The modeled closing-keyword body is a synthetic fixture change. The fixture and live smoke remain [Unverified — needs clone run].
- [Pass] The weekly placement, repo binding, protected classes, prior sweep marker, summary format and post-close reconciliation are grounded. See plan lines 86–107, 124–140 and 176–185, `skills/README.md:9–13,17–28`, `skills/2-daily/merge-cleanup/SKILL.md:3–8,584–597`, `skills/2-daily/pr-minder/SKILL.md:4–9`, `skills/2-daily/prs-backfill/SKILL.md:4–12`, `PROJECT/PDDA.md:314–334` and `utils/py/wave_reconcile.py:1261–1272`. The new script reuses `gh` and `git` and stays separate from PR landing and model execution. The kickstart regex differences are grounded at `skills/1-hourly/kickstart/scripts/build_queue.py:111–116,254–255`. The plan accounts for the signals, guarded closure, rerun skip and reporting requested in [#1738](https://github.com/HiQS-Labs/XYZ-forge/issues/1738), subject to the tracker findings above.
- [Pass] Projected paths route to docs. `printf '%s\n' skills/3-weekly/stale-issues/SKILL.md skills/3-weekly/stale-issues/scripts/stale_issues.py ARCHITECTURE.md PROJECT/2-WORKING/GH-1738-STALE-ISSUES-SWEEP.md TESTS-RESULTS/2026-11-30+GH-1738/provenance.jsonl | bash utils/ci-route.sh pull_request` exited 0 with `docs_only=true`, `pdda_needed=true`, `full_required=false`, `route=docs`, `tier=1` (source `utils/ci-route.sh:54–70,305–318,459–477`). The GH-777 script census is under `utils`, `scripts` and `bin`, with an independent SQLite scan (`utils/pdda/check_inventory_ratchet.py:41–85`). No Reviewer phase gate was specified. Implementation compilation, smoke and the classified gate remain [Unverified — needs clone run].

Handing off to Producer to resolve the tracker checklist contract and its paired acceptance cases. Round 3 is escalated.

### Producer · Round 3 disposition

Both round-3 blockers are accepted as valid and **not implemented**: the 3-round cap is exhausted (`STATUS: Escalated`), so the plan stays unapproved and implementation does not start. No self-review is substituted for a fourth reviewer turn.

- **Blocker, required-child extractor — Accepted, open.** `#N` on a checked verification line (for example "comment landed SHA on #1251 and #1338") makes an OPEN incidental issue and a self-reference required children, so the stated #1338 precedent fails the plan's own rule.
- **Blocker, paired tracker replay — Accepted, open.** The only OPEN-child tracker input was routed to `UMBRELLA` before Tier 2, so the `TRACKER` child check is never exercised.

Recommended resolution, for the operator to approve before a further round: drop `TRACKER` from v1 (merge-sequence titles become report-only `UMBRELLA` with a `tracker_done` flag), which removes both findings' subject. Alternative: keep it with an explicit-subject rule for checklist items and the paired open-child/terminal-child replay. See the plan's "Blocked: plan QA escalated" section.

swept file: yes

### Producer · Round 4 (operator-authorised extra round)

Operator decision, 2026-11-30: drop the merge-sequence `TRACKER` exception from v1. Merge-sequence, ledger, roadmap, ballot and umbrella issues are report-only; a person closes them by hand and the sweep never auto-closes them. One extra plan-QA round (round 4) is authorised beyond the 3-round cap for this revision only. The operator also corrected the evidence: #1342 closed 3 (#1299, #1250, #1338) and a follow-up comment closed #1305, 4 in total.

Round 3 dispositions, both **Implemented by removal**:
- **Blocker, required-child extractor** — the `TRACKER` class, `checklist_refs` and the prose rule are deleted from the plan. `merge[- ]sequence` titles join the report-only `UMBRELLA` regex (bucket rule 3), keep their ticked/unticked counts, and are listed for hand-close in the summary.
- **Blocker, paired tracker replay** — the tracker replays are deleted; the smoke now has one merge-sequence-titled issue with all boxes ticked and all PRs landed that must land in `UMBRELLA` with zero would-close commands.

Nothing else in the design changed: buckets are `HOLD`, `SWEPT`, `UMBRELLA`, `T1`, `T2`, `NONE`; the pre-close re-check accepts only fresh `T1`/`T2` rows. The plan keeps "History" and Decisions item 4 mentioning `TRACKER` deliberately. Please review whether anything still assumes the removed class, and the corrected #1342 figures (plan, "Observed problem and evidence" and Risks).

swept file: yes

### Round 4 · Reviewer · codex

swept file: yes

VERDICT: PASS

Basis: The approved v1 scope removes the tracker closure path and replaces its acceptance cases with a report-only check. The corrected count matches the GitHub run report and its follow-up. I read the full seeded plan and found no separate pre-existing defect that blocks approval.

**What this proposes**

A weekly skill uses a read-only Python script to sort open issues by PR, commit and issue evidence. Haiku reviews ambiguous candidates. Sonnet or Opus reads base-branch code, rechecks eligibility, closes eligible issues with evidence, and files one summary issue. Protected issue shapes stay open for a person to close.

**How the existing system works, per this document**

PRs that reference issues can land while those issues remain open. The existing PR landing workflow and completion sweep act at different points: the landing workflow merges PRs, and the completion sweep observes issue state to update project documents.

**What it is not**

- The plan excludes PR-template and closing-language changes in other skills (`.relay-artifacts/GH-1738-STALE-ISSUES-SWEEP.md:93–97`).
- The plan excludes scheduling, multi-repo operation, ledger writes and PDDA writes (`.relay-artifacts/GH-1738-STALE-ISSUES-SWEEP.md:93–97`).

**Source-backed assessment**

- [Pass] Both Round 3 findings are resolved by the authorized removal. Plan lines 142–152 classify merge-sequence, roadmap and the other protected shapes before `T1` and `T2`. Lines 163–185 limit the model and pre-close paths to `T1` and `T2`, and lines 189–193 retain checkbox counts in the hand-close summary. The all-ticked, landed merge-sequence replay requires `UMBRELLA` and zero would-close commands (lines 234–239). A read-only `python3 -` probe read the seeded plan with `Path.read_text()`, isolated the text between `## Design: Tier 0 script` and `## Ordered implementation`, extracted numbered bucket names with `^\d\. \x60([A-Z0-9]+)\x60[:.]` in multiline mode, and checked for the exact text ``fresh bucket is `T1` or `T2``` and for absence of `TRACKER`, `checklist_refs` and `tracker_done` in that section. It exited 0 and printed `bucket order: HOLD, SWEPT, UMBRELLA, T1, T2, NONE` and `pre-close: T1/T2 only; no tracker class or tracker-specific fields in active design`. History and Decisions retain the rationale (lines 19–29,76–81).
- [Pass] The count and protected examples match the evidence at plan lines 34–44 and 257–260. The GitHub connector calls `github_fetch_issue(repository_full_name="BinoidCBD/LTVera-Pandas", issue_number=1342)` and `github_fetch_issue_comments(repo_full_name="BinoidCBD/LTVera-Pandas", issue_number=1342)` succeeded (`isError=false`). The report lists #1299, #1250 and #1338. The follow-up records #1305 and four total. Direct issue reads for #1338 and #1305 returned the titles `Monday Merge Sequence …` and `Merge sequence roadmap …`, both covered by the protected patterns. [Run report](https://github.com/BinoidCBD/LTVera-Pandas/issues/1342) · [Follow-up](https://github.com/BinoidCBD/LTVera-Pandas/issues/1342#issuecomment-7301671695)
- [Pass] The weekly home and reuse rationale hold (`skills/README.md:8–13,17–28`, `skills/2-daily/merge-cleanup/SKILL.md:3–8,584–597`, `skills/2-daily/pr-minder/SKILL.md:4–9`, `skills/2-daily/prs-backfill/SKILL.md:4–12`). The reference matching deliberately differs from kickstart (`skills/1-hourly/kickstart/scripts/build_queue.py:111–116,254–255`). Tier 2's `--reason completed` fits the existing state-driven completion sweep (`PROJECT/PDDA.md:314–334`, `utils/py/wave_reconcile.py:1253–1272`).
- [Pass] The plan covers #1738's signal funnel, repo binding, fail-closed recheck, prior-comment marker and summary (plan lines 104–196). The written smoke distinguishes failed reads from valid all-closed results, and exercises the qualifying close plus incomplete, leave-open, HOLD, protected, cap and skipped cases with evidence and a zero-close expectation on rejection (lines 204–246). Unmarked KEEP rows can be rejudged because those decisions write no issue comment (lines 93–97,194–195). Compilation, live smoke, walkthrough and classified gate remain [Unverified — needs clone run]. No Reviewer phase gate was specified. [Forge #1738](https://github.com/HiQS-Labs/XYZ-forge/issues/1738)
- [Pass] Projected paths still classify as docs (`utils/ci-route.sh:54–70,305–318,459–477`). `printf '%s\n' skills/3-weekly/stale-issues/SKILL.md skills/3-weekly/stale-issues/scripts/stale_issues.py ARCHITECTURE.md PROJECT/2-WORKING/GH-1738-STALE-ISSUES-SWEEP.md TESTS-RESULTS/2026-11-30+GH-1738/provenance.jsonl | bash utils/ci-route.sh pull_request` exited 0 with `docs_only=true`, `pdda_needed=true`, `full_required=false`, `route=docs`, `tier=1`. The GH-777 script census covers `utils`, `scripts` and `bin`, and its SQLite scan is separate (`utils/pdda/check_inventory_ratchet.py:41–85`).
- [Nit] Use sanitized replay inputs and receipts when retaining the walkthrough (plan lines 204–206,222–229). Keep raw source-repo responses local and retain only the fields and excerpts needed to audit decisions.

Relay closed (Approved), no further reviewer turn needed. Producer can proceed to implementation and smoke.


### Attestation · relay-drive — 2026-12-01T06:31:52Z
task: RELAY-gh1738-plan-qa-r4
reviewer: codex
status: Approved
reviewed-head: dbbcaea6ff69f8ad5b5efd8f5be453fd7a6e6b9d
added-range: 46423+5300
added-sha256: 0e44cae1fcf3f0c9d76223fd5d26b71c680b041acd8d6cd789719ea2aec8565d
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
