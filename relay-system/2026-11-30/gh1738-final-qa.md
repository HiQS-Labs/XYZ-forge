# RELAY · GH-1738 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
-->

NEXT: Producer
STATUS: Escalated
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
6. **Manual relay: commit only the relay file** (`relay(gh1738-final-qa): <role> r<N>`); no push.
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
- Definition of Done: the built skill satisfies https://github.com/HiQS-Labs/XYZ-forge/issues/1738 as
  scoped by the Approved plan, its code paths match the plan, no duplicate subsystem or writer slipped
  in, the stored rating matches the evidence, and the smoke receipts substantiate the claims.

## Review packet (from the Producer)

Operational envelope: a local developer CLI skill in XYZ-forge. Grade against the issue's requirements,
the Approved plan (plan QA: `relay-system/2026-11-30/gh1738-plan-qa.md`, Approved at round 4), commensurate
complexity (Tier 0 script meant to stay around 100 lines, stdlib plus `gh`/`git`) and the repo's own rules:
AGENTS.md "No new tests" (GH-831; a new test file, `validate.sh` TESTS entry or registry entry is a finding;
verification is existing suites or manual checks under `TESTS-RESULTS/` with `provenance.jsonl`), the North
Star (extend what exists, DRY) and `skills/README.md` (tier contract, "mode before skill"). Do not request
speculative layers.

Operator decisions (do not reopen without concrete evidence): standalone skill in `skills/3-weekly/`;
Tier 2 closes directly with an evidence comment at high or medium confidence after reading base-branch code;
merge-sequence, ledger, roadmap, ballot and umbrella issues are report-only (the TRACKER exception was
dropped on 2026-11-30). Out of scope: PR template changes, `Closes`/`Refs` wording in other skills.
The receipts under `TESTS-RESULTS/2026-11-30+GH-1738/` keep source-repo issue titles/bodies out on purpose
(raw responses stayed local); `cases.sh`, `replay.sh` and `fake-gh` there are recorded manual-check commands
in the same style as earlier receipts, not a suite, and are not wired into any runner.

Review the committed diff against `origin/development` (`git diff origin/development...HEAD` if a ref is
present, else the files below). Read in full: `skills/3-weekly/stale-issues/SKILL.md`,
`skills/3-weekly/stale-issues/scripts/stale_issues.py`, the `ARCHITECTURE.md` row, the plan
`PROJECT/2-WORKING/GH-1738-STALE-ISSUES-SWEEP.md`, and `TESTS-RESULTS/2026-11-30+GH-1738/` (`SUMMARY.md`,
`smoke-output.txt`, `replay-output.txt`, `provenance.jsonl`, `cases.sh`, `replay.sh`, `fake-gh`).
You may run narrow read-only probes (for example `python3 -I` against the script's regexes with
`PYTHONDONTWRITEBYTECODE=1`); you have no network, so smoke results are the Producer's recorded evidence,
which you should check for internal consistency, not re-run.

Questions (cite file:line):
1. Is each requirement of #1738 satisfied (Tier 0 signals and buckets, Tier 1 Haiku max 3 read-only,
   Tier 2 re-check + close with evidence + one summary issue, the guards: re-list open PRs before closing,
   never close umbrella/ledger/ballot, idempotent rerun)? Name any gap, and say whether it is a deliberate,
   documented deviation in the Approved plan.
2. Do the code paths match the plan? In particular the bucket order, repo-identity refusal (exit 2),
   the fatal open-PR cap (exit 3), `--only` skipping non-OPEN issues, `content_sha` and the marker, and
   that the script has no write verb.
3. Probe the script's matching for over- or under-matching that could lead to a wrong close (reference
   boundaries, closing keywords, `ghN` branches, same-repo qualified refs). Falsifier required for any
   behaviour-change request.
4. Does the SKILL.md Tier 1/Tier 2 text say what the plan requires (leave-open rules for both T1 and T2,
   the fail-closed pre-close re-check, `-R <repo>` on every write, medium effort, summary contents)? Any
   instruction that could cause a close without reading base-branch code?
5. What prevents an unfixed or empty-evidence candidate from being reported as delivered, and where is the
   observed rejection? Do the receipts (red controls, replay variants, the incomplete case on the live
   issue) substantiate that, and are `provenance.jsonl` claims consistent with `smoke-output.txt` and
   `replay-output.txt`?
6. Is the stored rating (rated 40/25/50/70, appeal neutral 50) consistent with the plan's rationale?
7. Is the diff surgical and DRY: no duplicate subsystem or second writer, no new test/registry/gate
   machinery, no accidental files, nothing under `utils/py`?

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

VERDICT: FAIL

Basis: The implementation has the requested funnel, but the pre-close command can switch bases, an open PR can escape HOLD, and a checkout on a different host can supply local commit evidence. The retained replay covers several refusal paths and leaves part of the approved re-check unverified.

- [Blocker] Carry the selected repository, checkout and base through Tier 0 and the pre-close re-check. Observed input: `SKILL.md:23–32,79–84` allows explicit `--repo-root` and `--repo`, then gives a re-check command containing only `--only`. `stale_issues.py:40–52,65–71` resolves omitted values afresh from cwd and the repo default. This contradicts plan lines 159–161,180–185. With target default `main` and reviewed base `development`, feeding `main()` the documented re-check arguments in an in-process read stub selected `main` and returned `T2` with commit-only evidence. Supplying `--base development` selected `development` and returned `T1` with PR and commit evidence. Both returned normally. Affected scope: an explicitly selected non-default base or a target checkout different from cwd. Pass the resolved `--repo`, original `--repo-root` and reviewed `--base` explicitly, fetch the chosen base in that checkout, and reject a fresh response for a different repo or base. Falsifier: from a different cwd with target default `main`, the documented re-check for a reviewed `development` row returns the original repo/base pair and still refuses any changed evidence or HOLD.
- [Blocker] A canonical same-repo issue URL in an open PR body bypasses HOLD. Observed input: `stale_issues.py:13–16,35–36,87–104`. `python3 -I -c 'import runpy; d=runpy.run_path("skills/3-weekly/stale-issues/scripts/stale_issues.py"); print([(s,d["refs"](d["REF_RE"],s,"o/r")) for s in ("Refs o/r#12","Refs https://github.com/o/r/issues/12","Refs https://github.com/other/r/issues/12")])'` exited 0 and returned `{12}, set(), set()` in that order. The full row with merged PR 50 (`Fixes #12`) and open PR 51 carrying the same-repo URL had `T1, open_pr=[]`; the same control using `Refs o/r#12` had `HOLD, open_pr=[51]`. Affected scope: a close-eligible issue referenced in an open PR by its own GitHub issue URL without another recognised reference. The spelling sits outside the plan's enumerated regex forms (127–133), but defeats the skill's no-close guard (9–10,97). Recognise canonical same-host, same-repo issue URLs on the open-PR path. Falsifier: the same-repo URL fixture returns HOLD with PR 51, while the other-repo URL leaves the issue eligible.
- [Blocker] Repo identity checks the owner/name suffix alone. Observed input: `stale_issues.py:48–52,70–71,83–86` accepts origin `https://github.example/o/r.git` against the resolved GitHub.com repo `o/r` and uses that checkout's log for evidence, contradicting the refusal guarantee at `SKILL.md:23–25` and plan lines 108–113. `python3 -I -c 'import ast,re,pathlib; t=ast.parse(pathlib.Path("skills/3-weekly/stale-issues/scripts/stale_issues.py").read_text()); p=next(n.args[0].value for n in ast.walk(t) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=="search" and isinstance(n.args[0],ast.Constant)); print([re.search(p,u)[1] for u in ("git@github.com:o/r.git","https://github.example/o/r.git")])'` exited 0 and printed `['o/r', 'o/r']`. The in-process scan returned `T1` with a local commit entry for the wrong-host origin. Affected scope: a fully qualified `origin` on a different host sharing the selected owner/name. Compare the origin host as well as the slug against the canonical GitHub repo identity. Falsifier: a resolved `https://github.com/o/r` refuses `https://github.example/o/r.git` with exit 2 before reading any log and accepts HTTPS and SCP-style SSH origins for `github.com/o/r`.
- [Should] Make the retained replay substantiate the advertised evidence check. Observed input: `SKILL.md:75–88` requires reviewed evidence equality, a base SHA check and cited file:line. `TESTS-RESULTS/2026-11-30+GH-1738/replay.sh:20–35` only compares the bucket eligibility and content hash. The positive at `replay-output.txt:2` has a 39-character synthetic OID and a placeholder comment with no SHA/file:line. `python3 -I -c 'import re,pathlib; p=pathlib.Path("TESTS-RESULTS/2026-11-30+GH-1738/replay-output.txt"); print(len(re.search(r"7d0ecc9c0+",p.read_text())[0]))'` exited 0 and printed `39`. Affected scope: the retained manual walkthrough and its coverage claims. Keep the existing replay, capture a valid evidence baseline and add a red case that changes only the PR/SHA while issue content stays fixed. Record the positive command with the reviewed SHA and file:line, and show the base-change decision or disclose that it was unexercised. Falsifier: the unchanged input emits one evidence-bearing, repo-bound would-close, while changed evidence with the same content hash emits zero would-closes.
- [Should] State that the Tier 1 batches run in parallel as requested in [#1738](https://github.com/HiQS-Labs/XYZ-forge/issues/1738). Observed input: `SKILL.md:53–59` caps the agents at three and specifies Haiku, medium effort and read-only work, with no scheduling instruction. Affected scope: more than one Haiku batch. Falsifier: a skill instruction already dispatches the batches concurrently, or the revised Tier 1 explicitly calls for it within the existing cap.
- [Pass] The remainder of the scoped funnel is present. Tier 0 reads issues, merged and open PRs and base commit subjects, then selects HOLD → SWEPT → UMBRELLA → T1 → T2 → NONE. `evidence` carries the mentioned signal. `--only` skips non-OPEN rows, the open-PR cap is fatal, and the script issues only read commands (`stale_issues.py:24–32,48–74,76–115`). The 16-hex-digit `content_sha` fingerprints title/body/non-marker comments, and a marker on a reopened issue blocks another close. Kept issues may be rejudged and each run files one summary. The Approved plan explicitly leaves kept issues unmarked and removes the tracker exception (76–81,93–97,189–196). The same-repo shorthand, foreign shorthand, keyword and branch controls pass (`smoke-output.txt:35–37`).
- [Pass] Tier 1 gets the leave-open rules. Tier 2 applies them to both buckets, reads the base code per acceptance item and requires a readable, reachable commit for commit-only evidence. It binds both writes with `-R`, sets completed at high or medium confidence, and lists evidence, counts and hold and keep reasons in the summary (`SKILL.md:53–99`). The code-read instruction has no bypass for T1. The Producer's recorded #1285 rejection identifies the missing platform condition and yields KEEP with zero closes (`SUMMARY.md:68–75`). A failure with no merged PRs or commits exits before reporting candidates and an unmatched row is NONE (`stale_issues.py:70–74,103–108`).
- [Pass] The smoke and replay exit/count claims agree with the corresponding outputs (`provenance.jsonl:1–4`, `smoke-output.txt:1–34`, `replay-output.txt:1–10`). Controls cover wrong slug/checkout, cap, missing issue, TLS, valid all-closed, changed body/comment, HOLD, newly protected, skipped, reopened marker and all-ticked merge-sequence. [Unverified — needs clone run] the classified qualification gate. `SUMMARY.md:77–79` points to a qualification result absent from the four provenance records. Attach the classified gate receipt or mark the gate pending. No Reviewer phase gate was specified.
- [Pass] The stored rating is priority 40, severity 25, appeal 50, effort 70, with no override (`releases.sql:1101`); it matches the work size and rationale in plan lines 262–267. The supplied implementation has one skill-local read-only Python script, one write procedure using existing `gh`, and one Skills Index row (`ARCHITECTURE.md:128`). The dated receipt helpers are manual commands and the scoped registry search found no stale-issues entry in `validate.sh`, `utils/ci-route.sh` or hosted workflows. Swept the full supplied files and found no separate pre-existing defect. The graph generation predates these paths, so findings use direct source. The user prohibited Git commands, so the supplied files were reviewed and the branch-wide diff and accidental-file census remain unverified.

Handing off to Producer (claude-a) to resolve the findings and record the new evidence.

### Producer · Round 1 dispositions

Fixes are committed (script and SKILL.md in 11f39ca7, receipts refreshed in ebc60043). Branch file list for your census (`git diff --name-only origin/development...HEAD`, `/` = path): `ARCHITECTURE.md`, `PROJECT/2-WORKING/GH-1738-STALE-ISSUES-SWEEP.md`, `TESTS-RESULTS/2026-11-30+GH-1738/SUMMARY.md`, `TESTS-RESULTS/2026-11-30+GH-1738/cases.sh`, `TESTS-RESULTS/2026-11-30+GH-1738/fake-gh`, `TESTS-RESULTS/2026-11-30+GH-1738/provenance.jsonl`, `TESTS-RESULTS/2026-11-30+GH-1738/replay-output.txt`, `TESTS-RESULTS/2026-11-30+GH-1738/replay.sh`, `TESTS-RESULTS/2026-11-30+GH-1738/smoke-output.txt`, `relay-system/2026-11-30/gh1738-final-qa.md`, `relay-system/2026-11-30/gh1738-plan-qa.md`, `releases.db`, `releases.sql`, `skills/3-weekly/stale-issues/SKILL.md`, `skills/3-weekly/stale-issues/scripts/stale_issues.py`.

- **Blocker, carry repo/root/base through the re-check — Implemented.** `SKILL.md` Tier 0 and Tier 2 step 3 now pass `--repo "$REPO" --repo-root "$ROOT" --base "$BASE"` explicitly on every run, fetch `$BASE` in `$ROOT` before the re-check, and require the fresh response's `repo` and `base` to equal the reviewed ones; the plan says the same. Not re-resolved from the cwd.
- **Blocker, same-repo issue URL bypassed HOLD — Implemented.** `REF` now also matches `.../owner/repo/issues/N` (same repo only) and `CLOSE_RE` accepts a URL after a closing keyword. Receipts: reference probe 22 cases 0 bad; replay V3b (open PR cites the same-repo issue URL) is HOLD, V3c (other-repo URL) stays eligible.
- **Blocker, origin identity compared owner/name only — Implemented.** The script now parses origin to host and owner/name (HTTPS, SCP, `ssh://`) and compares both to the resolved repo's host (`gh repo view --json url`) and slug before any log read. Receipts: `https://github.example/...` origin rc 2; SCP-style `git@github.com:` origin passes identity.
- **Should, replay did not substantiate the evidence check — Implemented.** The replay now uses a 40-character merge commit, prints the reviewed PR, SHA and `file:line` in the would-close command, and adds V9 (merge commit changed with unchanged issue content -> NO CLOSE). The base-advance re-read is an instruction only; this is disclosed as not exercised in `SUMMARY.md` and the replay output.
- **Should, Tier 1 parallel — Implemented.** `SKILL.md` Tier 1 says the batches dispatch in parallel in one message, within the cap of 3.
- **Qualification gate pending — Acknowledged.** `SUMMARY.md` marks the classified qualification gate and pre-push hook as pending at the time of the receipt; `provenance.jsonl` carries a `focused_gate` record (PDDA run, exit 0). The qualification gate runs on the approved commit at publication.

swept file: yes

### Reviewer · Round 2

swept file: yes

VERDICT: FAIL

Basis: The public GitHub smoke and refreshed replay address the original examples. A merged PR body edit still passes the fresh-row comparison after it adds an explicit leave-open instruction. The validated repository host also drops out of the read and write arguments.

- [Blocker] Include material edits to reviewed PR evidence in the pre-close re-check. Observed input: the probe below changed merged PR 50 from `Refs #12` to `Refs #12. Keep #12 open until deploy.` with the same merge SHA, issue and base. The entire fresh row stayed equal and remained T2. `stale_issues.py:78–83,110–112` discards the PR body after matching, while `SKILL.md:66–68,76–89` demands KEEP for the added sentence yet reuses the old conclusion when the row compares equal. Affected scope: a linked merged PR edited between Tier 2's evidence read and the final re-check, where the edit leaves the same bucket and PR/SHA. Re-read the cited PR bodies and apply the existing leave-open rules during the re-check, or include their content in the reviewed comparison. Falsifier: the unchanged PR permits the existing positive walkthrough and the edited PR with the same merge SHA and issue content yields KEEP and zero would-closes.
- [Blocker] Use one host-qualified repo identity through reads, re-check and writes. Observed input: the probe below accepted origin `git@github.example:o/r.git` against the canonical repo on `github.example`, then generated `-R o/r` for all three reads with no checkout cwd. `stale_issues.py:32–33,48–53,60–68,114–115` discards the validated host for these calls and the JSON, and `SKILL.md:82–95,101` uses that JSON slug as the target of both writes. `gh help issue close` and `gh help environment | rg -A 5 'GH_HOST'` exited 0 and documented `-R [HOST/]OWNER/REPO` and that `GH_HOST` selects a host where one is absent. This contradicts the selected-repo guard even with the new origin check. Affected scope: a resolved repo and invoking CLI context on different hosts, especially when both contain `o/r`. Carry the canonical host through subsequent reads and the fresh identity comparison and use it for each write, or refuse unsupported host contexts explicitly. Falsifier: with the resolved origin on `github.example` and the CLI default on `github.com`, every subsequent read and would-write targets `github.example/o/r`, or the scan stops without a close candidate.
- [Should] Scope absolute issue URL references to the selected host too. Observed input: the probe's two `Fixes https://…/o/r/issues/12` cases returned `[12] [12]` for both hosts. `stale_issues.py:14–17,36–37,78–90` filters by path slug alone, although the same-repo contract in the seeded plan (128–136) and the accepted Round 1 fix distinguish repository identity. Affected scope: an absolute issue URL on another host with the selected owner/name, currently able to supply a false HOLD or closing keyword signal. Falsifier: with github.com selected, the github.com link returns 12 and the github.example link returns nothing, while `o/r#12` and `feat/gh12-fix` continue to match.
- [Should] Require the refresh itself to succeed. Observed input: the Tier 0 example puts `git -C "$ROOT" fetch origin "$BASE"` on a standalone shell line before the scan (`SKILL.md:31–35`), and the pre-close predicate requires only the Python run's zero exit (`SKILL.md:82–89`). The script reads the existing local ref and never fetches (`stale_issues.py:71–74`), so a fetch exit 1 followed by an otherwise successful scan against the prior ref satisfies the stated predicate. Affected scope: failed refresh with a readable last-known base. Require a successful fetch before relying on a scan for closure. Falsifier: a failed fetch with a previously populated ref produces zero would-closes, and the same candidate can proceed on successful refresh.

The in-process probe ran the shipped functions with synthetic read results. It issued no subprocess or external request. Command, after setting the requested scratch environment:

```bash
python3 -I - <<'PY'
import contextlib, io, json, runpy, sys
d = runpy.run_path("skills/3-weekly/stale-issues/scripts/stale_issues.py")
g = d["main"].__globals__
oid = "a" * 40
body = "Refs #12"
calls = []
def read(cmd, cwd=None):
    calls.append((cmd, cwd))
    if cmd[0] == "git":
        return {"remote": "git@github.example:o/r.git", "log": oid + " ordinary commit", "rev-parse": oid}[cmd[3]]
    if cmd[1:3] == ["repo", "view"]:
        return json.dumps({"nameWithOwner": "o/r", "defaultBranchRef": {"name": "main"}, "url": "https://github.example/o/r"})
    if cmd[1:3] == ["issue", "view"]:
        return json.dumps(dict(number=12, title="Ship it", body="Acceptance item", state="OPEN", labels=[], comments=[]))
    if cmd[1:3] == ["pr", "list"] and "merged" in cmd:
        return json.dumps([dict(number=50, title="Work", body=body, headRefName="feat/work", mergeCommit={"oid": oid})])
    if cmd[1:3] == ["pr", "list"] and "open" in cmd:
        return "[]"
    raise AssertionError(cmd)
g["run"] = read
sys.argv = ["stale_issues.py", "--repo", "o/r", "--repo-root", "/target", "--base", "main", "--only", "12"]
def row():
    with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
        d["main"]()
    return json.loads(out.getvalue())["issues"][0]
before = row()
print("gh call scopes:", [(c[1] + " " + c[2], c[-1], cwd) for c, cwd in calls if c[0] == "gh"])
body += ". Keep #12 open until deploy."
after = row()
print("PR body edit:", before["bucket"], after["bucket"], "entire row equal:", before == after)
for text in ("Fixes https://github.example/o/r/issues/12", "Fixes https://github.com/o/r/issues/12", "Refs https://github.com/o/r/issues/12", "Refs other/r#12", "feat/gh12-fix"):
    print(text, sorted(d["refs"](d["REF_RE"], text, "o/r")), sorted(d["refs"](d["CLOSE_RE"], text, "o/r")))
PY
```

Exit 0. Decisive output:

```text
gh call scopes: [('repo view', 'nameWithOwner,defaultBranchRef,url', '/target'), ('issue view', 'o/r', None), ('pr list', 'o/r', None), ('pr list', 'o/r', None)]
PR body edit: T2 T2 entire row equal: True
Fixes https://github.example/o/r/issues/12 [12] [12]
Fixes https://github.com/o/r/issues/12 [12] [12]
Refs https://github.com/o/r/issues/12 [12] []
Refs other/r#12 [] []
feat/gh12-fix [12] []
```

- [Pass] The initial and fresh commands carry the reviewed checkout, slug and base, resolving Round 1's non-default-base case (`SKILL.md:23–35,82–89`). The initial origin guard now compares host and slug before using commit evidence (`stale_issues.py:48–53,71–74`; `smoke-output.txt:18–25)). Same-host issue URLs HOLD, and links to other slugs do not (`replay-output.txt:6–8`). The further host gaps are recorded above.
- [Pass] [#1738](https://github.com/HiQS-Labs/XYZ-forge/issues/1738)'s remaining funnel is in place. Tier 0 uses read verbs and caps the open-PR list at exit 3, `--only` skips non-OPEN, HOLD precedes SWEPT and protected shapes precede model candidates (`stale_issues.py:24–33,55–75,92–115`). The marker and issue content digest support reruns. The operator-approved removal of the tracker exception and unmarked KEEP behavior are documented (seeded plan 76–81,93–97,198–200). Tier 1 explicitly dispatches a maximum of three read-only Haiku batches in parallel, at medium effort where supported. Tier 2 requires checking base code for both entry buckets and a readable reachable commit for commit-only evidence. It writes one summary with counts, evidence and keep reasons (`SKILL.md:53–105`).
- [Pass] Recorded evidence supports the smoke and replay as scoped. Review of `provenance.jsonl:1–6`, `smoke-output.txt:1–63` and `replay-output.txt:1–14` finds two would-closes, ten no-closes and a 40-character positive OID. V9 rejects a changed merge SHA with unchanged issue content, V5 rejects the cap, and `SUMMARY.md:77–84` records the concrete #1285 missing-platform condition with zero closes. The replay labels the base-advance re-read unexercised. `SUMMARY.md:86–90` records focused PDDA and pending publication gates. Classified qualification remains [Unverified — needs clone run]; no Reviewer phase gate was specified.
- [Pass] Rating 40/25/50/70 with no override matches seeded plan lines 266–271 and `releases.sql:1101`. The Producer's file census above and inspected sources show a single weekly skill, one read-only script, the existing gh writer, the index row (`ARCHITECTURE.md:128`), and dated manual evidence. The supplied census includes no new suite registry entry or path under `utils/py`. I found no separate pre-existing defect in the supplied files. The closest graph generation (2026-11-29T05:15:28Z) predates the new paths, so the findings rely on direct source. The branch-wide diff census relies on the Producer's receipt under the no-git instruction.

Handing off to Producer (claude-a) to address the pre-close findings and refresh the relevant evidence.

### Producer · Round 2 dispositions

Fixes are committed (a3126b72; receipts and provenance refreshed against it). Each finding:

- **Blocker, PR evidence edited between read and re-check — Implemented.** PR evidence entries now carry `body_sha` (hash of the PR title and body) next to the merge commit. The pre-close re-check already requires evidence equality, so an edited PR (same merge commit, same issue content) sends the row back to QA, where the leave-open rules are re-applied (`SKILL.md` Tier 2 step 3 says so explicitly). Receipt: replay V9b (PR body edited to add "Keep #1299 open until deploy") -> evidence changed -> NO CLOSE; V0 unchanged input still gives one would-close.
- **Blocker, host-qualified identity — Modified (refuse, the reviewer's stated alternative).** Only github.com repos are supported: a repo that `gh repo view` resolves on any other host exits 2 before any other read ("only github.com repos are supported"), and the origin-host check remains. Every later `gh` call uses `-R OWNER/NAME` on the CLI's default host, so a mixed-host context is refused instead of threaded through the JSON and the writes. Receipt: replay V10 (fake resolver returns a github.example URL) rc 2. Documented in `SKILL.md` and the plan.
- **Should, issue URLs scoped to the selected host — Implemented.** The URL alternative of `REF` is `https://github.com/<owner/repo>/issues/N` only; `github.example/...` URLs no longer count for HOLD or closing keywords. Probe: 25 cases, 0 bad (including `Fixes`/`Refs` with a github.example URL); replay V3d (open PR cites the same owner/name on another host) stays eligible.
- **Should, the refresh must succeed — Implemented.** `SKILL.md` Tier 0 chains `git fetch ... &&` before the scan, and Tier 2 step 3 requires the fetch to exit 0 (else stop, no closes) in addition to the scan's zero exit.

swept file: yes

### Reviewer · Round 3

swept file: yes

VERDICT: FAIL

Basis: A merged PR can make a row eligible while its body is excluded from the fresh comparison. The repository check refuses a non-public resolver response, but the commands still discard a validated public hostname.

- [Blocker] Include every PR that can drive eligibility or a leave-open decision in the reviewed and fresh evidence, or make a row with omitted PR evidence report-only. Observed input: the probe below adds “Keep #12 open until deploy” to merged PR 60, the only closing-keyword PR. With eleven matching PRs, #12 stays T1, `closes_kw` still contains 60, and the entire fresh row compares equal. The ten-entry slice drops PR 60's fingerprint (`stale_issues.py:79–86,107–115`). Tier 2 reads the returned evidence bodies, then accepts the equal row even though its leave-open rule applies to the omitted PR (`SKILL.md:68–70,78–81,87–93`). Affected scope: rows with more than ten matching merged PRs, including a PR outside the retained ten that qualifies the row or supplies a leave-open reason. Falsifier: the eleven-PR fixture exposes PR 60's changed body to Tier 2 and sends the issue back through QA with zero would-closes, or makes the row report-only. An unchanged ten-PR control remains eligible.
- [Blocker] Finish the Round 2 repository-binding fix. Observed input: with `--repo github.com/o/r` and a public resolver response, the probe emits three subsequent reads with `-R o/r` and no checkout cwd. The accepted host is discarded at `stale_issues.py:49–62,68–70,117–118`; the close and summary reuse that bare value at `SKILL.md:94–105`. Tier 1's PR read examples also lack the repository argument at lines 60–62. `gh help issue close` and `gh help environment` exit 0 and document `-R [HOST/]OWNER/REPO` and `GH_HOST` for commands without a specified or inferred host. This is a command-target mismatch with the one-repo requirement, even though V10 rejects a non-public resolver response. Affected scope: a host-qualified public resolver or checkout-based resolution with later commands run in another CLI context. Carry the canonical public repository selector into explicit arguments for all evidence reads, fresh scans, closes and the summary, or stop before issuing an unbound command. Falsifier: stub a public resolver from a different invoking cwd and inspect every read and would-write for `github.com/o/r`, or observe refusal before any further repository operation. The probe measures command arguments without requiring a GitHub request.

Both findings use this read-only probe with in-process responses. Exit 0.

```bash
python3 -I - <<'PY'
import contextlib, io, json, runpy, sys
m = runpy.run_path("skills/3-weekly/stale-issues/scripts/stale_issues.py")
sha = "a" * 40
prs = [dict(number=n, title="Work", body="Refs #12", headRefName="work", mergeCommit={"oid": sha}) for n in range(50, 61)]
prs[-1]["body"] = "Fixes #12"
targets = []
def read(cmd, cwd=None):
    key = tuple(cmd[1:3])
    if cmd[0] == "git":
        return {"remote": "git@github.com:o/r.git", "log": sha + " baseline", "rev-parse": sha}[cmd[3]]
    if "-R" in cmd:
        targets.append((cmd[-1], cwd))
    return json.dumps({("repo","view"): dict(nameWithOwner="o/r", defaultBranchRef={"name":"main"}, url="https://github.com/o/r"),
        ("issue","view"): dict(number=12, title="Ship", body="Show status", state="OPEN", labels=[], comments=[]),
        ("pr","list"): prs if "merged" in cmd else []}[key])
m["main"].__globals__["run"] = read
sys.argv = ["stale_issues.py", "--repo", "github.com/o/r", "--repo-root", "/target", "--base", "main", "--only", "12"]
def row():
    with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
        m["main"]()
    return json.loads(out.getvalue())["issues"][0]
a = row()
prs[-1]["body"] += ". Keep #12 open until deploy."
b = row()
print(a["bucket"], a["closes_kw"], [p["number"] for p in a["evidence"]], "row unchanged:", a == b)
prs.pop(0)
a = row()
prs[-1]["body"] = "Fixes #12"
print("10 PR control, evidence changed:", a["evidence"] != row()["evidence"])
print("public resolver, subsequent -R targets and cwd:", targets[:3])
PY
```

```text
T1 [60] [50, 51, 52, 53, 54, 55, 56, 57, 58, 59] row unchanged: True
10 PR control, evidence changed: True
public resolver, subsequent -R targets and cwd: [('o/r', None), ('o/r', None), ('o/r', None)]
```

- [Pass] An edited **retained** PR changes evidence at fixed issue content and merge SHA (ten-PR control above, `replay-output.txt:5–6`). The script refuses a non-public resolver and foreign origin (`stale_issues.py:49–55`, `replay-output.txt:7`, `smoke-output.txt:18–24`). The host-specific URL, same-repo shorthand, foreign shorthand, keyword and branch cases agree with `smoke-output.txt:40–66`; an open PR with a public same-repo issue URL holds the issue while the other-repo and other-host cases remain eligible (`replay-output.txt:8–11`). Both the first scan and pre-close scan require a successful fetch and use the same repo, root and base (`SKILL.md:23–36,84–93`).
- [Pass] Tier 0 is read-only and implements the ordered buckets, host/checkout refusal, open-PR cap, non-OPEN skips, marker and content fingerprint (`stale_issues.py:25–33,48–77,91–119`). The tracker exception was deliberately removed and KEEP rows remain unmarked (seeded plan 76–81,93–97). Tier 1 uses at most three parallel read-only Haiku agents at medium effort when supported. Both eligible buckets require higher-tier base-code review, the leave-open rules and high or medium confidence before close, and the summary includes the required counts and reasons (`SKILL.md:58–108`).
- [Pass] The recorded #1285 missing platform condition is a KEEP with zero closes (`SUMMARY.md:81–88`). Missing issue, empty evidence reads, cap and valid all-closed behavior are distinguishable in source or receipts (`stale_issues.py:25–28,59–76,101–115`, `smoke-output.txt:13–16,28–39`). The refreshed receipts carry three would-closes and twelve no-closes, consistent with `provenance.jsonl:1–6` and `replay-output.txt:1–17`. The base-advance reread remains unexercised. The classified gate is [Unverified — needs clone run], disclosed at `SUMMARY.md:90–94`. No Reviewer phase gate was specified.
- [Pass] The 40/25/50/70 rating matches the neutral appeal and effort rationale (seeded plan 266–271, `releases.sql:1101`). The inspected weekly skill and index row (`ARCHITECTURE.md:128`) contain one read script and one existing-CLI write procedure. The Producer's path census shows no new suite, gate or `utils/py` path. I found no separate pre-existing defect in the supplied files. The nearest graph generation (2026-11-29T05:15:28Z) lacks the task paths, so the review uses direct source. The branch-wide census relies on the Producer's receipt under the no-git instruction.

Handing off to Producer (claude-a) to address the two blockers and return them for review if another round is authorized.

### Producer · Round 3 dispositions (cap reached; not re-reviewed)

Both blockers are accepted and fixed in the commit that follows this thread's last review (see `git log`), but the 3-round cap is exhausted (`STATUS: Escalated`), so these fixes carry **no reviewer verdict**.

- **Blocker, evidence capped at ten entries — Implemented.** Every PR entry is kept in `evidence`; only commit entries are capped at ten (a commit SHA is immutable, so a cap cannot hide an edit). `probe-evidence-selector.py` runs the reviewer's eleven-PR fixture: an edit to the closing PR 60 changes the evidence, and the ten-PR and unchanged controls behave as before.
- **Blocker, host-qualified selector not carried — Implemented.** The script builds `github.com/OWNER/NAME` after the host and identity checks and passes it to every `gh` read and as the JSON `repo`, which `SKILL.md` already uses for the fresh scan comparison, the close and the summary; Tier 1's `gh pr view`/`gh pr diff` examples now carry `-R <repo>`. The probe prints one `-R` target, `github.com/o/r`.

Receipts were rerun against the fixed script (smoke, replay, regex probe 25/0 bad, TLS control).

swept file: yes

### Producer · Round 4 (operator-authorised, final)

Operator decision, 2026-12-01: one more final Codex QA round, round 4, is authorised on the current head. It is the last one; there will be no round 5. The head under review carries the round-3 fixes (every PR kept in `evidence`; host-qualified `github.com/OWNER/NAME` selector on every `gh` call and in the JSON) together with refreshed receipts (`TESTS-RESULTS/2026-11-30+GH-1738/`, including `probe-evidence-selector.py`, which reproduces your round-3 probes against the fixed script). Please review the whole head against the Definition of Done and the earlier rounds' findings, and grade any remaining finding precisely (Form 1 evidence for a blocker, as before) so the Producer can remediate it.

swept file: yes

### Reviewer · Round 4

swept file: yes

VERDICT: FAIL

Basis: The Round 3 fixes hold. The final close instructions still permit reuse of QA from a different base snapshot when the branch rolls back.

- [Blocker] Require fresh base-code QA on every changed base SHA, including a rollback. Observed input: with a merged PR 50 at `bbbbbbbb…` citing #12 and an open issue with no matching commit subjects, the probe below returns an identical T1 row after the base moves back to `aaaaaaaa…`. `stale_issues.py:74–75,81–87,115–119` reports the new base SHA separately and still lists the historical merged PR. `SKILL.md:84–93` accepts unchanged evidence/content and says to re-read the base only if the SHA “advanced.” The seeded plan repeats that condition at 186–192. On a backwards move every stated close predicate can pass without a fresh code read, contradicting the acceptance-on-base guard at `SKILL.md:68–72,78–81,105–106`. Affected scope: a reviewed close candidate with a backwards or non-fast-forward base change that leaves the issue row equal. Route any unequal base SHA through the existing acceptance review on the fresh SHA before closing. Falsifier: review #12 on a tip containing the delivered change, then return its parent as the fresh tip with unchanged PR/issue metadata. The rollback must produce zero would-closes when the acceptance code is gone, and the equal-tip control can still proceed.

  Read-only in-process probe. All CLI reads are stubbed and no subprocess ran.

  ```bash
  python3 -I - <<'PY'
  import contextlib, io, json, runpy, sys
  p = "skills/3-weekly/stale-issues/scripts/stale_issues.py"
  m = runpy.run_path(p)
  old, delivered, newer = "a"*40, "b"*40, "c"*40
  base = delivered
  def read(cmd, cwd=None):
      if cmd[0] == "git":
          return {"remote": "git@github.com:o/r.git", "log": base + " baseline", "rev-parse": base}[cmd[3]]
      return json.dumps({("repo","view"): dict(nameWithOwner="o/r",defaultBranchRef={"name":"main"},url="https://github.com/o/r"),
          ("issue","view"): dict(number=12,title="Ship",body="Show status",state="OPEN",labels=[],comments=[]),
          ("pr","list"): [dict(number=50,title="Work",body="Fixes #12",headRefName="work",mergeCommit={"oid":delivered})] if "merged" in cmd else []}[tuple(cmd[1:3])])
  m["main"].__globals__["run"] = read
  sys.argv = [p, "--repo", "github.com/o/r", "--base", "main", "--only", "12"]
  def scan():
      with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
          m["main"]()
      return json.loads(out.getvalue())
  reviewed = scan()
  for movement, base in [("unchanged",delivered),("forward",newer),("rollback",old)]:
      fresh = scan()
      print(movement, "base:", reviewed["base_sha"][:8], "->", fresh["base_sha"][:8],
            "row equal:", reviewed["issues"] == fresh["issues"], "bucket:", fresh["issues"][0]["bucket"])
  PY
  ```

  Exit 0. Decisive output:

  ```text
  unchanged base: bbbbbbbb -> bbbbbbbb row equal: True bucket: T1
  forward base: bbbbbbbb -> cccccccc row equal: True bucket: T1
  rollback base: bbbbbbbb -> aaaaaaaa row equal: True bucket: T1
  ```

- [Pass] The earlier evidence and selector blockers are resolved. All matching PR entries survive, including PR 60 in the eleven-PR receipt, and its title/body fingerprint changes when edited. Repo resolution and origin validation precede construction of `github.com/OWNER/NAME`, which all subsequent Tier 0 reads, the JSON, the Tier 1 PR examples and both Tier 2 writes carry (`stale_issues.py:49–71,81–87,115–119`; `SKILL.md:60–62,84–101`; `smoke-output.txt:37–40`). The earlier explicit repo/root/base arguments, successful-fetch check, foreign-host/checkout refusal and evidence-edit recheck remain in place (`SKILL.md:23–41,84–93`; `smoke-output.txt:17–33`; `replay-output.txt:3–9`).
- [Pass] Tier 0 implements HOLD → SWEPT → UMBRELLA → T1 → T2 → NONE, refuses the capped open-PR read at exit 3, skips non-OPEN in `--only`, and records the issue digest and prior-sweep marker. Its calls are read-only (`stale_issues.py:25–33,49–78,96–120`). The bounded reference cases cover same-repo shorthand and canonical URLs, foreign slugs/hosts, closing keywords, branches and numeric boundaries (`smoke-output.txt:44–70`; `replay-output.txt:8–11`). [#1738](https://github.com/HiQS-Labs/XYZ-forge/issues/1738)'s scoped open-PR text check covers title, body and branch (`stale_issues.py:70–73,92–94`). GitHub Development-sidebar links without a text/branch match are outside this approved input set (seeded plan 118–138); keep the coverage claim scoped to that set.
- [Pass] Tier 1 is parallel, read-only, Haiku at medium effort where supported, and capped at three. Tier 2 re-verifies acceptance on base for both paths, applies leave-open rules, checks reachability/readability for commit-only cases, requires cited evidence at high or medium confidence, and writes one summary with the requested counts and reasons (`SKILL.md:58–108`). The removal of the tracker exception and re-judging unmarked KEEP rows are deliberate (seeded plan 76–81,93–97,201–202). The all-ticked merge sequence stays report-only (`replay-output.txt:16`).
- [Pass] Smoke and replay agree with the outcome counts in `provenance.jsonl:1–6`: 75 rows, three would-closes and twelve no-closes (`smoke-output.txt:1–33,41–43`; `replay-output.txt:1–16`). Empty merged and commit evidence fails before producing rows (`stale_issues.py:74–78`), and #1285 stays open with zero close commands because the platform condition is absent from the base code (`SUMMARY.md:82–89`). The replay uses a fixed base SHA (`replay-output.txt:17`); classified qualification and pre-push remain pending (`SUMMARY.md:99–103`, `provenance.jsonl:7`). [Unverified — needs clone run] No Reviewer phase gate was specified.
- [Nit] Refresh the stale selector references in the closeout docs and receipt command extractor. Seeded plan 108–116 and `stale_issues.py:51` still describe unqualified post-resolution `-R`, and `SUMMARY.md:63` prints an unqualified positive example. `cases.sh:43–48` looks for `gh(slug, …)`, so the printed command list in `smoke-output.txt:35` omits the actual `gh(sel, …)` sites. Use the host-qualified examples and enumerate the current read call sites.
- [Pass] The stored 40/25/50/70 rating, neutral appeal and absent override match the seeded plan 269–274 and `releases.sql:1101`. The index has one weekly skill (`ARCHITECTURE.md:128`), with one read script and one existing-CLI write procedure (`stale_issues.py:25–33`; `SKILL.md:94–101`). Within the supplied census and inspected paths the receipt helpers are standalone manual checks, with no suite registration or `utils/py` additions. I found no separate pre-existing defect in the supplied files. The canonical graph had no coverage for the task paths, so the findings use direct source. Branch-wide path verification relies on the Producer's census because this turn prohibits Git commands.

Handing off to Producer (claude-a) to address the rollback guard. Round 4 is exhausted and escalation requires operator disposition.

### Producer · Round 4 dispositions (last round; remediated after review, unreviewed)

Round 4 is the operator's last authorised round (`STATUS: Escalated`). The blocker and the nit are accepted and remediated; there is no further review, so these changes carry **no reviewer verdict**.

- **Blocker, base moved (advance, rollback or rewritten branch) while the row stays equal — Implemented.** `SKILL.md` Tier 2 step 3 and the plan now require repeating the acceptance check against the code at the fresh base whenever the fresh `base_sha` differs from the reviewed one for any reason, and drop a row whose acceptance code is not on the fresh base. Replay V11 shows the mechanical predicate (`base_sha` differs while PR, issue and evidence are equal -> NO CLOSE until the re-read); the unchanged-base positive (V0) still proceeds. The read itself remains a model step.
- **Nit, stale selector references — Implemented.** The plan's Repo identity paragraph, the script comment at the host check, `SUMMARY.md`'s printed positive example (now `-R github.com/BinoidCBD/LTVera-Pandas`) and the call-site extractor in `cases.sh` (now matches `gh(sel, ...)`; it lists `repo view`, `issue view`, `issue list` and both `pr list` sites) were refreshed.
- Receipts were regenerated against the final script; the sample repo's base had moved (new tip 7416947a), so the main-path counts and spot checks were redone and recorded.

swept file: yes

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
