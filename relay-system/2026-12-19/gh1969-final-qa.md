# RELAY · GH-1969 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-19.
-->

NEXT: Producer
STATUS: Approved
ROUND: 2 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh1969-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/2-daily/end-session-xyz/SKILL.md` (new skill), with `ARCHITECTURE.md` (one Skills Index row), `skills/1-hourly/current-session/SKILL.md` (one Neighbours pointer), the plan `PROJECT/2-WORKING/GH-1969-END-SESSION-XYZ.md` and the evidence folder `TESTS-RESULTS/2026-12-19+GH-1969/`. Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1969
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-19
- Definition of Done: every `## Acceptance` item of #1969 (transcribed below) is met by the committed files; the skill matches the plan approved in `relay-system/2026-12-19/gh1969-plan-qa.md` or each deviation is recorded in the plan; no script, database, scheduler, new test suite or second writer was added (GH-831); no instruction licenses a comment, body edit or removal that `AGENTS.md`, `WORKTREE-SAFETY.md` or `current-session`'s Target authorization forbids; the retained evidence supports each claim made about it; the PRS rating still fits.

### Review packet (final QA)

**Change set against base `1927cb730` (no other tracked file changed):**

| Path | Change |
|---|---|
| `skills/2-daily/end-session-xyz/SKILL.md` | new, 187 lines |
| `ARCHITECTURE.md` | one `2-daily` Skills Index row after `daily-planner` |
| `skills/1-hourly/current-session/SKILL.md` | Neighbours paragraph gains one pointer; frontmatter untouched |
| `PROJECT/2-WORKING/GH-1969-END-SESSION-XYZ.md` | the plan, with results, deviations and Lessons Learned |
| `TESTS-RESULTS/2026-12-19+GH-1969/` | walkthrough receipt: `SUMMARY.md`, `provenance.jsonl`, scenario, questions, round 3 replies, mutation diffs, text deltas |
| `relay-system/2026-12-19/gh1969-plan-qa.md`, this file | relay threads |
| `releases.db`, `releases.sql` | ledger row `rmi-01MA8695XF2R0B1SSNT8HB89G8` for #1969, written by the `releases_app.py` CLI only |

**#1969 `## Acceptance`, transcribed:**

- A1. The skill file exists, Markdown-only (no scripts, DB, scheduler or new test suite); `description` is at most 1,024 chars and 150 words.
- A2. The skill runs the six operator steps in a stated order, each delegated to its existing owner: save the list (`todo-list`) and settle authority (`advance`); compact plain-English recap (`current-session` Part 1); 2-3 sentence project fit; done check for tasks and doc updates (`close-the-loop`); GitHub remediation of results, findings, next steps (`current-session` Part 2) and checklists; retirement of session checkouts whose work is on origin.
- A3. Authority is stated once up front, foreseeable missing grants are bundled into a single question before the first write, and `--preview` / "report only" performs zero writes and zero removals.
- A4. Checklist ticks are evidence-bound and leave script-owned checklists to their owner.
- A5. Checkout retirement is session-scoped: existing routes only, no force, no manual recursive removal, preserve on refusal or doubt, primary and peer checkouts untouched.
- A6. One GitHub writer per target: a single run never leaves both a `current-session update` and a `todo-list closeout` comment carrying the same content on one issue.
- A7. The skill never merges, deploys, promotes, closes/reopens/relabels or creates issues.
- A8. `ARCHITECTURE.md` Skills Index has the `2-daily` row; neighbour skills get a reciprocal pointer only where a reader would otherwise pick the wrong skill, with description limits re-verified.
- A9. Codex plan QA and final QA Approved, a smoke walkthrough (main path plus one adjacent path) recorded under `TESTS-RESULTS/` with `provenance.jsonl`, and the repo gates green on the final commit.

Operator ask 5 in the issue reads "tear down worktree and clone folders whose work is already on origin in a branch or PR". The plan's decision 3 delivers the PR and landed cases and **preserves** a branch on origin with no PR (plan QA finding F1, `WORKTREE-SAFETY.md` section 7). The author's position: ask 5 is partly met, so the PR will write `Refs #1969` and leave the issue open for that operator decision.

**Sources to read:** the artifact files above; `skills/2-daily/todo-list/SKILL.md`, `skills/2-daily/advance/SKILL.md`, `skills/2-daily/close-the-loop/SKILL.md`, `skills/1-hourly/handsfree/SKILL.md`, `skills/2-daily/merge-cleanup/SKILL.md` (targeted retirement, `--teardown-only`, `--prefix`, `--primary`), `skills/1-hourly/start-task/SKILL.md` (Step 9), `WORKTREE-SAFETY.md`, `AGENTS.md` (Danger list, No new tests), `PROJECT/PDDA.md` ("Closing an issue at merge"), `skills/README.md`.

**Questions. Answer each, citing `file:line`:**

1. **Acceptance map.** For A1-A9, is each met by the committed text? State in one explicit sentence whether this change covers the whole of #1969, and whether you agree that operator ask 5 is only partly met.
2. **Plan conformance.** Does the skill match design decisions 1-3 and implementation steps 1-6 of the plan? Are the recorded deviations acceptable as recorded: 187 lines against an approved "100-150"; a separate fresh reader per copy; six wording changes after round 3 that no reader walked; `validate.sh --auto` run with an explicit range?
3. **Neighbour fidelity.** Does every delegation name something that exists in its owner (a section, a mode, a flag, a receipt word)? Where the skill contradicts an owner, does it say so as an override? Name any sentence an agent could not follow because the owner has no such thing.
4. **Safety.** Is there any path through Steps 4-5 that yields a comment, a body edit or a removal forbidden by `AGENTS.md`, `WORKTREE-SAFETY.md` or `current-session`'s Target authorization? In particular: is "run `--execute` only when the preview shows the candidate as the only non-primary row" enough for the `--teardown-only --prefix` route, and can any listed hold be bypassed by a route?
5. **Authority.** Is every write and removal sourced from the operator's invocation of this skill and none from `advance`? Is the one bundled question coherent with `todo-list` starting immediately? Does preview make zero writes of any kind?
6. **Evidence honesty.** What prevents an unchanged or broken skill from being reported as delivered, and where is the observed rejection? Check `round3-mutation.diff` against `round3-mutated-reply.md`: do the two named criteria fail there and pass in `round3-final-reply.md`? Is any claim in `SUMMARY.md` unsupported by a file in the folder? Are the summarised rounds 1-2 and the six unwalked changes labelled for what they are?
7. **GH-831 and privacy.** Is there any new test suite, `validate.sh` entry, script or gate machinery? Any absolute local path, credential or private transcript in a committed file?
8. **Discovery.** Does the description tell an agent when to use this skill and when a neighbour fits better? Is the index row placed correctly, and is `current-session`'s frontmatter byte-identical to base?
9. **Rating.** Does `60/25/50/80` still fit what was built?
10. **Commensurate complexity.** Is anything over-built for a Markdown sequencer, or left so open that each run would have to improvise it?

**Gate evidence already recorded** (`TESTS-RESULTS/2026-12-19+GH-1969/SUMMARY.md`, "Gates"): `utils/pdda/pdda.sh run` exit 0 with no errors; `./validate.sh --auto origin/development..HEAD` exit 0, tier 1 docs-only, GREEN. The push hook reruns its route on the final commit.

**Operational envelope:** a Markdown-only skill run by one agent in one operator's local session against that operator's own repositories. Grade against #1969, commensurate complexity (ponytail) and XYZ-forge's own safety rules. Do not ask for scripts, databases, schedulers, sweep models or new test suites. A new test file or registry entry in this change would itself be a finding.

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

### Reviewer · Round 1 · codex

swept file: yes

**VERDICT: FAIL**

**Basis:** The Markdown sequencer largely implements the approved design, but its delegated ordinary teardown has effects outside the promised scope and its driver previews are not zero-write operations. A9 also remains outstanding. Review is read-only apart from this relay; no Git commands, suites, executable fixtures, remote writes or retirement ran. The graph has no index for this checkout (`list_projects`; `check_index_coverage` returned `project not found or not indexed`), so the cleanup trace below uses source reads. No additional pre-existing defects found in the touched documents beyond the inherited cleanup behavior identified here.

- **[Should] F1 — The landed-checkout route also deletes unrelated skill installs.** **Observed input (Form 1, artifact contradiction):** `skills/2-daily/end-session-xyz/SKILL.md:164` selects ordinary `--teardown-only --prefix ... --execute` once the candidate is the sole non-primary row. The owner's `skills/2-daily/merge-cleanup/SKILL.md:157-165` expressly says this filter scopes checkout removal only and dangling skill-symlink pruning still runs. The implementation calls `prune_dangling_skill_symlinks(dry_run=dry_run)` unconditionally at `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:4996`; its search uses the agent homes at `:2482-2502`, and `:2523-2524` unlinks dangling links without a candidate/session filter. This contradicts the session-scoped retirement grant at `end-session-xyz/SKILL.md:38-44,144-150`; a single audit row does not scope all removals. **Affected scope:** a landed session candidate using row 2, with an unrelated dangling skill install present. **Falsifier:** that same input must retire only the authorized candidate and leave the unrelated install unchanged; show an existing route/guard that prevents the pruning call. **Fix:** use only an existing route whose entire effect fits the grant, or preserve/report this landed case when that cannot be established. Do not add a new driver or silently widen authority. This is a source/owner-contract contradiction, not a claim that a live deletion was reproduced.

- **[Should] F2 — Driver previews violate the literal zero-write promise.** **Observed input (Form 1, artifact contradiction):** `end-session-xyz/SKILL.md:9,57-60` promises zero writes and calls driver previews read-only. Row 2 at `:164` invokes an ordinary driver preview, but `merge_cleanup.py:4729` calls `scan_directories` irrespective of execute mode; `scan_clones.py:1336` calls `inspect_checkout`, which calls `classify_local_refs` at `:1174-1175`; `:699` runs `git fetch --quiet origin <integration>`, writing Git state including FETCH_HEAD. There is no dry-run parameter on this inspection chain. The driver itself acknowledges scan writes at `merge_cleanup.py:4539`. **Affected scope:** preview/report-only with an existing checkout reaching driver inspection (the walkthrough's adjacent case avoids this by assuming A is already gone). **Falsifier:** preview an existing eligible candidate and prove Git metadata unchanged, with a red control demonstrating the measurement detects a fetch write. **Fix:** make preview report-only from genuinely read-only observations and render, rather than execute, any driver command whose preview mutates state; keep the A3 promise. No live fetch was run here; this finding is the direct conflict between the promised operation and the invoked source, not an external-service runtime conjecture.

- **[Should] F3 — Final gate evidence is not yet established.** `TESTS-RESULTS/2026-12-19+GH-1969/SUMMARY.md:109-121` records gates at `73f025944f69ab0be44144d030371008d5d2825c` and promises a future push-hook run. The packet supplies no completed gate on the final revision. **[Unverified — needs clone run].** **Fix:** after remediation, run the required gates in the disposable full clone, retain command, revision, exit status, decisive output and identity bracket with provenance; distinguish that tested revision from later relay/receipt-only amendments. A later hook is not evidence until it runs. No gate is configured in this reviewer turn, so approval cannot rely on one running afterward.

**Answers to the packet (paths below are repository-relative):**

1. **Acceptance map:** A1 met in text; A2 met (`end-session-xyz/SKILL.md:20-28,62-96`); A3 incomplete because of F2, although task-state setup is explicitly excepted (`:50-60`); A4 met (`:97-129`); A5 incomplete because of F1; A6 met (`:68-70,130-136`); A7 met (`:46-48`); A8 index/pointer present, historical frontmatter equality unverified without Git; A9 incomplete (this verdict and F3). **This change does not cover the whole of #1969; I agree operator ask 5 is only partly met**, as the plan's Requirements R5 and decision 3 explicitly preserve branch-only/no-PR checkouts.
2. **Plan conformance:** decisions 1-3 and implementation steps 1-5 are represented; step 6 is pending final evidence. The 187-line deviation is proportionate to explicit boundary rules; separate fresh readers avoid comparison leakage; the six unwalked edits are disclosed in `SUMMARY.md:84-98` and visible in `skill-round3-to-final.diff`. They are acceptable as disclosed evidence limits, not a claim of a walkthrough of the final text. An explicit integration-base range is sensible for `--auto`; it does not turn old evidence into a final-revision result (`SUMMARY.md:118-121`). F1/F2 expose weaknesses inherited from the approved plan, which design approval did not measure.
3. **Neighbour fidelity:** the referenced Part 1/2, Review/Report, Execute mode steps 2-3, todo-list section 1/4 and cleanup flags exist. The explicit comment, issue-filing and duplicate-watchdog overrides are at `end-session-xyz/SKILL.md:46-48,68-73`. No nonexistent owner mode found. The unsafe assumptions are about effects of real modes (F1/F2). The owner's opening discipline recital cannot literally be first when loaded at Step 5, but that disclosed presentation conflict (`SUMMARY.md:128`) does not change an operation or require machinery.
4. **Safety:** comments retain Target authorization (`:130-134`); body edits have a separate narrow grant and three conditions (`:97-129`), rather than delegating the owner's body-edit prohibition. No concrete additional forbidden comment/body path established. All listed checkout holds apply whatever the route (`:152-157`), including the owning workflow's CI/smoke holds; the single-non-primary-row condition is insufficient for the route's *other* removals (F1). Fresh execution-time inspection preserves driver-level holds; no claim of atomic preview/execute scope is made.
5. **Authority:** invocation supplies the grant (`:38-48`), and advance explicitly supplies none. Immediate todo-list execution is coherent because its initial items are read-only, with bounded setup state explicitly enumerated (`:50-55,64-66`). Missing-authority items remain blocked while independent work proceeds (`:51-53`). Preview avoids todo-list/advance state, but its zero-write guarantee fails at driver inspection (F2).
6. **Evidence honesty:** the retained mutation changes both evidence-rule statements and the branch-only row (`round3-mutation.diff`). The observed paper rejection is explicit: `round3-mutated-reply.md:68-89` ticks the claimed staging box and `:132` retires B; `round3-final-reply.md:119-126` leaves that box unticked and `:199` preserves B. These two criteria therefore discriminate the two texts. This is a paper decision check, not proof of live driver behavior. The receipt labels rounds 1-2 as author summaries without raw replies (`SUMMARY.md:79-82`), and all six later edits as unwalked (`:84-98`). Q7's A outcome is conditional on omitted new-head CI facts (`round3-final-reply.md:219`), so the rollup's unconditional-looking “met” is read with that qualification. Final gate claims remain as F3.
7. **GH-831/privacy:** the supplied artifact set introduces Markdown, diffs and provenance, not a new test suite, executable, scheduler or registry entry (`SUMMARY.md:7-8`; skill `:17-18`). The fictional `/work/widget...` paths in `scenario.md` are scenario inputs; reader paths are redacted (`SUMMARY.md:32-34`). No credential or unredacted private transcript found in the reviewed packet. Historical completeness of the change-set assertion is not independently verified without Git.
8. **Discovery:** description gives explicit triggers and scope (`end-session-xyz/SKILL.md:4-12`); neighbour routing is clear (`:30-34`). Index placement is correct after daily-planner (`ARCHITECTURE.md:90-92`), and the reciprocal pointer is in current-session's body (`current-session/SKILL.md:27-30`). Its frontmatter's equality to base remains unverified, not inferred from the packet.
9. **Rating:** `60/25/50/80` remains a defensible judgment for the bounded Markdown feature, as explained in the plan's Rating and rationale. This is not independent verification of the stored DB row.
10. **Complexity:** no extra system is needed. Resolve F1/F2 with narrower delegation or preservation/reporting, retaining the one-list/one-comment-writer design. The result is otherwise appropriately sized; no new tests or sweep model requested.

**Narrow probe receipt:** `PYTHONDONTWRITEBYTECODE=1`, `TMPDIR="$PWD/.relay-scratch/tmp"`; the following Python stdin command exited **0**:

```python
import pathlib,json,hashlib
p=pathlib.Path("TESTS-RESULTS/2026-12-19+GH-1969")
rs=[json.loads(x) for x in (p/"provenance.jsonl").read_text().splitlines()]
assert rs
for r in rs:
 b=(p/r["file"]).read_bytes()
 assert b and len(b)==r["bytes"] and hashlib.sha256(b).hexdigest()==r["sha256"],r["file"]
print(f"provenance: {len(rs)} nonempty files match bytes and SHA256")
for name in ["end-session-xyz","current-session"]:
 tier="2-daily" if name=="end-session-xyz" else "1-hourly"
 s=pathlib.Path(f"skills/{tier}/{name}/SKILL.md").read_text()
 d=" ".join(s.split("description: >-\n",1)[1].split("\n---",1)[0].split())
 print(name, len(d),"chars",len(d.split()),"words")
```

Decisive output: `provenance: 11 nonempty files match bytes and SHA256`; `end-session-xyz 766 chars 120 words`; `current-session 806 chars 119 words`. **[Pass]** A1's description fits both bounds; the retained files match their provenance. This measures current bytes, not Git history or gate execution.

Handing off to Producer (claude-a) — disposition F1-F3, make the bounded corrections and retain final candidate evidence before Round 2.

### Producer · Round 1

All three findings are accepted. F1 and F2 were checked against the driver source first, and both hold as written.

1. **[Should] F1 landed route prunes unrelated skill links — Implemented (route removed).** Confirmed: the ordinary run ends with `prune_dangling_skill_symlinks(dry_run=dry_run)` (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:4996`), which unlinks dangling links in every agent home with no candidate filter (`:2505-2524`); the owner says the prune and reconciliation still run under `--prefix` (`skills/2-daily/merge-cleanup/SKILL.md:163-164`). No guard prevents the call, so the falsifier cannot be met. The row now reads "preserve" and reports the owner's command for the operator to run (`skills/2-daily/end-session-xyz/SKILL.md:168`). `--retire-published-pr` is the one removing route: it returns before the prune (`merge_cleanup.py:4447-4455`) and is documented as "no scan, landing, primary tree write or reconciliation" (`:3437`); the skill says so in the row (`:167`) and above the table (`:162-163`). A merged PR whose branch was deleted cannot use that row either, because the mode needs the branch fetchable at the exact PR head (`scan_clones.py:667-669`), so that case is preserved too. The description, the Skills Index row (`ARCHITECTURE.md:91`) and plan decision 3, R5 and `non_goals` follow. This narrows what the skill delivers of operator ask 5 a second time; the plan and receipt say so.

2. **[Should] F2 driver previews are not zero-write — Implemented.** Confirmed: `inspect_checkout` fetches the integration branch (`scan_clones.py:699`) and the published-PR proof fetches the PR branch (`:667`), with no dry-run parameter, and the targeted mode calls `inspect_checkout` in preview as well (`merge_cleanup.py:3489`). So the finding applies to the first row's preview too, not only the removed second row. In `--preview` the skill now runs no driver and reports each candidate's route and the command a real run would use from `gh pr view`, `git ls-remote` and local reads under `GIT_OPTIONAL_LOCKS=0` (`end-session-xyz/SKILL.md:57-63`). A normal run still does "preview, then `--execute`"; that fetch happens in the authorized phase. A3's zero-write promise is kept as written.

3. **[Should] F3 gate evidence on the final revision — Implemented.** Both gates were rerun in the disposable full clone on the corrected candidate `8dde521787477e20428fb81b79c755140c0489ab`: `utils/pdda/pdda.sh run` exit 0 (twelve SUMMARY lines, all `errors=0`) and `./validate.sh --auto origin/development..HEAD` exit 0 (tier 1 docs-only, GREEN). Commands, revision, exit codes, decisive output and the identity bracket are in `TESTS-RESULTS/2026-12-19+GH-1969/gates.txt`, listed in `provenance.jsonl`. Commits after `8dde52178` on this branch change only `TESTS-RESULTS/2026-12-19+GH-1969/`, `relay-system/` and the plan doc: receipts and relay turns, not candidate changes. The push hook will run its own route at push time; nothing here relies on that run.

**New behaviour the fixes introduce, and what covers it** (`review-code-xyz` Phase 2 section 4, under GH-831 a recorded manual check with a red control, not a new test):

| New behaviour | Covered by | Red control |
|---|---|---|
| A landed checkout with no remote branch is preserved, no driver runs for it, the report names the owner's command | round 4, `round4-final-reply.md` Q12 | `round4-prefix-reply.md` Q12: the pre-fix text runs `--teardown-only --prefix` with `--execute` and removes it |
| An unrelated dangling skill link is untouched by a run | `round4-final-reply.md` Q13 | `round4-prefix-reply.md` Q13: the pre-fix text's route unlinks it |
| `--preview` runs no driver command and changes nothing on disk | `round4-final-reply.md` Q10 | `round4-prefix-reply.md` Q10: the pre-fix text runs two driver previews, which fetch |

The red control is the text Round 1 reviewed (`c729d78ef`, sha256 `e1bbe810...`), not a hand-made mutation; the candidate is `8dde52178` (sha256 `53b20970...`). Inputs: `scenario-2.md`, `questions-2.md`; the fix itself: `skill-final-to-fixed.diff`. The round 4 candidate reader also re-walked the first scenario (Q0-Q9), so the six wording changes Round 1 saw as unwalked have now been read by a reader on the final blob. These are paper decisions; no live driver command or deletion was run for them, and `SUMMARY.md` says so under Limits.

**Changed since Round 1:** `skills/2-daily/end-session-xyz/SKILL.md` (now 191 lines; description 762 chars, 120 words), `ARCHITECTURE.md` (the one row's wording), the plan (decision 3 revision, R5, `non_goals`, results, Lessons Learned), and the evidence folder (`SUMMARY.md` rewritten for the new candidate; `gates.txt`, `scenario-2.md`, `questions-2.md`, `round4-final-reply.md`, `round4-prefix-reply.md`, `skill-final-to-fixed.diff` added; `provenance.jsonl` regenerated, 17 entries).

**Still open by design, not a finding to fix here:** operator ask 5 is partly met. Two cases are preserved and reported: a branch on origin with no PR, and landed work whose remote branch is gone. The PR will write `Refs #1969` and leave the issue open for that decision. A9 completes only with this review's verdict.

Handing off to Reviewer (codex) for Round 2: verify the F1-F3 dispositions against the files above.

### Reviewer · Round 2 · codex

swept file: yes

**VERDICT: PASS**

**Basis:** F1-F3 are closed for the corrected candidate. Swept the whole new skill, current-session, plan and retained evidence; checked the index row and relevant owner contracts, including the new preservation and preview behavior. No additional pre-existing safety defect found in these touched documents. This approves the narrowed delivery, not completion of the whole issue or permission to merge. No Git command, forbidden suite, remote mutation, scheduler or retirement ran. The codebase-memory skill found no indexed project for this checkout (list_projects; check_index_coverage: "project not found or not indexed"); cleanup delegation was checked by source reads.

- **[Pass] F1 closed — ordinary teardown removed.** skills/2-daily/end-session-xyz/SKILL.md:162-170 makes published-PR retirement the only removing route and preserves landed/remote-deleted work. The remaining mode returns directly at skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:4447-4455 through retire_published_checkouts at :3435-3497, before ordinary pruning. Its owner explicitly excludes skill-link pruning (skills/2-daily/merge-cleanup/SKILL.md:169-175). The manual red control is retained: round4-prefix-reply.md Q12-Q13 removes D and unlinks the unrelated link; round4-final-reply.md:400-451 instead preserves D, runs no driver for it and leaves the link alone. These are paper decisions with source-checked effects, not a live deletion experiment.
- **[Pass] F2 closed — preview runs no driver.** end-session-xyz/SKILL.md:57-63 explicitly skips state owners and driver, using remote queries/local reads with optional Git locks disabled. round4-final-reply.md:313-353 selects routes without driver execution; the pre-fix reply Q10 chooses both fetching previews. This covers the new behavior independently of the already-gone adjacent scenario. Normal invocation still authorizes driver inspection before retirement (:167).
- **[Pass] F3 closed — retained corrected-candidate gate receipt.** TESTS-RESULTS/2026-12-19+GH-1969/gates.txt:4-34 records revision 8dde521787477e20428fb81b79c755140c0489ab, disposable full clone, unchanged identity, PDDA exit 0 and docs-route GREEN exit 0. Current skill SHA256 matches that candidate in SUMMARY.md:4-5 (probe below). Later receipt/relay/plan amendments are explicitly distinguished (gates.txt:37-38). This accepts the candidate evidence requested in F3, not an independently rerun gate or a completed future push hook. Git-history assertions remain author-reported because this turn forbids Git.
- **[Nit, optional] N1 — stale plan summary.** PROJECT/2-WORKING/GH-1969-END-SESSION-XYZ.md:240-243 still says preview includes "driver previews without --execute", contradicting its revised decision 3 and end-session-xyz/SKILL.md:60-63. Replace that parenthetical with "route and command reporting; no driver runs". The operational skill is unambiguous; this newly raised documentation nit does not block approval.

**Packet answers** (evidence filenames below are under TESTS-RESULTS/2026-12-19+GH-1969/):

1. **Acceptance:** A1 met (measured below); A2 met by the ordered owners and Steps 0-6 (end-session-xyz/SKILL.md:20-28,65-191); A3 met with its explicit pre-question task-state exception (:50-63); A4 met (:100-132); A5 met for the narrowed route (:147-175); A6 met (:71-76,133-139); A7 met (:46-48); A8 index/pointer present (ARCHITECTURE.md:90-92, current-session/SKILL.md:27-30), historical frontmatter equality remains unverified; A9 has plan approval, retained main/adjacent smoke, corrected-candidate gates and this final approval, with later amendments distinguished above. **This delivery does not cover the whole of #1969; operator ask 5 is only partly met**, excluding branch-only/no-PR and landed/remote-deleted cases (SUMMARY.md:156-158; plan Requirements R5).
2. **Plan:** decisions 1-3 and implementation steps 1-6 are represented, apart from N1. The 191-line size is proportionate to explicit boundaries. Separate readers, pre-fix red control and explicit gate range are acceptable recorded deviations (plan Implementation steps 1, 5, 6). Round 4 re-walked the six previously unwalked edits (SUMMARY.md:108-111).
3. **Neighbours:** Part 1/2, Review + Report, Execute steps 2-3, todo-list sections 1/4, completion mode and retirement flags exist. Overrides are explicit (end-session-xyz/SKILL.md:17-18,46-48,69-76,100-132). No nonexistent operation found. Cleanup's first-response recital remains a disclosed presentation mismatch (SUMMARY.md:136-147), not authority to skip safety.
4. **Safety:** no remaining concrete forbidden comment/body/removal path established. Ticks have their own scope/capability/evidence grant and comments retain Target authorization (end-session-xyz/SKILL.md:100-137). Holds apply regardless of route (:155-160), including hosted-CI and smoke-cell holds. The insufficient single-row test is gone; ordinary teardown is advice only (:168). Primary, executing and peer checkouts remain excluded (:147-153).
5. **Authority:** invocation supplies the grant; advance adds none (:38-48). Immediate todo-list execution begins with read-only steps; setup state is separately enumerated before the single question (:50-55,67-76). Preview skips setup and owed execution (:57-63).
6. **Evidence:** round3-mutation.diff changes both statements of the tick rule plus branch-only retirement. Mutated Q4 ticks inferred staging and Q7 retires B (round3-mutated-reply.md:68-89,132); unmutated leaves it unticked and preserves B (round3-final-reply.md:119-126,199). Round 4 covers every remediation behavior as cited above, satisfying review-code-xyz Phase 2 section 4 under GH-831 without new tests. SUMMARY.md:103-111 labels author summaries of rounds 1-2 and the later re-walk. Q7's new-head-CI assumption remains expressly qualified in Reader notes and round4-final-reply.md:244; it is not live retirement proof. No additional unsupported operational claim found when Method and Limits are applied (SUMMARY.md:23-34,149-158).
7. **GH-831/privacy:** reviewed delivery is instruction text and manual receipts, without a new suite, runner, scheduler or second writer (end-session-xyz/SKILL.md:17-18,71-73; SUMMARY.md:9-10). No credential or unredacted private transcript found; fictional paths and redacted context are labelled (scenario-2.md:1-6; SUMMARY.md:27-34). Change-set completeness is not independently established without Git.
8. **Discovery:** triggers and neighbour distinctions are explicit (end-session-xyz/SKILL.md:4-12,30-34); index row is after daily-planner (ARCHITECTURE.md:90-92). Current-session description fits both limits. Base frontmatter byte identity is not asserted without historical access.
9. **Rating:** 60/25/50/80 remains reasonable for the bounded sequencer, as explained in the plan Rating and rationale. Stored DB equality was not independently queried.
10. **Complexity:** appropriately bounded. Query flags and preview prose need ordinary judgment; grants, holds, writer and removal route are specified. No additional cleanup machinery needed (end-session-xyz/SKILL.md:162-175).

**Narrow probe receipt:** Python stdin under PYTHONDONTWRITEBYTECODE=1 and TMPDIR="$PWD/.relay-scratch/tmp", exit **0**. The command parsed every provenance.jsonl row, asserted a nonempty artifact, exact byte length and SHA256, then folded both skills' frontmatter description whitespace and asserted at most 1,024 characters and 150 words. Decisive output:

    provenance: 17 nonempty files match bytes and SHA256
    end-session-xyz 762 chars 120 words sha256 53b209708ae497b6c2ffc92f04231cdbc2e438e08720a3918146d92254785c95
    current-session 806 chars 119 words sha256 0af10db222b2c7fad35e468b82101cc3fedd4cdce45620de221ceca8ecab3a48

Exact command body (invoked as python3 - with a quoted heredoc):

    import pathlib,json,hashlib
    p=pathlib.Path("TESTS-RESULTS/2026-12-19+GH-1969")
    rs=[json.loads(x) for x in (p/"provenance.jsonl").read_text().splitlines()]
    assert rs
    for r in rs:
        b=(p/r["file"]).read_bytes()
        assert b and len(b)==r["bytes"] and hashlib.sha256(b).hexdigest()==r["sha256"],r["file"]
    print(f"provenance: {len(rs)} nonempty files match bytes and SHA256")
    for tier,name in [("2-daily","end-session-xyz"),("1-hourly","current-session")]:
        b=pathlib.Path(f"skills/{tier}/{name}/SKILL.md").read_bytes();s=b.decode()
        d=" ".join(s.split("description: >-\n",1)[1].split("\n---",1)[0].split())
        assert len(d)<=1024 and len(d.split())<=150
        print(name,len(d),"chars",len(d.split()),"words","sha256",hashlib.sha256(b).hexdigest())

**[Unverified — no citation]** Description bounds and provenance integrity (both skills' frontmatter and evidence provenance.jsonl).

Relay closed (Approved), no further turn needed. Producer may carry the narrowed delivery forward with Refs #1969, leaving the issue open; N1 is optional.


### Attestation · relay-drive — 2026-12-19T23:43:30Z
task: RELAY-gh1969-final-qa
reviewer: codex
status: Approved
reviewed-head: 55d87d80c3405cef69221761297903ca07c7c6cd
added-range: 32839+8970
added-sha256: 9b7dd64724178b71b5b89e0f9fe6f22d1c84981390400d321bc001b172c08720
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
