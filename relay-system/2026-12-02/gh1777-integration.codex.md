# RELAY · GH-1777 post-approval base integration QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-02.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 1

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
6. **Manual relay: commit only the relay file** (`relay(gh-1777-post-approval-base-integration-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/comparison.txt** — the read-only path that
  `relay-drive.sh --artifact-file TESTS-RESULTS/2026-12-02+GH-1777/comparison.txt` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: author
- Started: 2026-12-02
- Definition of Done: Original final QA is APPROVED (gh1777-final.codex.md). Review only subsequent integration: development@79fa052a1 landed #1768; merge retained both GH1768/GH1777 rows and receipts through supported resolver. AGENTS removed stale pending-policy wording only. comparison.txt supplies full baseline/diff; verify current bytes/checks and scope match, no host restriction, both ledger rows preserved. Read current flywheel scope and SUMMARY integration note. This is a new post-approval delta, not reopening or resetting the completed original QA cap. No git calls or tests; read-only Python probes allowed. Writes only this relay. One round.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

VERDICT: PASS
Basis: Approve the post-approval integration delta. The current packet reproduces AGENTS exactly, the aligned Flywheel scope preserves the intended handoff boundary, and both owned ledger rows and receipts survive. This approves textual/integration QA only; exact-revision clone qualification and delivery remain with the Producer.
swept file: yes

- [Pass] Read the entire 607-line seeded comparison (full baseline and all hunks), and swept the reconstructed current AGENTS; no additional pre-existing defect identified. Read-only `PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'` probe split the packet at `BASELINE AGENTS (full)`, replayed every `@@` hunk while asserting consumed context/deletions, and asserted reconstructed text equals `Path('AGENTS.md').read_text()`. Decisive output: `Packet hunks reproduce current AGENTS exactly; full baseline/candidate swept.`, `candidate bytes: 28003 checks: 28003`, `## Danger: unchanged`, `- **Promotion ( unchanged`. Those assertions completed before the combined probe exited 1 on its separate ledger setup (see below). AGENTS.md, “Use one reversibility scale”, retains “All Costly changes need a rollback path”; checks.json records the same 28,003-byte current value, below the original 28,093-byte budget. No safety obligation lost in the integration.
- [Pass] Host scope and aligned handoff: AGENTS.md:61–62 says “host repos retain their own authorization, gates, ledger choices and delivery workflow”; :78–79 limits terminal handoff to live-repo Flywheel under #1328 R9/#1768 and preserves controlled tests/separate receivers. skills/2-daily/flywheel/SKILL.md:284–290 explicitly skips landing on live repositories, delivers viable PRs plus manifest, and leaves landing to the receiving system. SUMMARY.md, “Post-approval integration”, records removal of the stale pending clause and the supported resolver. No new host restriction or runtime change appears in the packet's changed paths.
- [Pass] Ledger rows/receipts: releases.sql:1112–1113 retains GH1777 `rmi-01M8WS5Z2QQYFP17MTP0RGPHK8` and GH1768 `rmi-01M8WS7HJV7PFNDNFVCCGYSJEG`, each `in-progress`. Read-only Python/SQLite probe below exited 0: `roadmap_items DB/SQL canonical fields equal: 597`; `op_receipts DB/SQL canonical fields equal: 3609`; each owned row has `roadmap-pickup` and `roadmap-update`; `integrity: ok`. Initial probe setup attempts exited 1 (`no such table: schema_migrations`, then `no such column: repo_gid`/`x.repo_gid`) because the canonical dump is data-only and uses natural keys. Corrected by replaying only the two tables in memory and joining repo IDs to their natural GIDs; no checkout ledger was written.

```python
# Command: PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY' (body below)
from pathlib import Path
import re, sqlite3
sql = Path('releases.sql').read_text()
db = sqlite3.connect('file:releases.db?mode=ro&immutable=1', uri=True)
m = sqlite3.connect(':memory:')
for table in ['roadmap_items', 'op_receipts']:
    lines = [s for s in sql.splitlines() if s.startswith('INSERT INTO '+table+'(')]
    assert lines
    cols = [c.strip() for c in re.search(r'\((.*?)\)', lines[0])[1].split(',')]
    m.execute('create table '+table+'('+','.join(c+' TEXT' for c in cols)+')')
    m.executescript('\n'.join(lines))
    query = 'select '+','.join(cols)+' from '+table
    if table == 'roadmap_items':
        query = 'select '+','.join('r.global_id' if c == 'repo_gid' else 'x.'+c for c in cols)+' from roadmap_items x join repos r on r.id=x.repo_id'
    a = [tuple(None if x is None else str(x) for x in row) for row in db.execute(query)]
    b = m.execute('select '+','.join(cols)+' from '+table).fetchall()
    assert sorted(a, key=repr) == sorted(b, key=repr)
    print(table, 'DB/SQL canonical fields equal:', len(a))
for n in ['1768', '1777']:
    rows = db.execute('select global_id,gh_number,status_label from roadmap_items where gh_number=?', (n,)).fetchall()
    assert len(rows) == 1
    print('owned row:', rows)
    receipts = db.execute('select op,target_gid from op_receipts where target_gid=?', (rows[0][0],)).fetchall()
    assert receipts
    print('receipts:', receipts)
print('integrity:', db.execute('pragma integrity_check').fetchone()[0])
# PY
```

- [Pass] Original QA remains closed: gh1777-final.codex.md header is `STATUS: Approved`, and Round 3 says `VERDICT: PASS` with both previous findings closed. SUMMARY.md, “Post-approval integration”, and provenance.jsonl's integration entry identify base `79fa052a1` and candidate `8021ec0c36c42093320564b676f2b799039dba82`, matching the seeded packet. No original QA budget was reset.
- [Unverified — needs clone run] No gate, fixture, git command, external runtime, or factory qualification was executed here. Original QA and the integration note explicitly retain exact-revision qualification as subsequent work; approval does not presume a later gate succeeds.

Relay closed (Approved), no further turn needed. Producer retains exact-revision qualification and delivery.


### Attestation · relay-drive — 2026-12-03T02:01:33Z
task: GH1777-INTEGRATION
reviewer: codex
status: Approved
reviewed-head: f11d5148a2df36d4c103055b4e2a20545603a11f
added-range: 8622+5050
added-sha256: c06b7f93d8d81366bda50d1709cb98bbed74b3592de4f90d8298e5614811e05b
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
