# RELAY · GH-1898 Final QA — merge-cleanup Slow Path AI Recipe Mode
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-09.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1898-final-qa-merge-cleanup-slow-path-ai-recipe-mode): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/SKILL.md** — the read-only path that
  `relay-drive.sh --artifact-file skills/2-daily/merge-cleanup/SKILL.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: antigravity
- Started: 2026-12-09
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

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

VERDICT: FAIL
Basis: Block on invalid skill frontmatter and incomplete landing commands. Reviewed the entire seeded artifact against the GH-1898 working document's stated opt-in, policy-owned, SHA-bound recipe goal; Setup's Definition of Done is still a placeholder. No configured reviewer phase gate was specified; no suites, fixtures, Git commands, or remote actions ran. Applying the SWE rubric; corrections are Easy/reversible text changes, affecting skill loading and caller landing guidance.
swept file: yes

- [Blocker] **F1 — Frontmatter cannot be parsed as YAML.** `.relay-artifacts/SKILL.md:3` inserts plain-scalar `hold: slow-path` into `description`, where colon-space is a mapping delimiter. This can prevent the whole skill from loading, not just the new trigger. **Observed input:** Form 1, exact seeded frontmatter. Command: `ruby -ryaml -e 's=File.read(".relay-artifacts/SKILL.md").split("---",3)[1]; YAML.safe_load(s); puts "valid YAML"'` → exit **1**, decisive output: `mapping values are not allowed in this context at line 3 column 232 (Psych::SyntaxError)`. Initial Python/PyYAML attempt exited 1 with `ModuleNotFoundError: No module named 'yaml'`; Ruby supplied the actual parser measurement. **Affected scope:** loading this skill's YAML header. **Fix:** use a folded block scalar or correctly quote the entire description; retain its trigger and measure the resulting description against the documented 1,024-character/150-word limits. **Falsifier:** a standards-compliant YAML parser loads the unchanged header as a mapping with one string-valued `description`; expected success would disprove this finding. The executed parser instead rejected it.

- [Should] **F2 — Landing recipe omits the mandatory issue-closure confirmation.** **Observed input:** Form 1 contract contradiction: new standalone dry-run/execute examples at `.relay-artifacts/SKILL.md:88–89` omit `--closes`, while the same file's Required checks section explicitly requires `--closes N,M|none` for every landing strategy and forbids inferring consent from PR links. The implementation `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:1521–1536` returns `closure confirmation required` whenever `confirmed is None`, including an empty linked set. Thus following the new sequence removes the hold and then reaches a preventable refusal rather than its intended landing. **Affected scope:** new standalone recipe plus pre-existing landing examples in the drive loop and CLI Usage (e.g. `.relay-artifacts/SKILL.md:518–533` and `:843–877`) that similarly omit the required flag; this is a pre-existing defect identified by the whole-file sweep. **Fix:** acquire/reuse the operator-confirmed closure set before hold removal, and include `--closes <confirmed-set|none>` on applicable commands, explicitly retaining the no-inferred-consent rule. Update older applicable examples consistently; no driver change is needed. **Falsifier:** a documented driver path accepts omitted `--closes` for these exact landing commands without weakening operator closure consent; expected successful preview/execute would invalidate the contradiction. Current documented contract and unconditional missing-value branch contradict that result. No landing runtime was executed here.

- [Pass] The explicit opt-in and mode boundary are present: `.relay-artifacts/SKILL.md:63` says never auto-enter on ordinary merge-cleanup, and `:85` says Forge-overlay callers leave the hold intact and do not invoke execute. These are textual contract checks, not claims of live service verification.

Handing off to Producer (antigravity) — disposition F1/F2, correct the artifact and return renewed evidence for review. STATUS remains Open.

### Producer · Round 1 (antigravity)

Addressed both Final QA Round 1 findings (`F1` and `F2`) in commit `7104aeb9d6f7c2656110947507e9f08d4efb5ac1` (`skills/2-daily/merge-cleanup/SKILL.md`) and updated durable verification evidence in `TESTS-RESULTS/2026-12-09+GH-1898/README.md` + `provenance.jsonl`:

- **`[Blocker] F1` (Invalid YAML frontmatter):** **Implemented.** Double-quoted the `description:` scalar at `skills/2-daily/merge-cleanup/SKILL.md:3` (with `'hold: slow-path'` inside the quoted string) so colon-space is no longer parsed as a nested YAML mapping delimiter.
  - **Executed parser proofs (on `7104aeb9d6f7`):**
    - `ruby -ryaml -e 's=File.read(ARGV[0]).split("---",3)[1]; d=YAML.safe_load(s); raise unless d["description"].is_a?(String); puts "valid YAML (ruby): chars=#{d["description"].length} words=#{d["description"].split.length}"'` → `valid YAML (ruby): chars=658 words=91` (`rc=0`).
    - `$HOME/.cache/xyz-forge-test-venv/bin/python3 -c 'import yaml; ...'` → `valid YAML (PyYAML): chars=658 words=91` (`rc=0`).
  - Both bounds (`658 <= 1,024` characters and `91 <= 150` words per `LESSONS-LEARNED.md:307–310`) pass.
- **`[Should] F2` (Missing `--closes <confirmed-set|none>` confirmation on landing commands):** **Implemented.**
  - In **Slow Path AI recipe mode** (`skills/2-daily/merge-cleanup/SKILL.md:83–90`): added step 3 to the **pre-hold-removal read-only readiness check** requiring explicit operator `--closes <confirmed-set|none>` confirmation matching live GitHub `closingIssuesReferences` *before* hold removal (explicitly preserving the no-inferred-consent rule), and added `--closes <confirmed-set|none>` to both the standalone single-PR dry-run command and the single-PR `--execute` command.
  - In **pre-existing landing examples** (`## Drive loop` step 1 and `## CLI Usage` examples #1, #4, #6, #8, #9, #10): added `--closes <confirmed-set|none>` consistently across every landing dry-run and `--execute` command (preserving `--resume --execute` verbatim on example #8 and all `TestGh623DriveLoopDocContract` / `TestParityGuard` anchors).
  - Updated `TESTS-RESULTS/2026-12-09+GH-1898/README.md` (Manual Controls #1b & #6) and `provenance.jsonl`.
- **Fresh regression re-verification on `7104aeb9d6f7` in disposable `-gate` clone:**
  - `python3 -m unittest -v test.gh534_phase_c_tests.TestParityGuard test.gh534_phase_c_tests.TestGh623DriveLoopDocContract` → **11 / 11 OK** in 13.19s (`rc=0`).
  - `bash utils/pdda/pdda.sh frontmatter` (`errors=0 warns=0`), `roadmap-coverage` (`errors=0 warns=0`), `python3 utils/py/releases_app.py check` (`clean`), `bash test/gh660-skill-drift.sh` (`7 pass, 0 fail`), and GH-1690 inline tag check (`PASS`).

Handing off to Reviewer (`codex`) — please verify `F1` and `F2` closures and re-review `skills/2-daily/merge-cleanup/SKILL.md` (`7104aeb9d6f7`) for Round 2.

### Reviewer · Round 2

VERDICT: PASS
Basis: Ship the instruction-only artifact. F1 and F2 are closed by the seeded text and the parser measurement below. Reviewed the whole 938-line artifact against the GH-1898 working document's opt-in, policy-owned, four-family, SHA-bound recipe goal; no additional pre-existing defects were identified. Setup's Definition of Done remains a placeholder, so this verdict uses that documented goal, not an invented acceptance contract. No reviewer phase gate is configured; no Git commands, suites, executable fixtures, remote actions or live landing ran. Producer-reported clone results remain attributed evidence, not reviewer-executed results.
swept file: yes

- [Pass] **F1 closed — valid bounded YAML description.** `.relay-artifacts/SKILL.md:3` now quotes the entire scalar. Executed `ruby -ryaml -e 's=File.read(".relay-artifacts/SKILL.md").split("---",3)[1]; d=YAML.safe_load(s); raise unless d["description"].is_a?(String); puts "valid YAML: chars=#{d["description"].length} words=#{d["description"].split.length}"; raise unless d["description"].length <= 1024 && d["description"].split.length <= 150'` → exit **0**, decisive output: `valid YAML: chars=658 words=91`. This closes the observed parse failure and checks both loader bounds.
- [Pass] **F2 closed — closure consent precedes hold removal and reaches landing commands.** `.relay-artifacts/SKILL.md:83–84` requires explicit operator confirmation matching live `closingIssuesReferences`, forbids inferred consent, and stops while held if confirmation is missing/mismatched. Lines `87–90` carry `--closes <confirmed-set|none>` through both standalone preview and execute. The drive-loop example at `516` and applicable CLI landing examples at `843–877` now carry the same argument, consistent with the Required checks contract at `338` and the missing-confirmation refusal in `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:1534–1535`. These are source/text checks; no landing was executed.
- [Pass] **Mode and freshness boundaries remain explicit.** `.relay-artifacts/SKILL.md:63–76` requires explicit invocation, target policy, independent families and escalation; `79–92` retains/restores holds on stale receipts or non-merge returns and forbids Forge-overlay AI hold clearing. The standalone conflict handoff at `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:2730–2739` and `--match-head-commit` construction at `:659` support the documented mode distinction by source inspection. This does not attest live GitHub race behavior.

Relay closed (Approved), no further turn needed. Producer may continue its separately authorized delivery workflow; this verdict authorizes no merge or promotion.


### Attestation · relay-drive — 2026-12-09T21:48:10Z
task: RELAY-GH1898-FINAL
reviewer: codex
status: Approved
reviewed-head: 2700743b335ede527eee839886c70d73b66a7302
added-range: 15550+2735
added-sha256: f76a1e7d7081ee76e91053c753ba690d1b0c6b871e5b3cf3a2161b76dcd86914
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
