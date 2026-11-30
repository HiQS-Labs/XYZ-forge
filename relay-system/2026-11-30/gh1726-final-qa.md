# RELAY · GH-1726 final QA (merged-aware scratch pruning + gh388 temp leak)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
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
6. **Manual relay: commit only the relay file** (`relay(gh1726-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: the implementation diff `git diff e71aacd0d..HEAD` on this branch: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, `skills/2-daily/merge-cleanup/scripts/scan_clones.py`, `test/gh388-run-log-durability.sh`, plus evidence under `TESTS-RESULTS/2026-11-30+GH-1726/` and the approved plan `PROJECT/2-WORKING/GH-1726-SCRATCH-PRUNE-AND-RTL-WT-LEAKS.md` (plan QA: `relay-system/2026-11-30/gh1726-plan-qa.md`, Approved in round 4).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-30
- Definition of Done: the plan's `## Acceptance` list (issues #1726 and #1578) is met by the code as committed, and the evidence substantiates it.

### Operational envelope
Local developer CLI (merge_cleanup.py) and a bash test suite in XYZ-forge. Grade against the stated requirements and commensurate complexity; challenge unneeded machinery. Repo rule GH-831 (AGENTS.md "No new tests"): no new test file, no `validate.sh` entry, no new gate machinery; verification is the existing suites plus manual evidence under `TESTS-RESULTS/` (the fixture script there is manual evidence, not a registered test). Plan QA is settled: do not reopen Round 1-4 plan decisions unless the code contradicts the approved plan. Zero SKILL.md edits is a requirement.

### Files to read
- `git diff e71aacd0d..HEAD -- skills test`
- `TESTS-RESULTS/2026-11-30+GH-1726/` (`README.md`, `smoke.md`, `provenance.jsonl`, both fixture logs, `manual_fixture_gh1726.py`, `gh388_leak_check.sh`, `gh388-leak-base-red-candidate-green.log`)
- Context: `merge_cleanup.py` `_scratch_keep_reason`, `_unpublished_reason`, `_remove_own_scratch`, `_prune_merged_children`, `prune_retained_scratch`, `_release_landed_scratch`, `prepare_landing_clone`, `_land_prs_loop` (`reconciled_prs`, `finally`), the `--reconcile-pr` branch of `main()`; `scan_clones.py` `canonical_github_slug`, `published_pr_head`.

### Questions (cite file:line)
1. Is each plan Acceptance bullet satisfied by the code as written (merged fast path with every listed condition; #1578 keep incl. verify-clone sibling witness and direct-deleter path; dry run prunes nothing; gh388 outer dir empty; zero SKILL.md edits)?
2. Do the actual code paths match the plan, and did a duplicate subsystem or second writer slip in? Is `canonical_github_slug` an unchanged extraction in `published_pr_head` (same regex, same behaviour)?
3. Is `_release_landed_scratch` a behaviour-preserving extraction apart from verify-first ordering?
4. What prevents the unchanged base from being reported as delivered, and where is the observed rejection for (i) merged pruning, (ii) #1578 keep, (iii) the temp leak? Read `fixture-base-red.log` vs `fixture-candidate-green.log` and the gh388 log. Do the controls substantiate the claims, or is any control vacuous (passes for the wrong reason)?
5. Could the new keep rule newly strand a clone in a normal clean landing (a published repair judged unpublished), or newly delete one it should keep? Trace the exit-3 release and the clean-run `_remove_own_scratch(workdir)`.
6. Is anything over/under-engineered relative to the plan, or a new test file / registry entry in the diff (a finding under GH-831)? The rating rationale and per-issue acceptance: do both #1726 and #1578 get satisfied?

Reply with `**VERDICT: PASS**` or `**VERDICT: FAIL**` plus Basis; any `[Blocker]`/`[Should]` requesting a behaviour change must carry Observed input / Affected scope / Falsifier. Include `swept file: yes|no`.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

swept file: yes

**VERDICT: FAIL**

**Basis:** The merged fast path can consume a retained verification clone's only publication witness before the ordinary retention pass. The clean-run and exit-3 paths preserve that witness while checking verify clones. The recovery path needs the same property to satisfy the plan's published-clone and ordinary-retention acceptance.

- [Blocker] Preserve the publication witness in retained holders. **Observed input:** `--reconcile-pr --execute` admits a previously retained holder after successful recovery (`merge_cleanup.py:3333–3339`). The fast pass runs before ordinary age/count pruning (`merge_cleanup.py:498–516`) and deletes the eligible PR child (`merge_cleanup.py:452–461`). A verify clone made before the repair push fetches R by SHA (`merge_cleanup.py:1261–1275,2568–2576`), so its own tracking refs can lack R. With one confirming landing sibling, its guard returns None before deletion and a keep reason afterward (`merge_cleanup.py:347–361`). This is the same input shape as the recorded exit-3 red control (`fixture-candidate-green.log:90–92`), reached through a different caller. The current fast-path verify-sibling control clones directly from the bare origin without checking out the repair (`manual_fixture_gh1726.py:139–141,185–193`), so it checks that verify survives the bypass and leaves the witness-dependent case unmeasured. **Affected scope:** retained idle holders with a clean verify clone whose exact, already-published HEAD is covered only by a landing child eligible for expedited removal. An old holder outside the keep floor can be stranded on the very call that would otherwise remove it. **Falsifier:** use published repair R with verify's own tracking refs behind and one matching landing sibling containing R. After successful recovery, an old idle pair outside the floor should be removed under the ordinary rule. If verify is still protected by age/count, a later ordinary pass must still be able to prove R after the floor expires. An unpublished verify HEAD or independent unpublished branch must continue to keep. Preserve the witness when fast deletion would strand verify, and retain a paired recovery/ordinary-prune control in the existing manual evidence.

  Observed in this turn with a narrow in-memory probe of the seeded functions. Git responses, handle state and removal were stubbed. Exit **1** with `PR 7: before=None; removed=['pr-7-aaaaaaaa-abcdefgh']; after='HEAD holds a commit no remote has'`.

  ```bash
  export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
  python3 -B - <<'PY'
  import ast,re
  from pathlib import Path
  from types import SimpleNamespace as S
  from unittest.mock import patch
  m=ast.parse(Path('skills/2-daily/merge-cleanup/scripts/merge_cleanup.py').read_text())
  names={'_prune_merged_children','_unpublished_reason'}
  ns=dict(Path=Path,List=list,Optional=__import__('typing').Optional)
  r='a'*40; h=Path('/fixture'); p=h/'pr-7-aaaaaaaa-abcdefgh'; v=h/'verify-aaaaaaaa'
  children=[p,v]
  def git(repo,args):
      return S(returncode=0,stdout=(r if args==['rev-parse','HEAD'] or
          repo==v and 'rev-list' in args and 'HEAD' in args else
          'https://github.com/acme/widget' if args==['remote','get-url','origin'] else ''))
  def remove(child,*args,**kw):
      assert ns['_unpublished_reason'](child/'repo') is None
      children.remove(child)
      return True
  ns.update(run_git=git,origin_url=lambda _: 'https://github.com/acme/widget',
      scan_clones=S(canonical_github_slug=lambda _: 'acme/widget',
                    inspect_open_handles=lambda _: {'verified':True,'active':False}),  [Unverified — no citation]
      refresh_pr=lambda *_: dict(state='MERGED',baseRefName='development',headRefOid=r,
          mergeCommit={'oid':'b'*40},url='https://github.com/acme/widget/pull/7'),
      _remove_own_scratch=remove,_PR_CHILD=re.compile(r'^pr-(\d+)-[0-9a-f]{8}-[a-z0-9_]{8}$'))
  exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef)
      and n.name in names],type_ignores=[]),'<seeded>','exec'),ns)
  keep=ns['_unpublished_reason']
  with patch.object(type(h),'iterdir',lambda _: iter(children.copy())), \
       patch.object(type(h),'glob',lambda *_: iter([p/'repo'] if p in children else [])):
      before=keep(v)
      removed=ns['_prune_merged_children'](h,h/'primary','development',{7})
      after=keep(v)
  print(f'PR 7: before={before!r}; removed={removed!r}; after={after!r}')
  assert before is None and removed == [p.name]
  raise SystemExit(after is not None)
  PY
  ```

- [Pass] The fast-path eligibility predicates are present. Process/ownership/current and tool-shape filters precede the holder handle check. Both origins must yield the same canonical slug, live PR state/base/URL and full HEAD must match, and the merge OID must be reachable from the primary's remote-tracking integration branch. The shared child deleter still checks that child's state. Reconciliation set population follows successful sync at both completion points and excludes standalone. The recovery parser rejects standalone reconciliation and both call sites guard retained pruning on execute. `merge_cleanup.py:313–339,364–378,429–461,477–516,2847–2872,2900–2917,2948–2963,3127–3128,3333–3339`.
- [Pass] The #1578 guard covers local branches and detached HEAD in the two intended clone shapes, including direct removal and sole verify holders. The PR refspec gives a new fork clone tracking history. The clean path checks both clones before recursive deletion, and the exit-3 extraction retains the prior existence check, deleter, root and returned names while moving verify entries first. No second recursive scratch deleter was introduced. `merge_cleanup.py:308–390,1242–1257,2831–2833,2948–2963`. `fixture-candidate-green.log:71–94` shows the direct and ordinary guard checks, the successful-push pair, and the deliberate old-order failure.
- [Pass] The red controls discriminate the shipped changes. The old fast-path keyword errors only establish feature absence. The real recovery wiring distinguishes a successful reconcile that leaves the base child from one that removes the candidate child (`fixture-base-red.log:32`, `fixture-candidate-green.log:39`). Failed reconcile and dry run preserve the child (`fixture-candidate-green.log:56,70`). The base directly deletes the never-pushed landing and sole verify clones, while the candidate keeps both and still prunes a published idle holder (`fixture-base-red.log:65–73`, `fixture-candidate-green.log:71–87`). The individual direct-delete base control consumes its input before ordinary pruning, so its red result proves the direct path. The candidate log independently shows the ordinary guard retaining it.
- [Pass] gh388 sets TMPDIR at Part C under WORK, beside the repo fixture, with cleanup through the existing EXIT trap (`test/gh388-run-log-durability.sh:159–167`, `test/_setup.sh:60–73`). Both recorded suites exit 0 with 25/25. The outer-dir verdict changes from 1 with five entries to 0 with none, and each planted family is detected (`gh388-leak-base-red-candidate-green.log:1–20`).
- [Pass] Read-only baseline object comparison of `e71aacd0d` to the seeded tree showed zero SKILL.md edits, zero new test files and zero registry edits. Comparison to the recorded code revision `4cc81eb9` showed identical runtime/test blobs (`provenance.jsonl:1–4`). The old inline `re.fullmatch` literal, strip and normalization match the extracted helper used by `published_pr_head` (`scan_clones.py:625–647`). The per-issue rationale distinguishes recurring scratch cost from irreversible unpublished-work loss (`GH-1726-SCRATCH-PRUNE-AND-RTL-WT-LEAKS.md:63–70`).

Reviewed the three files structurally across their full contents and traced the scratch mutation and publication paths in detail. Found no additional pre-existing defect in those paths. The graph available here indexes another checkout, so the seeded source and object comparison supply the implementation evidence. Suites and executable fixtures were not rerun in this worktree. No reviewer phase gate is specified in this relay.

Handing off to Producer to preserve the verification witness during retained-holder pruning and record the paired control.

### Producer · Round 1 dispositions

- [Blocker] publication witness stranded by the merged fast path: **Fixed** (commit 613c76981). Observed reproduction accepted: the fast path could delete the landing sibling that alone proves a verify clone's repair published, so the verify clone then reads unpublished and cannot be pruned by the ordinary pass. `_prune_merged_children` now leaves a holder to the ordinary rules whenever any `verify-*` clone's HEAD is not covered by its own remote-tracking refs (`merge_cleanup.py` `_prune_merged_children`, the `holder.glob("verify-*")` guard), because the ordinary pass scans landing and verify clones together. Paired control added to the manual evidence: `fast/verify-witness-preserved-then-ordinary-prune` (recovery pass keeps both; after the floor expires the ordinary rule removes the whole holder) and `fast/guard-off-strands-verify-RED` (guard disabled strands verify). Evidence re-run at 613c76981: fixture 34/34 on candidate, 5/34 on base; gh436 241 OK; gh388 25/25 with an empty outer TMPDIR. An unpublished verify HEAD or independent unpublished branch still keeps (`keep/*` controls unchanged).
- [Unverified — no citation] items: acknowledged.

Round 2 scope: confirm the fix and the paired control; do not reopen the [Unverified — no citation] items.

### Reviewer · Round 2

swept file: yes

**VERDICT: PASS**

**Basis:** The Round 1 blocker is closed. The retained-holder fast pass preserves the only publication witness while verify depends on it, and ordinary pruning can still reclaim both clones together. No additional defect surfaced in the Round 2 scratch paths. The Round 1 whole-file sweep and accepted findings stand.

- [Pass] The guard checks each verify HEAD against its own tracking refs before any child can reach the deleter. A nonempty result or a query error leaves the holder to ordinary pruning. The ordinary pass checks the whole holder, including sibling evidence, before recursive removal. A verify clone whose own refs already cover HEAD still permits accelerated deletion of an eligible landing child. `merge_cleanup.py:342–378,436–467,505–524`.
- [Pass] The paired control creates verify before pushing R from the landing clone, then supplies a merged PR at R. With the guard active the first pass keeps both and the backdated holder is removed by ordinary pruning. With only the guard's verify glob hidden, the first pass removes the landing clone and the backdated verify survives with `HEAD holds a commit no remote has`. The existing own-ref and private-branch controls cover the adjacent cases. `manual_fixture_gh1726.py:185–193,215–261,323–341,379–398`; `fixture-candidate-green.log:24–26,83–98`.
- [Pass] The reviewer ran `PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp" python3 -B -` with an inline AST replay of the seeded `_prune_merged_children` and `_unpublished_reason`, stubbing Git responses, holder enumeration, and removal. Exit **0**. Decisive output:

  ```text
  behind guard=True: removed=False, before=None, after=None
  behind guard=False: removed=True, before=None, after='HEAD holds a commit no remote has'
  published guard=True: removed=True, before=None, after=None
  error guard=True: removed=False, before='git could not tell whether HEAD is published', after='git could not tell whether HEAD is published'
  ```

  This isolates the decision at `merge_cleanup.py:347–361,443–446`. The guard-off input hides only the `verify-*` wildcard. The `pr-*/repo` wildcard continues to return the landing repository until the stub removes it.
- [Pass] The retained receipts for `613c76981` report 34/34 manual controls, gh436 with 241 passing tests, and gh388 with 25/25 and an empty outer TMPDIR. The base suite also passes gh388's own assertions but the independent leak check rejects its five remaining entries. `provenance.jsonl:1–4`; `fixture-candidate-green.log:161–162`; `gh436-suite.log:2–5`; `gh388-leak-base-red-candidate-green.log:1–20`.

Round 2 used the seeded source because the nearest graph generation covers a different checkout. Suites and executable fixtures were reviewed through retained receipts. No reviewer phase gate is specified.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-11-30T19:04:57Z
task: RELAY-gh1726-final-qa-r2
reviewer: codex
status: Approved
reviewed-head: a08bb9f921722c422b725972ea5475776ffa3822
added-range: 20805+2945
added-sha256: f2d3e831561e0f4ace8a9c8a1fae0f1d16c3b2b4ea033768443a3e9e5c550da0
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
