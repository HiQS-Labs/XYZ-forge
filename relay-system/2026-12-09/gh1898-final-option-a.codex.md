# RELAY · GH-1898 Final QA (Option A) — merge-cleanup Slow Path AI Recipe Mode
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-09.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh-1898-final-qa-option-a-merge-cleanup-slow-path-ai-recipe-mode): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **skills/2-daily/merge-cleanup/SKILL.md** (directly in the isolated target-repo worktree pinned to `HEAD`, together with `PROJECT/2-WORKING/GH-1898-MERGE-CLEANUP-SLOW-PATH-AI.md`, `TESTS-RESULTS/2026-12-09+GH-1898/README.md`, and `TESTS-RESULTS/2026-12-09+GH-1898/provenance.jsonl`; compare against `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, zero script edits in this PR)
- Reviewer: codex   ·   Producer: antigravity
- Started: 2026-12-09
- Definition of Done:
  1. `skills/2-daily/merge-cleanup/SKILL.md` frontmatter is valid YAML (`ruby -ryaml` / `PyYAML`), `description` is a string within <=1,024 chars and <=150 words, and `GH-1898` appears only in `## Provenance` (GH-1690).
  2. `### Slow Path AI recipe mode — caller-owned pre-landing review & receipt handoff` (`SKILL.md:59-86`) is strictly opt-in, repo-policy-first, fail-closed on missing policy / floor / incomplete panel / skipped CI / lint delta errors, enforces 4-family independence across author/fixer + Stage 1 + Stage 2 A + Stage 2 B (including Stage 3 fixer recheck), runs zero-write read-only readiness checks (`gh pr view` including `reviewDecision` & `title`, `git merge-tree --write-tree`, live `closingIssuesReferences`), posts the SHA-bound receipt at `H`, and **fails closed universally across all repositories (both overlay and standalone)** — leaving `hold: slow-path` intact, never removing the hold, and never invoking `--execute` on held Slow Path PRs.
  3. Existing `SKILL.md` contracts (`## Drive loop` -> `## Caller decision ladder`, `## Capability table (parity guard)`, CLI options line, `--closes <confirmed-set|none>` examples) remain coherent with `scripts/merge_cleanup.py`, with zero changes to `scripts/merge_cleanup.py`, zero new test files (GH-831), and zero PR-branch `CHANGELOG.md` edits (`CHANGELOG_WRITES=off`).
  4. `PROJECT/2-WORKING/GH-1898-MERGE-CLEANUP-SLOW-PATH-AI.md` and `TESTS-RESULTS/2026-12-09+GH-1898/{README.md,provenance.jsonl}` accurately reflect Option A, exact commit SHAs, honest hosted-CI and historical-relay disclosures, and the `408 / 408` disposable `-gate` `validate.sh --burst` + `939d7e8be` doc-gate/probe evidence without overclaiming.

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

### Reviewer · Round 1 · codex

swept file: yes

VERDICT: PASS

Basis: Reviewed all 931 lines of `skills/2-daily/merge-cleanup/SKILL.md`, the accompanying working plan, evidence README and all 36 provenance records; cross-checked relevant deterministic driver, parity-contract and hosted-workflow source. No blocking findings and no additional pre-existing defects found in the swept skill. Approval covers the instruction artifact and the disclosed evidence, not promotion qualification or an executed Slow Path panel.

- [Pass] Opt-in, repo-policy-first routing and conservative human floor are explicit at `skills/2-daily/merge-cleanup/SKILL.md:63–68`. Independence includes all authors/fixers and the Stage 3 collision recheck (`:70–76`). Receipt freshness, live review/title inspection, clean merge-tree result and current closure-set confirmation are specified at `:78–84`. Universal handoff says **“leave `hold: slow-path` intact”** and **“do not invoke `--execute`”** (`:85–86`), expressly covering overlay and standalone. No repair requested.
- [Pass] The driver limitation motivating Option A is supported by `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:697–698` (fresh read omits `reviewDecision`) and `:2472–2477` (final veto checks draft and hold); its existing hold-label/title veto remains visible at `:774–785`. The new caller section preserves that boundary rather than claiming to fix the driver. Existing drive-loop and caller-ladder contracts remain coherent with this narrower handoff (`SKILL.md:506–650,737–783`). No repair requested.
- [Pass] Frontmatter parses as a string within loader limits (`SKILL.md:1–4`). Executed command: `ruby -ryaml -e 's=File.read("skills/2-daily/merge-cleanup/SKILL.md"); d=YAML.safe_load(s.split(/^---\s*$/,3)[1]).fetch("description"); abort unless d.is_a?(String) && d.length<=1024 && d.split.length<=150; puts "YAML OK: #{d.length} chars, #{d.split.length} words"'` → exit **0**, decisive output **`YAML OK: 658 chars, 91 words`**. An additional Ruby JSON parse of every provenance line returned **36 records**, latest commit **`939d7e8bea8e`**, and the `suite_tier3_full_burst` record at **`a70badebb1fa`**, **rc 0**, **408 / 408**. The issue mapping is confined to `## Provenance` (`SKILL.md:931`). No repair requested.
- [Pass] Evidence distinguishes the skill gate at `a70badebb1fa` from subsequent plan-doc checks at `939d7e8bea8e`, retains unsuccessful historical attempts, discloses superseded/redacted relays, and does not call burst output promotion evidence (`TESTS-RESULTS/2026-12-09+GH-1898/README.md`, sections 1–5; `provenance.jsonl`, final four records). CI disclosures agree with `.github/workflows/ci.yml:98–103,152,248–252`. No repair requested.

Verification limits: No git command, executable fixture, test suite, full gate, external-service probe or source edit was run in this turn. Historical gate/identity results are producer-recorded evidence, not independently repeated results. Section 4's decision controls were assessed as manual instruction walkthroughs, not executed end-to-end AI-panel or GitHub race tests. No later configured gate is assumed. Source-diff immutability and exact ancestry were not independently re-established with git under this turn's prohibition.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-10T01:33:15Z
task: RELAY-GH1898-FINAL-OPTION-A
reviewer: codex
status: Approved
reviewed-head: 8776b4ada6adb4df95d18f6826e8cf07ca4180b8
added-range: 10792+3355
added-sha256: 69ff1453a5a673509b70bcc4c5716835de566d740243da3393f58bb13834955b
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
