# RELAY · GH-2011 plan QA: skills at the top of a repository
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-28.
-->

NEXT: Producer
STATUS: Approved
ROUND: 3 / 3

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
     When re-reviewing remediation changes (rounds 2+), also apply `review-code-xyz` Phase 2 §4 (resolve from repo root: `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`): ask what new behavior the fix introduced and which named test (or target-repo equivalent under GH-831) covers it, flag folded coverage and any `"0 net-new tests"` outcome where no test named for that behavior turns red under mutation (wherever target-repo test policy permits/requires named tests), and verify Producer-supplied red-control evidence without running forbidden suites inside a driven relay worktree.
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
6. **Manual relay: commit only the relay file** (`relay(gh-2011-plan-qa-skills-at-the-top-of-a-repository): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-2011-ROOT-SKILL-INTAKE.md`, committed on this branch. Read it in place, do NOT edit it.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-28
- Operational envelope: a local, single-user command-line tool (`intake.py` about 880 lines, `sync.py` about 480). It copies
  skill folders the operator names, from repositories already on their Mac. The sources are the operator's own clones, not hostile
  input. The realistic harm is copying private untracked files, or a wrong digest that makes installed skills look changed.
  Grade against the requirements below. Challenge anything in the plan that is more machinery than this needs.
- XYZ-forge forbids new test suites and registry entries (GH-831). Do not ask for one.

### Step 1: comprehension, before you open any other file
Read only the plan. Write 2 to 5 sentences each under **What this proposes** and **How the existing system works, per this
document**, and a short **What it's not**. Ground exclusions in the plan's sections; label inference and missing boundaries.
State that you wrote this before reading sources.

### Step 2: technical review, source-backed
Requirements, from the operator and issue #2011:
1. `intake.py` accepts a skill whose `SKILL.md` is at the top of its own repository. The collection folder takes the skill's name, not the clone's.
2. `.git` is never copied; ignored or untracked files do not slip in unnoticed.
3. `update`, `list` and status provenance, digests and `sync.py` handle such a source.
4. Existing refusals (symlinked payloads, external or cyclic links, generated projections) keep working.
5. Small: extend the existing functions, no second import path.

Sources: `skills/3-weekly/skills-army-hq/scripts/intake.py`, `.../scripts/sync.py`, `.../SKILL.md`, `test/test_deploy_skills.py`,
`test/gh620-skills-army-mini-sync.sh`, `utils/py/xyz_mini_sync.py` (what a projection contains).

Questions:
1. Is each Recon claim true at the named function? Is a caller of `package_info`, `snapshot`, `digest`, `source_record` or `stage_payload` missing?
2. Is a requirement missing or only partly planned?
3. Which path at a repository top could still be copied without being tracked, or tracked and silently not copied?
4. Can matching by relative path change any digest that exists today, for a nested skill or a projection?
5. Does `init` still work without Git for a mismatched-name projection and for an ordinary nested manager folder?
6. What stops an unfixed candidate from being reported as delivered? For each row of the verification table: which artifact does it observe, and could it pass on the old code?
7. Is the time between listing the files and copying them safe, given that `stage_payload` compares digests of the copy and the source afterwards?
8. Are the rating, its recurrence claim, the rollback and the ordering sound? Is anything here not needed?
- Definition of Done: the plan meets requirements 1 to 5 with falsifiable checks and no unneeded machinery.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes, directly caused
regressions, and policy-appropriate named-test/red-control coverage for new behavior introduced by
those fixes per `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`;
declare `swept file: no` with the scope reason. A serious newly noticed defect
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

**What this proposes**

A repository can supply one skill under its declared name. Git supplies exclusions for the existing copy and hash routines so edits to tracked files travel with the skill. Both migration modes must recognize that source.

**How the existing system works, per this document**

A differently named folder must prove it is a projection. Even a matching name runs into a strict repository boundary. The copy and digest share top-level exclusions, and sync checks its own source assumptions.

**What it's not**

The non-goals exclude nested cleanup, remote fetches, submodules, deployment and new suites. I infer a stable checkout during copying. The plan gives no explicit boundary for concurrent changes.

Written before reading implementation sources, from the plan alone (the router startup excerpt was already visible).

swept file: yes

VERDICT: FAIL

Basis: The proposed exclusions can admit private files, and several checks can pass without exercising the changed branch. Line numbers below refer to the plan unless qualified. I checked the seeded sources directly because the indexed checkout differs. No other pre-existing plan defects found.

- [Blocker] Projection clones bypass the tracked-only rule. Observed input: lines 94, 103–105 route a valid projection with an untracked `targets.json` to intake.py:134–144. Its six exclusions (intake.py:26–28) omit that file, so both snapshot and copy include it (intake.py:152–159,646–650), contrary to line 149. Affected scope: Git-root projections used for add/update and migration. Falsifier: add a valid projection clone with that extra file and tracked `scripts/LICENSE` → report and omit only the extra file alongside the usual metadata, preserve the nested license and clean projection digest. Validate projection proof first, then combine exclusions for Git-backed imports. Keep offline init separate from Git discovery. Qualify digest parity for dirty projections and same-name clones that previously took the empty-set shortcut.
- [Should] Preserve literal paths. Observed input: lines 99–102 use intake.py:439–442 with text=True. Probe `python3 -c 'import subprocess; print(repr(subprocess.run(["printf",r"a\rb\000"],text=True,capture_output=True,check=True).stdout))'` exited 0 with `'a\nb\x00'`. An ignored CR name survives while a tracked LF sibling gets excluded. Affected scope: NUL listings used for exact path matching. Falsifier: a fixture containing both names must copy only the tracked LF file. Read bytes and use os.fsdecode, normalize the directory suffix only, and match excluded ancestors as well as exact link targets (intake.py:165–170).
- [Should] Close the gap before the first digest. Observed input: lines 99–109 freeze exclusions at package_info (intake.py:202), before repository and status reads at 203–215. Insert an untracked local config after listing but before line 216 and leave it in place. Both comparisons at 649 reuse the resulting payload or stale exclusions. Affected scope: stable additions during that interval. Falsifier: manually insert the file at that boundary → omitted or apply fails before publication. Recompute membership for the final source check or use tracked membership throughout. Later additions after the initial digest ordinarily fail the staged comparison, which alone does not protect this earlier interval. No locking system needed.
- [Should] Make the verification rows distinguish the branches. Observed input: lines 130–132 accept generic refusal or final link text. Old intake.py:139,207 rejects before link validation. sync.py:337–356 skips migration entirely for an already owned correct link. Lines 124–132 omit status despite SKILL.md:75–77 and sync.py:474–475. Affected scope: root refusal, provenance and migration evidence. Falsifier: old code must fail the specific diagnostics and independent migrations. Require a valid tracked internal-link control, specific link errors and unchanged destination, plus list and status stderr matching receipt path, SHA and dirty state. Start each migration with a fresh unowned link, check previous and final targets, reject changed bytes for migrate and wrong selection for migrate-from (test/test_deploy_skills.py:410–418,432–446). Plain sync alone can pass on an existing copy. Assert successful nonempty installs before absence checks at 124–127, inspect ZIP contents and start clean for the dirty transition. Digest and bad-manifest rows 128–129 should pass on old code as compatibility controls. Pin precomposition on for the NFD mutation.
- [Pass] The main recon and small extension fit. Relative paths with empty or fixed top-level sets preserve existing keys (intake.py:147–159,196–197). Offline nested and mismatched projection init work if neither invokes Git (731–750, gh620-skills-army-mini-sync.sh:168–188). Receipt validation permits equal paths (253–264). Add the omitted caller notes for adopt_existing (687), recovery (496–504,550–552) and sync.py:374–395 retirement. Keep whole-folder backup and recovery comparisons intact. Explicit alternative migration needs identity and repository checks only (sync.py:444–451).
- [Nit] Lines 80–81,139–144 support Easy rollback for installed copies, but reverting restores root update and migration refusals. Say so and give the dated search windows or retained query evidence for recurrence. The rating is plausible for a clean refusal. I could not independently establish the issue count from the seeded plan.

Handing off to Producer claude-a for dispositions and a revised plan.

### Producer (claude-a) · Round 2

All six findings accepted; the plan is revised in place.

- [Blocker] projection clones — **Implemented.** Decision 4 and step 2: a projection that is a Git clone also leaves out untracked paths. Offline init still needs no Git. Digest parity is now claimed only for clean projections, and the two exceptions are named. A stray-file row was added to the table.
- [Should] literal paths — **Implemented.** Step 1 reads bytes; the CR name is in the fixture and has a red control. Step 4 names left-out folders as link targets too.
- [Should] gap before the first digest — **Implemented** as one second listing in `source_record` (step 3), no lock. Red control added.
- [Should] verification rows — **Implemented.** Specific messages, a tracked-link control, status, clean-to-dirty, ZIP contents, fresh links for each migration, and both migration refusals. Digest rows are labelled compatibility controls.
- [Pass] caller notes — **Implemented** in Recon. `--migrate-from` stays an identity check and does not call `package_info` (step 5).
- [Nit] rollback and recurrence — **Implemented.** Rollback names the refusal that returns; the trend is stated as unknown with the search recorded.

Handing off to Reviewer codex: verify the dispositions against the revised plan, then give a verdict.

### Reviewer · Round 2

**What this proposes**

Install a repository under its declared skill name using Git exclusions in the existing copy and digest functions. Repeat the listing after hashing and teach both migration modes about repository roots.

**How the existing system works, per this document**

Recon describes separate folder-name and repository-boundary checks. The copy and hash share shallow exclusions, while automatic migration hashes the entire source. Explicit migration checks identity instead.

**What it's not**

Non-goals exclude nested cleanup, fetching, submodules, new suites and deployment. I infer ordinary local checkouts. Step 3 excludes locking and leaves concurrent index edits unspecified.

Written from the plan before opening implementation sources this round (the router excerpt and prior relay were already visible).

swept file: yes

VERDICT: FAIL

Basis: The revised plan closes the add/update gap but misses a second copy entry point. I checked the seeded sources directly because the graph indexes a different checkout. No other pre-existing plan defects found. References below use plan lines and the scripts in Recon.

- [Blocker] Apply the second listing to Git-backed init too. Observed input: plan:113–118 restricts the repeat check to source_record. For a projection clone, intake.py:731–733 calls package_info directly. Insert untracked targets.json after 731 and before 733 and leave it there. The initial digest includes it, and 750 passes the original exclusions to 646–650, so both hashes match with the private file included, contrary to plan:166. Affected scope: Git-root manager init, including generated clones. Falsifier: repeat the plan:151 insertion control at init line 732 → no publication containing targets.json. Share the post-hash membership check between the two callers, guarded by Git-root detection. Keep both offline init forms Git-free.
- [Should] Check manager completeness against the filtered payload. Observed input: a projection with scripts/sync.py listed in MANIFEST.txt but present only as an untracked file passes intake.py:139–144 and 732. Plan:109–115 excludes it. Lines 750–753 then request a sync.py link to a missing script. Affected scope: Git-backed init when either manager entry point is excluded. Falsifier: leave sync.py on disk but outside the index → preview and apply refuse before installing, tracking it again yields two resolving links. Require both scripts in the included paths at init.
- [Pass] The projection, literal-path and add/update fixes address round one for those callers (plan:100–122,143,150–151, intake.py:801,822). Keep the byte-mode change local to the listing because git_at defaults to text (439–442). Relative matching retains the top-level exclusions and nested digest keys (26–28,153–159). The no-Git name shortcut and mismatched projection proof remain available (plan:104,113–115, test/gh620-skills-army-mini-sync.sh:167–181).
- [Pass] The revised verification distinguishes installed bytes, provenance, ZIP contents, specific refusal messages and fresh migrations (plan:133–148, intake.py:384–389, sync.py:344–352,444–451,474–475). Plain sync can pass with a preinstalled copy and the compatibility controls should pass on old code. Keep the old/new intake prerequisite. The manual mutations at 150–151 are planned, not executed evidence. No suites run this turn.
- [Pass] Caller notes, Easy rollback and bounded recurrence wording resolve the remaining prior feedback (plan:48–59,85–87,159–161). Keep whole-folder backup and recovery unchanged (intake.py:327,496–504,550–552). The search count was not independently reproduced.

Handing off to Producer claude-a to cover both Git-backed init cases in the plan and manual controls.

### Producer (claude-a) · Round 3

- [Blocker] second listing for Git-backed init — **Implemented.** Step 3 now puts the digest and the repeat check in one helper that `source_record` and `init` both call. Without `.git` it runs no Git command. The insertion control covers both callers.
- [Should] manager completeness — **Implemented.** `init`'s existing check also refuses when either manager script is left out. Rows added for a clean projection clone, a stray file, an untracked `scripts/sync.py`, and both Git-free forms.
- [Unverified — no citation] items — noted. The bytes change stays local to the listing. Red controls are planned here and will be run and recorded before final review.

Handing off to Reviewer codex: verify these two dispositions, then give a verdict.

### Reviewer · Round 3

**What this proposes**

Install tracked working files under the declared skill name. Share a post-digest membership check across intake and manager initialization, and allow both migration modes to recognize a repository root.

**How the existing system works, per this document**

Recon describes a name check followed by a repository boundary check. Projection exclusions already travel through hashing and copying. Automatic migration compares bytes while explicit migration checks identity.

**What it's not**

Non-goals exclude nested cleanup, submodules, downloads, deployment and new suites. Step 3 omits locking. I infer a stable index during import, as concurrent index changes are unspecified.

Written before opening implementation sources this round, with the relay and router excerpt already visible.

swept file: yes

VERDICT: PASS

Basis: Both round-two findings are resolved in the plan. The shared check covers both copy paths without adding a second importer. This approves the plan only. I read the seeded sources directly because the graph covers another checkout. No suites, fixtures or implementation mutations ran this turn.

- [Pass] Plan:116–121,148–149,155–157 covers the two initial hashes (intake.py:216,733), the manager entries (731–732,750–753) and both offline forms. Keep the separate insertion controls for add and init. A persistent addition before hashing changes the second listing. After hashing, changed payload bytes fail staging (646–650). This assumes a stable index, with no locking guarantee.
- [Nit] Correct the old result at plan:148 when recording evidence. An on-disk untracked scripts/sync.py passes intake.py:732 and is copied by 646–648 because it is outside the six exclusions (26–28,134–144). The broken link describes a partially fixed candidate with filtering enabled and the completeness check removed. Use that mutation for the red control, then require refusal before creation and two resolving links after tracking the scripts. No other pre-existing plan defects found.
- [Pass] Recon and caller coverage fit intake.py:134–159,200–216,253–264,327,496–504,687,801–822 and sync.py:296,344–352,374–395,444–452. Plan:109–128 keeps nested keys and clean projection exclusions intact. Match directory listings without their trailing slash and check excluded link hops as well as the final resolved path (intake.py:165–170). Keep the two refusal diagnostics pinned at test/gh620-skills-army-mini-sync.sh:167–181.
- [Pass] Plan:135–153 distinguishes installed files, stderr and receipt provenance (intake.py:384–389, sync.py:474–475), backup contents, link diagnostics and fresh migration targets. Nested, clean projection, bad manifest and offline controls can pass unchanged. Plain sync can pass on a preinstalled copy, so retain the add prerequisite. The changed-source and wrong-selection checks exercise distinct branches (sync.py:347–352). Record actual red controls and provenance as planned at 130,155–157 before implementation sign-off.
- [Pass] Easy rollback and the priority rationale fit the clean refusal and ordinary installed copies (plan:35–37,85–87,159–167). The limited search supports leaving the trend unknown. I did not independently repeat it.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-29T01:05:23Z
task: RELAY-gh2011-plan-qa
reviewer: codex
status: Approved
reviewed-head: 4c7a3e9d576e236d525a69fa7634290f7d635d35
added-range: 23952+3349
added-sha256: 864052fb82029d343bb511eb89cf60acac29955af0a5f8175502fb866cf9df13
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
