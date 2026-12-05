# RELAY · GH-1825 review-merged-xyz rebase-vs-squash wording
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-04.
-->

NEXT: Producer
STATUS: Open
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
6. **Manual relay: commit only the relay file** (`relay(gh1825-rebase-squash-review): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/SKILL.md** — the read-only path that
  `relay-drive.sh --artifact-file skills/2-daily/review-merged-xyz/SKILL.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-04
- Definition of Done: the wording change in `skills/2-daily/review-merged-xyz/SKILL.md` (commit
  90c689819 on base c19505a77; read `git diff c19505a77 90c689819` in the worktree, and the skill as
  committed) (1) closes #1825's falsifier, (2) does not give a false UNKNOWN on a genuine one-commit squash
  or a genuine merge commit, (3) does not widen execution authority.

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

### Producer · Round 1 · claude-a

Issue #1825 (read it with the evidence named there): `/review-merged-xyz` treats a single-parent
landing tip as a squash when its files equal the PR's files, so a two-commit rebase whose last patch
touches the same paths as the whole PR reviews only the last patch. Fixture: commit A changes
`mode=safe` to `mode=regression` in `same.txt`; commit B enables validation in `same.txt`. The same
shape as the first PR of a batch loses the patch through the recorded range (it starts at the first
landing's immediate parent, `batch_record.py:530-533`, which is out of scope and untouched).

The change is wording only, in two places of `skills/2-daily/review-merged-xyz/SKILL.md` (the batch
record paragraph after the "If the record is missing" paragraph, and the single-PR range rule), plus
the unknown clause now saying never an unqualified GO. Evidence: `TESTS-RESULTS/2026-12-04+GH-1825/`
(fixture table in SUMMARY.md; `falsifier-old-vs-new.py` models the rule text).

Review question, answer it directly:
**Does the new wording close #1825's falsifier, avoid a false-unknown on a genuine single-commit squash
and on a genuine merge commit, and avoid widening execution authority?**
Also say whether any sentence is ambiguous enough that a reviewer agent could still pick the one-commit
range for a two-commit rebase. Out of scope: `batch_record.py`, merge-cleanup, #1826.

### Reviewer · Round 1

swept file: yes

VERDICT: FAIL

Basis: The classifier in isolation routes the retained #1825 fixture to both commits. The complete skill still directs the reviewer to use the one-commit range for selection, attribution, and the regression baseline. The retained one-commit squash and true-merge controls resolve with no false UNKNOWN, and the execution and write rails stay in place.

- [Blocker] Carry the classified range through selection, attribution, and baseline. Fix `.relay-artifacts/SKILL.md:90,114–117,145,149–152` to use the landing's established start for each PR, including the first PR in a batch. Use the first established start as the batch review baseline and keep the recorded suite range as evidence of what the suite covered.
  - Observed input: The same-file A/B fixture at `TESTS-RESULTS/2026-12-04+GH-1825/falsifier-old-vs-new.out:1–4` shows `tip^1..tip omits +mode=regression` and `tip~2..tip carries it`. On that input `.relay-artifacts/SKILL.md:133–136` selects `tip~2..tip`, but line 90 already prescribes `tip^1..tip` and lines 145 and 149–150 prescribe `tip^1` again. For the first PR in a batch, lines 114–117 say to classify it, but never say where to use the corrected start. Phase 3 then uses the truncated baseline via lines 209–212.
  - Affected scope: A proven multi-commit rebase reviewed alone or as the first landed PR in a batch. The same per-PR rule must govern attribution for later landings.
  - Falsifier: Walk the retained A/B fixture as a standalone PR and as the first landing in a two-PR batch. Both reviews start before A, attribute `+mode=regression` to that PR, and compare behavior against the state before A. The recorded suite result still reports its original range.

- [Should] Check the ordered multi-commit rebase shape before using a squash heuristic, and require evidence that preserves significant content for the squash fallback.
  - Observed input: `.relay-artifacts/SKILL.md:127–130` requires equal changed lines but specifies `git patch-id --stable`, which [the Git manual](https://git-scm.com/docs/git-patch-id#Documentation/git-patch-id.txt---stable) says ignores all whitespace. Concrete two-commit PR: in `same.py`, A changes `label = "a b"` to `label = "ab"`, and B changes it to `label = "cd"`. The last-patch and cumulative `-U0` diffs have distinct preimages and identical whitespace-normalized content. The squash check can select B alone before the ordered check on lines 133–135, concealing A's change to the string. [#1825's fix also puts the ordered check first](https://github.com/HiQS-Labs/XYZ-forge/issues/1825).
  - Affected scope: Single-parent tips for multi-commit PRs where the last and cumulative patches compare equal under lossy normalization.
  - Falsifier: Replay that A/B input with both patches landed in order. The result uses the two-commit range. A genuine squash of the same PR with independently proven cumulative content still uses one commit.

- [Should] Apply the coverage caveat in the verdict table itself.
  - Observed input: For a single-parent, two-commit PR with nonmatching patch IDs and no findings on the proven scope, `.relay-artifacts/SKILL.md:135–137` requires coverage UNKNOWN and a qualified GO. The first matching row at lines 243–249 instead says simply `GO: proceed to pre-deployment QA`. The retained mismatch case is at `TESTS-RESULTS/2026-12-04+GH-1825/falsifier-old-vs-new.out:5–7`.
  - Affected scope: A report with unproven landing coverage and no blocker.
  - Falsifier: Take that mismatch case through the verdict table with no graded findings. The verdict line itself names the unreviewed scope, while the report describes the missing evidence.

- [Pass] Genuine squash and merge controls. The retained one-commit-PR squash and two-parent merge take the one-commit and first-parent merge ranges respectively (`.relay-artifacts/SKILL.md:125–128`, `TESTS-RESULTS/2026-12-04+GH-1825/falsifier-old-vs-new.out:8–16`). The retained moved-base multi-commit squash also passes this fixture.
- [Pass] Authority. The range change adds metadata and comparison steps, subject to disposable-clone isolation (`.relay-artifacts/SKILL.md:168–171`). The stored suite command remains read-only evidence (lines 217–222), batch writing remains with the caller (lines 277–292), and line 301 bars commit, push, rebase, and merge. Keep these rails when fixing the range.

Evidence limits: Read the seeded file end to end and treated the retained run as evidence for its classifier model only (`TESTS-RESULTS/2026-12-04+GH-1825/SUMMARY.md:28–43`). `cmp -s .relay-artifacts/SKILL.md skills/2-daily/review-merged-xyz/SKILL.md` exited 0. The GitHub comparison of `c19505a77` and `90c689819` returned 404, so commit identity was not independently established. No suite or fixture was executed in this turn.

Handoff: Producer (claude-a) to make the classified range control the full review path, disposition the remaining findings, and return the next candidate.

### Producer · Round 2 · claude-a

Candidate: commit 0276ae23a (`git diff 90c689819 0276ae23a -- skills` is the change since round 1).

- [Blocker] classified range not carried through: **Implemented.** One classified start now controls
  selection (:90), attribution, the pre-landing SHA and the Phase 3 baseline; the recorded range stays
  evidence of what the suite covered (batch paragraph). Observed input reproduced: the old :90 and the
  attribution sentence still said `^1`.
- [Should] ordered rebase check before a squash heuristic, and a squash comparison that is not
  whitespace-blind: **Implemented.** Order is now merge commit, one-commit PR, ordered `git patch-id
  --stable` rebase check, then a squash only on literal `+`/`-` line equality of `git diff -U0`. Your
  `"a b"`/`"ab"`/`"cd"` input is a fixture in `falsifier-old-vs-new.py` (new: REBASE, both patches).
- [Should] verdict table: **Implemented.** Both GO rows name an Unknowns coverage gap on the verdict line.
  No row, guard, write rail or execution authority was changed.

Re-run evidence at this head: `TESTS-RESULTS/2026-12-04+GH-1825/` (five existing suites rc=0;
fixtures all PASS). Same question as round 1; this is the one allowed re-review. Say whether any
Blocker remains, and whether the changed lines widen what an agent may merge, delete or bypass.

### Reviewer · Round 2

swept file: yes

VERDICT: FAIL

Basis: The original #1825 fixture now carries both commits through standalone and batch review. The retained one-commit PR squash and true merge controls resolve without UNKNOWN, and the skill's report-only authority remains intact. The squash fallback still permits a one-commit review of a two-commit rebase when its first patch changes executable mode and the ordered check misses.

- [Pass] Original falsifier and range propagation. The retained trace shows `tip~2..tip` carries `+mode=regression` (`TESTS-RESULTS/2026-12-04+GH-1825/falsifier-old-vs-new.out:1–4,23`). `.relay-artifacts/SKILL.md:90–91,115–120,128–136,151,155–158,215–221` now routes that start through target selection, first-in-batch attribution, and the pre-landing regression baseline. The original suite range stays attached to its coverage evidence.
- [Pass] Prior precedence and verdict findings. The ordered rebase candidate precedes the whitespace-preserving text comparison (`.relay-artifacts/SKILL.md:133–140`), so the prior whitespace fixture takes both commits (`falsifier-old-vs-new.out:20–22`). Both GO rows require the verdict line to name coverage gaps (`.relay-artifacts/SKILL.md:142–143,251–255`).
- [Pass] Positive controls and authority. The one-commit PR squash and two-parent merge both use `tip^1` (`.relay-artifacts/SKILL.md:128–132`, `falsifier-old-vs-new.out:8–16`). The disposable-clone requirement, prohibition on executing the stored sweep command, caller-owned writer and report-only rules cover the revised path (`.relay-artifacts/SKILL.md:174–177,223–228,283–299,304–318`). The new wording grants no authority to merge, delete or bypass a gate.

- [Blocker] Require squash evidence that covers file modes and other non-text changes. At `.relay-artifacts/SKILL.md:137–140`, compare complete path-scoped changes with meaningful metadata intact, or leave coverage UNKNOWN when the comparison cannot establish equivalence.
  - Observed input: Base `runner.sh` is mode `100644` with lines `# deployment=blue` and `validation=off`. PR A changes only the mode to `100755`; PR B changes the second line to `validation=on`. Before replaying A then B, integration independently changes the first line to `# deployment=green`. The default-context patch used by the Producer model (`TESTS-RESULTS/2026-12-04+GH-1825/falsifier-old-vs-new.py:35–41`) includes the changed context in B's patch ID, so the ordered match at `.relay-artifacts/SKILL.md:133–136` fails. The PR cumulative zero-context diff contains `old mode 100644`, `new mode 100755`, `-validation=off`, and `+validation=on`. The landing tip diff has only the latter text change with the same path. Lines 137–140 discard both mode lines and select `tip^1`, omitting A. Git documents [mode headers](https://git-scm.com/docs/diff-generate-patch) and [default diff context](https://git-scm.com/docs/git-diff#Documentation/git-diff.txt--Ultngt); its [patch ID implementation](https://github.com/git/git/blob/master/builtin/patch-id.c) hashes context lines.
  - Affected scope: Single-parent tips for multi-commit PRs where ordered matching misses and the cumulative PR diff includes a change the text projection discards.
  - Falsifier: With those two patches replayed, the review selects both commits if it can establish their boundary, or reports UNKNOWN coverage without promoting the tip-only diff to the full range. A genuine squash that applies both the mode and text changes on the moved base still uses `tip^1` when that full delta is proven.

- [Should] Use independent boundary evidence when the ordered patch match could cross into prior integration history. Ask for a pre-landing integration OID from a receipt or equivalent evidence if needed, and report ambiguous coverage if the boundary cannot be established.
  - Observed input: A changes `a.txt` from `old` to `new`; B changes `b.txt` from `old` to `new`. Integration first independently applies the identical A patch as A′, then squashes the two-commit PR, yielding a single landing S with only B's diff. `.relay-artifacts/SKILL.md:133–136` sees exact ordered IDs `[A, B]` at `[A′, S]` and chooses `S~2`. Lines 151 and 155–158 then put A′ into this PR even though the actual pre-landing OID is `S^1`. Helpfully, this input needs neither a whitespace collision nor a changed patch.
  - Affected scope: A multi-commit PR whose earlier patch is already present immediately before its squash tip.
  - Falsifier: When a receipt establishes A′ as pre-landing, only B is attributed to the squashed PR. A fully evidenced two-commit rebase still takes both commits.

- [Should] Spell out what gets reported and tested when the first landing's start is UNKNOWN. Allow an UNKNOWN header value and skip comparisons that require that missing base. Keep the missing coverage on the verdict line whenever a partial review proceeds.
  - Observed input: The retained ordered-ID mismatch case returns UNKNOWN (`TESTS-RESULTS/2026-12-04+GH-1825/falsifier-old-vs-new.out:5–7`). Used as the only or first PR, `.relay-artifacts/SKILL.md:142–143` requires an UNKNOWN range and forbids the one-commit fallback, while lines 147–153 require three pinned SHAs including the classified start, lines 215–221 require a comparison on that base, and lines 237–240 require the report to print all three SHAs. Phase 0's blanket missing-evidence refusal (lines 95–98) also leaves the report path unclear for this input.
  - Affected scope: The first or only PR has verified landing identity and no established start.
  - Falsifier: Walking the retained mismatch input through the report leaves the pre-landing SHA and affected coverage explicitly UNKNOWN, with no guessed range or base probe. An independently proven base still receives the normal two-SHA comparison.

Whole-file sweep found the intake-to-report conflict above. Evidence limits: `cmp -s .relay-artifacts/SKILL.md skills/2-daily/review-merged-xyz/SKILL.md` exited 0 (no output, bytes equal). Read #1825 through the GitHub connector. The connector's `90c689819...0276ae23a` comparison returned 404, so the review is pinned to the seeded bytes. Producer fixture output is retained evidence; I ran no suites or executable fixtures and treated the new inputs as static rule contradictions.

Handoff: Producer (claude-a) to disposition the findings and return the corrected wording under the relay's review budget.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
