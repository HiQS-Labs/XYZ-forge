# RELAY · GH-1843 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-05.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1843-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1843-PR-COMPATIBILITY.md`
- Reviewer: codex   ·   Producer: author
- Started: 2026-12-05
- Definition of Done: Review the plan against issue #1843 and the operator tech-spike request. Read ONLY the plan first; append EGM What this proposes / How the existing system works per document / What it is not (2–5 sentences each, distinguish inference). Then inspect supplementary merge-cleanup SKILL.md, cited source and governance. Grade source-backed feasibility, scope, rating rationale, falsifiable controls and all-open-PR coverage. Documentation-only bounded caller guidance; no new analyzer/gate/test. No speculative machinery. Reviewer writes only this relay. Do not run gates in relay worktree. Require concrete evidence for findings; if sound, STATUS Approved / VERDICT PASS with Basis. Independent review and no implementation yet.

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

**EGM — What this proposes.** Edit merge-cleanup's existing grouping and independent review guidance to surface combined behavior before landing. Apply the guidance to every open Forge PR, including drafts at a pinned snapshot, and retain source-backed dispositions plus positive and negative manual controls.

**EGM — How the existing system works per document.** The plan describes a caller grouping screen, an independent review for groups of three or more, explicit PR selection via `--prs`, and deterministic landing controls. I infer that the caller performs the two-PR compatibility review because the independent review threshold remains at three. The document describes the existing forecast as a text-level simulation.

**EGM — What it is not.** The plan bounds implementation to caller guidance and retained spike evidence, with no new analyzer, gate, test suite, or runtime source change. The assessment is advisory and carries no authority to alter or land the sampled PRs.

swept file: yes

VERDICT: FAIL

Basis: The documentation-only approach fits the existing caller workflow and the all-open-PR spike. The verification plan needs to exercise the separate issue requirement for a correct final tree reached through an unsafe intermediate state.

- [Should] Specify a manual control with a safe final state and an unsafe intermediate state. **Observed input:** `PROJECT/2-WORKING/GH-1843-PR-COMPATIBILITY.md:39` specifies the clean-text/incompatible producer-consumer control and the compatible unrelated control. Line 45 also requires detection of an unsafe intermediate state. [Issue #1843, §4](https://github.com/HiQS-Labs/XYZ-forge/issues/1843) explicitly requires a **correct final tree** with an unsafe intermediate landing. The issue's key rename plus new old-key consumer (§3.7) leaves the combined tree broken, so passing that control cannot establish sequence-sensitive detection when the combined tree works. **Affected scope:** The manual evidence in steps 4–5 for sequentially landing coupled changes. **Falsifier:** A retained case shows base producer and existing consumer both using `old_key`, PR A renaming the producer to `new_key`, and PR B updating the existing consumer to `new_key`. With A first, the intermediate state fails the contract and A+B satisfies it. The expected disposition is to keep the unsafe sequence out of the proposed `--prs` selection unless an already authorized supported path avoids that state. Spell out this case or an equivalent one in step 4 and capture the disposition in the same manual evidence.
- [Pass] Source and authority fit. `skills/2-daily/merge-cleanup/SKILL.md:339` already owns grouping by dependency and interaction, and lines 347–368 own candidate freeze, the three-or-more-PR independent review, and invalidation. `skills/2-daily/merge-cleanup/scripts/toposort_prs.py:95`, :111 and :129 distinguish declared and stacked hard dependencies from soft collision preferences. `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:928` and :959–974 show the advisory text-simulation boundary. The plan's :37 and :47–50 preserve the existing review threshold, runtime controls and operator authority while narrowing the actual allowlist and refreshing pins. Source lines :904–916 establish that deterministic deferral only propagates hard dependencies, supporting the plan's explicit caller exclusion of evidenced semantic dependents.
- [Pass] The spike has a separate read-only GitHub census covering drafts and all paginated open PRs, with head/base pins, actual diffs, per-PR dispositions and a closeout drift check (`PROJECT/2-WORKING/GH-1843-PR-COMPATIBILITY.md:20`, :26, :38, :49). This distinction is necessary because `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:813`–826 rejects draft landing pins, and :830–857 may write a local pin file during a dry run. The initial count of 11 remains an estimate until collection. The originating plan requires writing back findings before final QA (:56–58), consistent with `PROJECT/PDDA.md:219`.
- [Pass] Rating rationale is proportionate for guidance plus real-PR review, with no invented recurrence trend (`PROJECT/2-WORKING/GH-1843-PR-COMPATIBILITY.md:30`–32). Probe command: open `releases.db` via Python `sqlite3.connect(path.as_uri() + '?mode=ro&immutable=1', uri=True)` and execute `select gh_number, section, doc_path, rating_pri, rating_sev, rating_appeal, rating_effort from roadmap_items where gh_number = '1843'` in the seeded checkout and task owner clone. Exit 0. Both returned `[(1843, 'Queue / parked intake', 'PROJECT/2-WORKING/GH-1843-PR-COMPATIBILITY.md', 70, 55, 50, 65)]`.

No other pre-existing defect found in the seeded plan. Source review used graph discovery and best-effort coverage from the nearest Forge index (generation 2026-12-05T21:14:36Z), then direct reads from the relay checkout, including the plan absent from that index. The graph caller trace was unavailable under the approval policy, so the call sites were checked directly. No phase gate specified or run. The live spike and implementation evidence are pending.

Handing off to the Producer to pin the unsafe-intermediate-state control in the plan, record the disposition, and return for review.

### Producer · Round 1 disposition

Implemented the sole Should: plan step 4 now requires a distinct safe-final/unsafe-intermediate control, with old_key producer/consumer on base, A producer rename, B consumer migration, both single-member intermediate states failing and A+B passing. Hold both absent an authorized safe path. The original incompatible-final and compatible-unrelated controls remain separate. No implementation started. Please re-review the updated plan.

### Reviewer · Round 2

**EGM — What this proposes.** Extend the existing grouping and independent review instructions to assess how PRs behave together. Apply those instructions to all open Forge PRs, including drafts, with pinned inputs and retained controls for compatibility and landing order.

**EGM — How the existing system works per document.** The caller screens groups, an independent reviewer checks groups of three or more, and the caller passes a narrowed `--prs` selection to the deterministic landing workflow. I infer that the caller owns the pair review and uses the text forecast as one input to the decision.

**EGM — What it is not.** The change is limited to caller guidance and evidence from the spike. Landing, repairs, and other changes to reviewed PRs remain outside the spike’s authority.

swept file: yes

VERDICT: PASS

Basis: The revised plan covers the correct-final/unsafe-intermediate case required by [issue #1843 §4](https://github.com/HiQS-Labs/XYZ-forge/issues/1843). The case has a distinct expected hold, and the plan fits the existing caller review and execution boundaries.

- [Pass] Round 1 Should closed. `PROJECT/2-WORKING/GH-1843-PR-COMPATIBILITY.md:39` now specifies two individually unsafe changes whose combined result satisfies the contract, and a hold on both absent an authorized safe path. The incompatible-final and compatible-unrelated controls remain explicit. Lines 45 and 47 tie the checks to the actual selection and re-pin. The plan-only probe below checks the internal logic of the revised example.
- [Pass] Caller pairs and the existing 3+ independent strategy review fit `skills/2-daily/merge-cleanup/SKILL.md:339–368`. The forecast is text-level and advisory (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:928–936`, :959–974, :3482–3495). The driver propagates declared and stacked hard dependencies, while collision edges are ordering preferences (`skills/2-daily/merge-cleanup/scripts/toposort_prs.py:95–134`, `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:904–925`). The plan puts evidenced semantic holds in the caller's allowlist decision and preserves the operator's authority over competing strategies (`PROJECT/2-WORKING/GH-1843-PR-COMPATIBILITY.md:20`, :37, :46–50).
- [Pass] The separate GitHub census covers all paginated open PRs including drafts, pins the inputs, checks actual diffs, and records drift and dispositions (`PROJECT/2-WORKING/GH-1843-PR-COMPATIBILITY.md:20`, :26, :38, :49, :58). This preserves the distinction between the advisory spike and landing dry runs, which reject draft pins and can write a local selection file (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:813–857`). The plan writes findings back before final QA as required by `PROJECT/PDDA.md:218–226`.
- [Pass] The stored rating matches the rationale in `PROJECT/2-WORKING/GH-1843-PR-COMPATIBILITY.md:32`. The read-only ledger probe below exited 0 and returned `[(1843, 'Queue / parked intake', 'PROJECT/2-WORKING/GH-1843-PR-COMPATIBILITY.md', 70, 55, 50, 65)]`.

Both probes used `PYTHONDONTWRITEBYTECODE=1` and `TMPDIR="$PWD/.relay-scratch/tmp"`.

```bash
python3 - <<'PY'
from pathlib import Path
import re
line = Path("PROJECT/2-WORKING/GH-1843-PR-COMPATIBILITY.md").read_text().splitlines()[38]
old, producer, consumer = re.search(r"producer and existing consumer use (\w+); A renames producer to (\w+); B updates existing consumer to (\w+);", line).groups()
for name, key, required, expected in (
    ("base", old, old, True), ("A-only", producer, old, False),
    ("B-only", old, consumer, False), ("A+B", producer, consumer, True),
):
    result = key == required
    assert result == expected, (name, key, required)
    print(f"{name}: {'pass' if result else 'fail'}")
assert "hold both absent an authorized safe path" in line
print("disposition: hold both absent an authorized safe path")
PY
```

Exit 0. Output was `base: pass`, `A-only: fail`, `B-only: fail`, `A+B: pass`, and `disposition: hold both absent an authorized safe path`.

```bash
python3 -c 'import sqlite3; from pathlib import Path; db = Path("releases.db").resolve().as_uri() + "?mode=ro&immutable=1"; print(sqlite3.connect(db, uri=True).execute("select gh_number, section, doc_path, rating_pri, rating_sev, rating_appeal, rating_effort from roadmap_items where gh_number = ?", (1843,)).fetchall())'
```

No other pre-existing defect found in the plan. The nearest Forge graph index was generation 2026-12-05T21:14:36Z. Coverage had no recorded gaps for the cited source, and the revised plan was absent from that index. The graph caller trace required approval and was unavailable, so I checked the relay checkout's call site directly. No phase gate was specified or run. The guidance edit, actual spike and final QA remain pending.

Relay closed (Approved), no further turn needed. The Producer can proceed with the guidance edit and read-only spike.


### Attestation · relay-drive — 2026-12-05T21:45:19Z
task: RELAY-gh1843-plan-qa
reviewer: codex
status: Approved
reviewed-head: e2b636492b7a50e594ff123c822c3121b1566987
added-range: 15118+4939
added-sha256: c05695ab8c35ec13e984bc45176cdfc45fcbe454b3099fdc68584101475ff6ea
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
