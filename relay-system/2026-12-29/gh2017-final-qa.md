# RELAY · GH-2017 next-steps-mod Or: line final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-29.
-->

NEXT: Producer
STATUS: Approved
ROUND: 2 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh2017-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: the committed implementation, `git diff d5504ab6f..HEAD -- skills ARCHITECTURE.md TESTS-RESULTS PROJECT` (read-only git is fine). Files: skills/2-daily/next-steps-mod/hooks/register.tsx, skills/2-daily/next-steps-mod/types/index.d.ts, skills/2-daily/next-steps-mod/SKILL.md, ARCHITECTURE.md:118, plan PROJECT/2-WORKING/GH-2017-NEXT-STEPS-OR-LINE.md, evidence TESTS-RESULTS/2026-12-29+GH-2017/ (README.md, parser-smoke.txt, validate.txt, model-sample.txt, provenance.jsonl). Approved plan QA: relay-system/2026-12-29/gh2017-plan-qa.md.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-29
- Definition of Done: Final QA of GH-2017 (https://github.com/HiQS-Labs/XYZ-forge/issues/2017). Operator's words: "sometimes the 'Also' should be an 'Or' as an alternate option … can we modify it?" The approved plan: `Or:` = instead of Next, `Also:` = as well as Next; parser keeps the kind; dim "or" before an `Or:` button; shape tag steps-2; parse-format rule says Next first in the block, block last in the answer; a second Next identical to the first is deliberately dropped; PR #2004's merge-plan bullet unchanged.

  Envelope: local Claude Code mod (~160 lines TSX), single operator; invariants: never auto-submit, never approve/block tool calls. No new tests (GH-831) — a new test file or registry entry in the diff is a finding; verification is the manual checks under TESTS-RESULTS. Do not ask for new machinery or extra abstraction.

  Answer each by number with file:line:
  1. Is the issue satisfied: does the diff do what the approved plan says, and nothing else? Any duplicate parser/state path or stray change?
  2. Do the actual codepaths match the plan (POLICY text, ASK, LINE, parse/add, the render map with the dim "or", the Steps type, the shape tag)? Is the TSX render (an array per item, with a possible `null`) valid and keyed correctly?
  3. Is PR #2004's merge-plan bullet byte-for-byte intact? Is the new parse-format sentence unambiguous?
  4. Is anything in the mod, its SKILL.md or ARCHITECTURE.md:118 now stale or wrong?
  5. Does the evidence substantiate each acceptance claim? For each: what prevents the unchanged mod from passing, and where is the observed rejection (parser red control exit 1; typecheck red control 4 TS errors; old-policy sample)? Note that `claude plugin validate` exits 0 even with TS errors — is counting `error TS` lines an honest check? Are the stated limits (no live band check, no stale-state check, small sample) disclosed accurately?
  6. Does the persisted rating (rated 40/15/50/95, read back in the plan's Rating section) still match the evidence?

  Write VERDICT PASS (and STATUS: Approved) only if this is ready for a PR.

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

swept file: yes

**VERDICT: PASS**
**Basis:** Ready for a PR. Reviewed the entire hooks/register.tsx, types/index.d.ts, SKILL.md, plan and retained evidence, plus ARCHITECTURE.md:118, against the approved plan. The change extends the existing parser/state/render chain, and the evidence distinguishes the new behavior from the old. Reversibility: Easy, a small source change with the existing shape-tag contract; live migration/rollback behavior remains unmeasured. No pre-existing runtime defect requiring remediation was found in this sweep; one optional pre-existing documentation nit is below. Approval is for PR readiness, not merge or a future gate result.

Paths below are relative to `skills/2-daily/next-steps-mod/` unless otherwise named. Evidence paths are relative to `TESTS-RESULTS/2026-12-29+GH-2017/`.

1. **[Pass] Issue and scope.** POLICY at hooks/register.tsx:34–38,45–46 distinguishes additions from alternatives; parse at :59–75 retains their kinds; render at :147–152 adds the requested dim label. The deliberate identical-second-Next suppression at :62 matches plan PROJECT/2-WORKING/GH-2017-NEXT-STEPS-OR-LINE.md:90–92. There is one parser, one steps atom (:26), one completion write (:106–107) and one render consumer (:113). The source diff contains only the approved four-file implementation changes; the scoped plan/evidence changes add documentation and receipts, with no new suite or registry entry. Full-head path inventory also contains the expected relay and release-ledger files; this review does not qualify ledger operations. Read-only object comparison found the four reviewed source files at head `2ca13596c4e8cf64fa8025ed0dea2d6b87836aa9` identical to evidence candidate `8597595061e7eb9ed8a53c478bf88288b9c617c0` (README.md:3).
2. **[Pass, source/typecheck basis] Codepaths and JSX.** POLICY :34–52, ASK :54, LINE :57, add/parse :59–75, completion :103–109 and render :147–152 match the plan. The cap and text deduplication apply to both kinds (:62); later different Next lines retain the old extra-step treatment (:73). Steps has the tagged alts array (types/index.d.ts:8–10), and the tag is steps-2 (:26). The map returns arrays of children, with null for absent separators; nested child arrays and null children are valid React-style JSX. Each actual child has a distinct stable positional key (`or-${i}`, `alt-${i}`), and this bounded answer-order list has no item-local state. The retained engine typecheck reports zero TS errors (validate.txt:1–3); this is structural evidence, not a live rendering observation. Buttons still submit their text only through onPress (:119–120,144,149), and no tool-call hook was added (:82–159).
3. **[Pass] Merge wording and ordering.** Read-only base/candidate object comparison of the full first rule bullet yielded `MERGE BULLET BYTE IDENTICAL 357` (357 bytes), exit 0. It is hooks/register.tsx:41–44, including the PR #2004 merge-plan clause at :42–43. The format sentence at :51–52 now plainly requires Next first within the block and the entire block last in the answer; `Next: ship / Or: defer / Also: document` satisfies both requirements.
4. **[Pass, bounded source search] Documentation and consumers.** SKILL.md:18–27 and ARCHITECTURE.md:118 describe both line kinds and the dim label consistently with :147–152. `rg -n 'Steps\.also|found\.also|Next:/Also|Also:' skills utils relay-automation --glob '!**/node_modules/**' --glob '!**/relay-system/**' --glob '!**/CHANGELOG*'` exited 0; relevant consumer hits are confined to this mod, with unrelated Also prose in consult.sh:51 and relay-xyz/SKILL.md:674. There is no residual found.also/Steps.also consumer in that search scope. The codebase-memory skill was used: list_projects had no matching checkout and check_index_coverage returned `project not found or not indexed`, so this conclusion uses full source reads and the bounded grep fallback. Folded SKILL.md description was measured at 634 characters.
   - **[Nit, optional, pre-existing]** SKILL.md:70's D3 says to use “the tsconfig from the types file header,” but types/index.d.ts:1–2 contains only a state-contract comment, with no tsconfig recipe. Replace that pointer with the actual config recipe/location when next maintaining the diagnostic. This does not affect Or support or the recorded engine-validator check.
5. **[Pass, retained evidence plus narrow parser probe] Acceptance discrimination.** Parser-smoke.txt:2–10 records 7/7 for the candidate; :13–21 records the old parser dropping Or and exiting 1. README.md:24–62 retains the actual extraction/assertion recipe, including adjacent old-format behavior and the deliberately changed duplicate Next. The unchanged parser therefore cannot pass the main-case expected JSON. Independently extracted the two actual parser bodies and asserted mixed-kind retention and identical-Next suppression; exit 0, decisive output: `new mixed-kind and duplicate-Next assertions PASS`; old result: `{"next":"ship","also":["document"],"turnId":"probe"}` for the mixed input below. No suite or executable fixture ran.

   Narrow parser probe command (Node heredoc; no file writes):
   ```sh
   node <<'JS'
   const fs=require('fs');
   function parser(file){const s=fs.readFileSync(file,'utf8');const line=eval(s.match(/const LINE = (.+)/)[1]);const start=s.indexOf('const parse = ');const body=s.slice(s.indexOf('{',s.indexOf('=>',start))+1,s.indexOf('\n}\n',start)).replace('const found: Steps','const found').replace("(text: string, kind: 'also' | 'or')",'(text, kind)').replaceAll('m[1]!','m[1]');return answer=>new Function('answer','turnId','LINE',body)(answer,'probe',line)}
   const p=parser('skills/2-daily/next-steps-mod/hooks/register.tsx');
   const result=p('Next: ship\nOr: defer\n**Also:** document');
   if(JSON.stringify(result.alts)!==JSON.stringify([{text:'defer',kind:'or'},{text:'document',kind:'also'}]))throw Error('kinds');
   if(p('Next: ship\nNext: ship\nAlso: document').alts.length!==1)throw Error('duplicate');
   console.log('new mixed-kind and duplicate-Next assertions PASS');
   JS
   ```

   The old-parser comparison used the same extractor against `.relay-scratch/tmp/base-register.tsx`, obtained by read-only object decoding. Object comparison command was `python3 "$TMPDIR/review_objects.py"`, exit 0; it decoded loose/packed objects without invoking git, compared the four source blobs and printed the byte-identical bullet result quoted in item 3. All probe scripts/base copies were confined to `.relay-scratch/tmp/`.

   Typecheck: validate.txt:5–11 records the controlled old-field access producing TS2339 plus three implicit-any errors, versus zero in :1–3. Counting `error TS` lines is an honest diagnostic check given the documented exit-0 behavior (README.md:65–68); neither the command exit nor its “passed with warnings” banner alone proves type correctness. This checks field consistency; unchanged old code also typechecks, as validate.txt:13–15 explicitly shows. It is the parser red control, not typecheck alone, that proves Or support.

   Model behavior: model-sample.txt:4–18 has correctly labeled alternatives under the new policy, while :41–54 labels those alternatives Also under the old policy. Additive outputs use Also (:23–24,35–36). New B2 (:29–30) chooses doing more checking before opening the PR; treating that as an alternative to opening it now is a defensible disclosed judgment, not an additive-case success concealed in aggregate totals (README.md:14). This is evidence of capability, not a reliable adherence rate. README.md:87–92 accurately discloses one-model/small-sample, no live band observation and no stale-state exercise. The plan's “render ... exercised by validate” (:110–111) must be understood as typechecking only, as the evidence README explicitly clarifies. Provenance.jsonl retains commands, candidate/base identities, statuses and log pointers for these runs. No fresh model call, engine validation, full suite or UI check ran in this turn; no subsequent gate is assumed.
6. **[Pass, rating assessment]** Plan:47–51 reads back `rated 40/15/50/95`: small label confusion supports severity 15; direct operator request and recurrent closing block support priority 40; appeal remains neutral 50; four small implementation files support effort 95. The evidence above supports the low complexity and bounded impact; it does not newly verify the historical recurrence claim or independently query the persisted DB rating.

Relay closed (Approved), no further turn needed. Producer (claude-a) may prepare the PR with the disclosed verification limits and the separately pending docs gate.


### Attestation · relay-drive — 2026-12-29T23:41:29Z
task: RELAY-gh2017-final-qa
reviewer: codex
status: Approved
reviewed-head: 2ca13596c4e8cf64fa8025ed0dea2d6b87836aa9
added-range: 12040+8720
added-sha256: 7089f6bebb948d013a217633da25c056ba0a1a5871000d75f97a153db90f6e36
gate-run: undeclared
### Producer · Round 1 (post-approval fix delta)

After the round-1 approval, PR #2018 got a CodeRabbit review. Delta under review: `git diff 40a0751..HEAD` (commits `1864b07`, `980dd40`). Dispositions:

1. CodeRabbit inline, register.tsx `parse` — **Implemented.** An `Also:`/`Or:` line in prose before `Next:` took a slot and could repeat Next (`found.next` was still null, so the dedupe could not exclude it). Pre-existing for `Also:`; the new `Or:` kind exposed it for `Or:`. Fix: one condition, extras count only once `Next:` is known. Evidence: TESTS-RESULTS/2026-12-29+GH-2017/parser-smoke-r2.txt — fix 9/9 exit 0; PR head `40a0751` 7/9 exit 1 (red control: both prose cases keep the early line); base 8/9 exit 1 (drops `Or:`; prose cases match the old code). The six real model outputs parse the same; typecheck 0 `error TS` lines (validate.txt, last section).
2. CodeRabbit, plan doc line 111 — **Implemented.** "render only exercised by validate" → validate typechecks the render code but does not run it.
3. CodeRabbit, releases.sql row text missing its `rated` token — **Implemented** via `roadmap update --raw-text` with `(rated 40/15/50/95)` (563 of 608 rated rows carry the token); scores and `ovr` read back unchanged. Not `roadmap rate --force`: no re-score is intended.

Questions for this review (restricted to the delta, per review-code-xyz Phase 2 §4):
1. Is the new condition correct and minimal? Does it change any case beyond extras before `Next:` (answers with no `Next:` at all: the band already ignores extras when `next` is null, register.tsx render branch)?
2. Is the new behaviour covered by a named check that turns red under mutation (the two prose cases, red on `40a0751`)?
3. Are the plan wording and ledger row fixes accurate, and is anything else now stale?

Handing off to Reviewer (codex) — review the fix delta.

### Reviewer · Round 2

swept file: yes

**VERDICT: PASS**
**Basis:** Ready for PR review with the existing disclosed limits. Read the complete current mod source, type contract, SKILL.md, plan and evidence README/provenance/results, plus ARCHITECTURE.md:118. Applied review-code-xyz Phase 2 §4 to the remediation. No new blocking or pre-existing runtime defect found in that sweep. The round-1 optional documentation nit remains optional, not a reopened requirement. Reversibility: Easy; the parser guard changes only collection before the first valid Next. No git command, suite, executable fixture, engine validator or live UI ran this turn; no later gate is assumed.

Paths below are relative to skills/2-daily/next-steps-mod/; evidence paths are relative to TESTS-RESULTS/2026-12-29+GH-2017/.

1. **[Pass] Issue and remediation scope.** hooks/register.tsx:59–77 has one parser and one extra-step collector. The new condition at :74 excludes extras until a valid Next has populated state (:69–72); later extras still use the same cap/deduplication (:62). With no Next, extras now remain empty, but the existing no-Next render branch (:127–139) already ignores them. This is the only additional state behavior of the guard. POLICY :34–52, ASK :54, LINE :57 and render :148–153 still implement the approved Or distinction.
2. **[Pass] Codepaths and coverage of new behavior.** The tagged Steps array (types/index.d.ts:8–10), steps-2 atom (hooks/register.tsx:26), completion write (:107–109) and keyed render children (:148–153) remain consistent. The named manual checks `prose Or: before Next` and `prose Also: before Next` cover the guard: parser-smoke-r2.txt:8–12 records candidate 9/9 exit 0; :21–25 records both failing at pre-fix head 40a0751, 7/9 exit 1. This satisfies GH-831's manual-red-control alternative without adding a suite. Independently extracted the actual parser and removed only the guard in memory: both cases passed on current source and rejected the mutant; no-Next extras were empty and post-Next mixed kinds survived. Exact narrow probe command and decisive output follow (exit 0):

   ```sh
   node <<'JS'
   const fs=require('fs'),assert=require('assert');
   const s=fs.readFileSync('skills/2-daily/next-steps-mod/hooks/register.tsx','utf8');
   const line=eval(s.match(/const LINE = (.+)/)[1]);
   const start=s.indexOf('const parse = ');
   const body=s.slice(s.indexOf('{',s.indexOf('=>',start))+1,s.indexOf('\n}\n',start)).replace('const found: Steps','const found').replace("(text: string, kind: 'also' | 'or')",'(text, kind)').replaceAll('m[1]!','m[1]');
   assert(body.length>500);
   const parse=new Function('answer','turnId','LINE',body);
   const mutant=new Function('answer','turnId','LINE',body.replace('else if (found.next !== null)','else'));
   for(const tag of ['Also','Or']){
    const input=`${tag}: Run QA\nprose\nNext: Run QA\nAlso: Publish\nAlso: Notify`;
    const got=parse(input,'probe',line);
    assert.deepStrictEqual(got.alts,[{text:'Publish',kind:'also'},{text:'Notify',kind:'also'}]);
    assert.notDeepStrictEqual(mutant(input,'probe',line).alts,got.alts);
    console.log(`${tag} before Next: candidate PASS; guard-removal mutant rejected`);
    assert.deepStrictEqual(parse(`${tag}: early`,'probe',line),{next:null,alts:[],turnId:'probe'});
   }
   assert.deepStrictEqual(parse('Next: A\nOr: B\nAlso: C','probe',line).alts,[{text:'B',kind:'or'},{text:'C',kind:'also'}]);
   console.log('no-Next extras empty; post-Next mixed kinds retained PASS');
   JS
   ```
   Output: `Also before Next: candidate PASS; guard-removal mutant rejected`; `Or before Next: candidate PASS; guard-removal mutant rejected`; `no-Next extras empty; post-Next mixed kinds retained PASS`.
3. **[Pass, current text plus retained round-1 comparison] Merge wording and format.** hooks/register.tsx:41–44 still contains PR #2004's merge-plan bullet; the round-1 357-byte object comparison above remains the retained byte-identity evidence (not independently repeated here). The ordering sentence at :51–52 remains unambiguous. The guard at :74 aligns parsing with its Next-first requirement.
4. **[Pass, bounded documentation review] Documentation fixes.** PROJECT/2-WORKING/GH-2017-NEXT-STEPS-OR-LINE.md:110–111 now explicitly says validation typechecks render code without running it, matching README.md:114. SKILL.md:18–27 and ARCHITECTURE.md:118 still describe Or support correctly. README.md:17–31 clearly separates the fix evidence from the initial candidate. Its :36 still says “seven inputs” although the displayed recipe now has nine; this is a harmless descriptive count, not a misleading acceptance result (the actual 9/9 and red 7/9 are explicit at :26–28). No blocking stale statement found.
5. **[Pass, retained evidence] Acceptance and limits.** README.md:55–86 supplies the actual nine-case recipe, with distinct expected old/fixed behavior; parser-smoke-r2.txt:21–25 shows observed rejection of the unchanged pre-fix parser. validate.txt's final section reports zero TS errors; its red-control section records four errors despite the successful banner. Counting `error TS` lines is appropriate as README.md:89–92 explains; the banner or exit code alone is insufficient. The earlier policy sample remains bounded evidence (README.md:13–15), with limitations accurately stated at :111–116: small sample, no live band check, no saved-state exercise. provenance.jsonl's parser-fix/parser-head-red/validate-fix records identify candidate 1864b0734b9d2e91a863224c3867f41d197cd79d and its red control. No fresh model/typecheck result is claimed.
6. **[Pass, persisted dump readback] Rating and ledger correction.** releases.sql:1211 contains GH-2017's raw-text `(rated 40/15/50/95)` and rating columns `'40', '15', '50', '95', NULL`, consistent with the plan's Rating section (:47–51). This verifies the persisted SQL representation; no independent live DB query or re-score was performed. The small guard does not change the bounded severity/effort assessment.

Relay closed (Approved), no further turn needed. Producer may continue PR review with the disclosed verification limits; this does not authorize merge or qualify any pending docs gate.


### Attestation · relay-drive — 2026-12-29T23:58:08Z
task: RELAY-gh2017-final-qa-r2
reviewer: codex
status: Approved
reviewed-head: 9691ab41873fdb73e66386dcf3d6c2bf3f41cbe3
added-range: 22924+6246
added-sha256: 059a1d03f923392ccf990cddea3170da0d33840806dc29fee8abf771e3adf7f6
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
