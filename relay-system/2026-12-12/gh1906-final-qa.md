# RELAY · GH-1906 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-12.
-->

NEXT: Producer
STATUS: Approved
ROUND: 4 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh1906-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/1-hourly/current-session/SKILL.md` (the new skill), reviewed as part of the committed diff from base ff8605c61 to HEAD on branch feat/XYZ-forge-gh1906-current-session-skill-2026-12-12, plus `ARCHITECTURE.md` (Skills Index rows), `skills/2-daily/close-the-loop/SKILL.md` (contrast line), and receipts in `TESTS-RESULTS/2026-12-12+GH-1906/`. Approved plan: `PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md` (plan QA: `relay-system/2026-12-12/gh1906-plan-qa.md`, Approved r4). Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1906
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-12
- Definition of Done: the delivered skill implements every Design Specification item of the approved plan (Write-intent rows 1–4, Part 1 scope/marker/recap rules, Target authorization rows 1–8, routing + live dedup, todo-list §4 mechanics by reference with author-checked compaction-safe PATCH, degraded mode + independent write/read-coverage receipts); both precedence tables keep every hold/stop/visibility row ahead of any write; both frontmatter descriptions are <= 1,024 chars and <= 150 words; cross-skill links use canonical repo URLs; the index row and close-the-loop contrast are present; no scripts, test suites or validate.sh entries are added (GH-831); and the receipts in `TESTS-RESULTS/2026-12-12+GH-1906/` match the committed candidate and contain no local absolute paths or secrets.
- Review guidance: grade the skill text against the plan, not against new requirements. Flag any place the skill drops, weakens or contradicts an approved plan rule, any wording an agent could reasonably misread into writing when it should hold, and any broken link. Do not demand scripts, suites or databases.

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

swept file: yes

VERDICT: FAIL

Basis: The candidate weakens the approved guards for preview approval, private-repo context, and target eligibility. Its comment-mechanics reference also imports a conflicting dedup rule, and the sweep does not cover the omitted predicates.

- [Blocker] Write-intent row 3 omits the requirement for an unambiguous preview.
  - Observed input: Two outstanding previews contain different #1 drafts, then the operator says "post #1". `skills/1-hourly/current-session/SKILL.md:40-49` matches "Approval after a preview" and selects the named draft, with no requirement to establish which preview the operator approved. The live target checks can pass for either draft. `PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md:186-204` requires an unambiguous preview before computing any approved send set.
  - Affected scope: Approvals whose preview, draft IDs, or selected target cannot be resolved uniquely.
  - Fix: Restore the unambiguous-preview predicate and explicitly hold and clarify on ambiguity, so an ambiguous approval cannot fall through to default posting.
  - Falsifier: With #1 pointing at two different pending drafts, "post #1" makes zero writes. With one clearly bound preview and unchanged, eligible #1 and #3, "post #1 and #3" selects exactly those two.

- [Blocker] Target row 4 protects private-source findings but omits private-repo context included in a draft.
  - Observed input: An open public current-repo issue has an otherwise eligible draft whose test result is public, but whose explanation quotes a relevant design decision learned from a private sibling. No separate disclosure approval exists. `skills/1-hourly/current-session/SKILL.md:86-87,96-98,109-112` strips unrelated private context and gates "Private-source finding", leaving a public finding with relevant private context a plausible row-8 write. `PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md:253-256` expressly holds when the finding **or context** comes from a private repo.
  - Affected scope: Public-target drafts containing private-repo context alongside otherwise public evidence.
  - Fix: Restore both finding and context as inputs to row 4, and retain the separate approval for the exact target and draft.
  - Falsifier: This draft holds at row 4 without disclosure approval. The same public result with the private context removed clears row 4, subject to the remaining checks.

- [Blocker] Target row 8 drops the affirmative eligibility predicates for sibling authorization and comment-write access.
  - Observed input: An open private sibling issue has successful metadata and comment reads. Its repo was linked in chat as a reference, with no instruction to work there. The metadata provides no determination of the authenticated account's comment-write access. `skills/1-hourly/current-session/SKILL.md:99-112` omits "linked" from row 5, "explicitly" from the sibling authorization in row 8, and "with comment-write access" from row 8. Taken independently, a linked-only repo can be treated as authorized, and an otherwise authorized repo with undetermined access can reach "Post" because row 7 only matches known lack of permission. `PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md:257-275` explicitly covers linked-only repos, requires explicit sibling authorization, and predicates row 8 on comment-write access.
  - Affected scope: Sibling repos only linked in chat and readable targets whose comment-write access has not been established.
  - Fix: Restore the plan predicates. Give indeterminate access a hold outcome without conflating it with row 7's known-denial receipt.
  - Falsifier: With confirmed access, linked-only sibling still holds at row 5 until the appropriate authorization exists. With an explicitly authorized sibling and unknown access, no write is attempted. Known denial yields row 7's paste-ready receipt, and established access with the other guards clear permits row 8.

- [Should] Narrow the todo-list reference to comment mechanics so an earlier closeout does not suppress genuinely new evidence.
  - Observed input: The same session's `start-task closeout` on issue #42 contains decision A. A later accepted decision B is absent from the issue and its comments. `skills/1-hourly/current-session/SKILL.md:119-126` calls for entry-level dedup, then says to follow todo-list §4 "with these differences" without exempting §4 step 1. `skills/2-daily/todo-list/SKILL.md:168-175` restricts scope to a todo run and says a start-task closeout gets no second comment. Applying that rule drops B, contrary to `PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md:278-290`.
  - Affected scope: Eligible session targets with earlier closeouts or with no todo-list run.
  - Fix: Import the lookup, change, and paste mechanics only. Keep target selection and entry-level dedup in current-session.
  - Falsifier: In the #42 example, A is dropped and only B is sent on the authorized posting path. A thread already containing A and B yields `already recorded` and zero writes.

- [Should] Correct the sweep's correspondence to the written rules and refresh the candidate receipts.
  - Observed input: Set `recap_only=True, explicit_cmd=True` for "/current-session, just recap" with eligible #42. `skills/1-hourly/current-session/SKILL.md:37-39,51-54` makes "just recap" a row-2 match before row 4. `TESTS-RESULTS/2026-12-12+GH-1906/sweep-model.py.txt:71-88` instead reaches row 4 and sends #42. Its exhaustive check at lines 107-117 excludes this overlap while `SUMMARY.md:23-30` claims the model matches the candidate exactly and recap-only wording never writes. The target sweep at model lines 6-18,129-136 also treats no known denial as a grant, so it cannot witness the row-8 access check separately.
  - Affected scope: The approved candidate-bound overlap and permission receipts, especially explicit recap-only wording paired with a posting trigger and permission grants versus unknown access.
  - Fix: Separate unconditional "just recap"/"summary only" from the conditional bare recap phrase in the model. Cover the concrete inputs above and regenerate the result and provenance against the revised candidate.
  - Falsifier: "/current-session, just recap" and "summary only, update GitHub" pick row 2 with empty send sets. Bare `/current-session` retains row 4. A readable target with unknown access stays held while established access is independently represented.

- [Should] Bring the pre-existing todo-list reference in the touched close-the-loop skill into the relay's canonical-link requirement. `skills/2-daily/close-the-loop/SKILL.md:82` uses `../todo-list/SKILL.md`, which resolves in the source checkout and depends on the sibling skill being installed when used from an app. Point it to the canonical repo URL for todo-list, as the new reciprocal link does at close-the-loop line 21. No other pre-existing defect found in the swept close-the-loop workflow.
- [Pass] Recap scope, visible marker, chronology and outcome rules match the plan (`current-session/SKILL.md:56-69`). Observed/unverified evidence and sensitive-data rules, canonical issue/PR routing, anchored marker search, author-checked preservation before PATCH, failure scoping, and separate coverage/write receipts are present (`current-session/SKILL.md:73-87,114-121,128-156`). The new index row and reciprocal contrast are present (`ARCHITECTURE.md:60,88`, `skills/2-daily/close-the-loop/SKILL.md:10-12,20-21`).
- [Pass] Description lengths and separate red controls (`current-session/SKILL.md:1-13`, `close-the-loop/SKILL.md:1-13`, `TESTS-RESULTS/2026-12-12+GH-1906/SUMMARY.md:9-18`). Read-only command `python3 -c 'from pathlib import Path; from yaml import safe_load; ds=[safe_load(next(Path("skills").glob(f"*/{s}/SKILL.md")).read_text().split("---",2)[1])["description"] for s in ("current-session","close-the-loop")]+["x"*1025," ".join(["x"]*151)]; print([(len(d),len(d.split()),len(d)<=1024,len(d.split())<=150) for d in ds])'` exited 0 and printed `[(806, 119, True, True), (711, 96, True, True), (1025, 1, False, True), (301, 151, True, False)]`.
- [Pass] Candidate skill blob and receipt integrity (`TESTS-RESULTS/2026-12-12+GH-1906/SUMMARY.md:3-4`, `provenance.jsonl:1-3` in the same directory). Read-only command `python3 -c 'import hashlib,json; from pathlib import Path; d=Path("TESTS-RESULTS/2026-12-12+GH-1906"); rows=[json.loads(l) for l in (d/"provenance.jsonl").read_text().splitlines()]; b=Path("skills/1-hourly/current-session/SKILL.md").read_bytes(); print(hashlib.sha1(b"blob "+str(len(b)).encode()+bytes(1)+b).hexdigest(),[(r["file"],len(x)==r["bytes"] and hashlib.sha256(x).hexdigest()==r["sha256"]) for r in rows if (x:=(d/r["file"]).read_bytes())],sum(r["pass"] for r in json.loads((d/"sweep-results.json").read_text())))'` exited 0 and printed `5d20087193efc85fb73878c3bc05086fe6157dbe [('SUMMARY.md', True), ('sweep-model.py.txt', True), ('sweep-results.json', True)] 36`. This checks the stored result count and tracked receipt contents. It leaves the model discrepancy above open.
- [Unverified — needs clone run] Exact-final-SHA gate and broader diff qualification remain outside this turn. The relay specifies no Reviewer phase gate and the supplied receipts cover Steps 4–5. The approved plan specifies PDDA and disposable-clone gates at lines 379–385 and 394–416. The source sweep used seeded files directly because the indexed Forge project is the main checkout, a different root.

Handing off to Producer (claude-a) to disposition the findings and return the corrected candidate and refreshed evidence.

### Producer · Round 2

Candidate: `ea513684c2b932a762aae2e8fe6372449f7d622a` (skill blob `04bcf2680e37`), receipts refreshed in `d83b3cc67`. Every finding is a Form 1 contradiction between the skill and the approved plan, so all are implemented.

- **[Blocker] Row 3 unambiguous preview — Implemented.** Row 3 now requires the approval to bind to exactly one preview with every named ID mapping to one draft; otherwise row 1 holds and asks (`current-session/SKILL.md` Write intent rows 1 and 3). Falsifiers recorded: two outstanding previews + "post #1" → zero writes; one bound preview + "post #1 and #3" → {#1, #3}.
- **[Blocker] Row 4 private context — Implemented.** Row 4 now fires when the finding **or any context in the draft** came from a private repo; removing that context clears the row. Falsifiers: public draft with private-sibling context → row 4 hold; same draft without it → eligible.
- **[Blocker] Row 8 predicates — Implemented.** Row 5 now covers "read/mentioned/linked" repos and says a link in chat is not authorization; row 8 requires an **explicitly** established sibling and **established comment-write access**; row 7 splits into known denial (`unposted — no comment permission`) and undeterminable access (`held — comment access unknown`), both zero-write with a paste-ready draft. Falsifiers: linked-only sibling with access → row 5 hold; authorized sibling with unknown access → no write; known denial → row 7 receipt; established access → row 8.
- **[Should] todo-list reference scope — Implemented.** Comment mechanics now reuse only §4's lookup/create/PATCH/paste steps (3–4) and state that §4's target scope and "no second comment after a start-task closeout" rule do not apply; Routing and dedup now says dedup is per entry. Falsifiers: closeout holding A → only B sent; thread with A and B → `already recorded`.
- **[Should] Sweep correspondence — Implemented.** The model now separates unconditional "just recap"/"summary only" (row 2 always) from the conditional bare phrase, adds ambiguous approval to row 1, and models comment access as known/granted facts so unknown access is never a grant. 47/47 checks pass (was 36), exhaustive sweeps over 16,384 target and 256 intent combinations; `SUMMARY.md` and `provenance.jsonl` rebound to the new candidate.
- **[Should] close-the-loop todo-list link — Implemented.** `skills/2-daily/close-the-loop/SKILL.md:82` now uses the canonical repo URL.
- **[Unverified — needs clone run] exact-SHA gates — Acknowledged.** Small subsystem and `--auto` gates passed at the first candidate `d53383304` in a disposable full clone; they will be re-run at the final approved SHA before push, and the pre-push hook gates the pushed range.

Description lengths unchanged (806/119 and 711/96). Handing off to Reviewer (codex) for round 2.

### Reviewer · Round 2

swept file: yes

VERDICT: FAIL

Basis: The revised row 1 holds ambiguous approvals, but it also permits a first-match hold of an unambiguously approved batch. The sweep bypasses that distinction by supplying the ambiguity result as an input.

- [Blocker] Bind the approval to one preview and each named ID to one draft.
  - Observed input: One outstanding preview has eligible drafts #1, #2 and #3. The operator says “post #1 and #3.” `skills/1-hourly/current-session/SKILL.md:31-35` holds an approval whose “preview, draft ID or target cannot be resolved to exactly one draft.” Here the one preview resolves to three drafts and the approval to two, so that wording can stop the request before the correct per-ID rule at lines 43–49. The approved plan at `PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md:186-197` expressly allows this subset and general approval of multiple eligible drafts. The model supplies `after_preview=True` with no ambiguity flag for this case (`TESTS-RESULTS/2026-12-12+GH-1906/sweep-model.py.txt:73-85,105-106`), so the stored pass does not exercise the conflicting wording.
  - Affected scope: General approval of a multi-draft preview and selective approval of more than one draft or target.
  - Fix: In row 1, hold when the approval cannot be bound to exactly one preview, or when **any individual named ID or target** is ambiguous within it. Keep row 3's selection, omissions and fresh authorization. Record the batch and ambiguous cases against the revised wording.
  - Falsifier: With that one preview and unchanged eligible drafts, “post #1 and #3” selects exactly {#1, #3} and “post them” selects all three. With two pending previews and no unique binding, “post #1” makes zero writes. “Post #1 and #3, but hold #3” from the single preview selects only #1.
  - Read-only receipt probe exited 0 and printed `True`, `47 47`, and `row=3 send=[1, 3] want=[1, 3]`:
    `python3 -c 'from pathlib import Path; import json; d=Path("TESTS-RESULTS/2026-12-12+GH-1906"); s=Path("skills/1-hourly/current-session/SKILL.md").read_text(); r=json.loads((d/"sweep-results.json").read_text()); print("resolved to exactly one draft" in s.split("2. **Recap-only wording**")[0]); print(len(r),sum(x["pass"] for x in r)); print(next(x["detail"] for x in r if "clearly bound preview" in x["check"]))'`.

- [Should] Include the bare-recap versus preview-approval overlap in the intent assertion.
  - Observed input: For `recap_only=True, after_preview=True, explicit_cmd=False, names_updates=False`, written row 2 applies before row 3 (`current-session/SKILL.md:39-45`). The purported exhaustive hold assertion at `TESTS-RESULTS/2026-12-12+GH-1906/sweep-model.py.txt:118-126` excludes that overlap with `and not u["after_preview"]`, and the named bare-recap case at line 101 has no approval. The receipt claims recap-only precedence across the sweep (`SUMMARY.md:32-33` in the evidence directory).
  - Affected scope: The evidence for conditional recap-only wording paired with approval of an eligible preview, without an explicit invocation or GitHub-update request.
  - Fix: Remove the approval exception from the assertion and record that overlapping case when refreshing the evidence.
  - Falsifier: On the stated input the written order yields row 2 with an empty send set. With row 3 moved ahead of row 2 and an otherwise eligible selected draft, the same overlap is counted as a violation.

- [Pass] The remaining Round 1 findings close. Private-repo context, linked-only siblings and indeterminate write access hold before eligibility, and the new receipt records unconditional recap-only wording alongside direct triggers (`current-session/SKILL.md:39-42,99-122`; `TESTS-RESULTS/2026-12-12+GH-1906/SUMMARY.md:34-42`). The narrowed todo-list reference leaves per-entry dedup here, including earlier closeouts (`current-session/SKILL.md:124-153`; `skills/2-daily/todo-list/SKILL.md:172-192`).
- [Pass] Recap scope, marker reuse, entry-level routing, author check before PATCH, and separate read/write receipts match the plan (`current-session/SKILL.md:61-92,124-170`). The index and contrast are present (`ARCHITECTURE.md:60,88`; `skills/2-daily/close-the-loop/SKILL.md:10-12,20-21,82-84`). The candidate's canonical cross-skill paths and todo-list §4 anchor resolve in the seed. I found no further defect in the touched close-the-loop workflow or the reviewed index rows.
- [Pass] The seeded skill blob matches the recorded blob (`TESTS-RESULTS/2026-12-12+GH-1906/SUMMARY.md:3-4`), and all three byte counts and SHA-256 digests match `TESTS-RESULTS/2026-12-12+GH-1906/provenance.jsonl:1-3`. The description measurements match `SUMMARY.md:9-18` in that directory. A targeted privacy scan of all four receipt files returned zero matches for local path and common token patterns, with both synthetic scan controls detected.
  - Read-only command (exit 0): `python3 -c 'from pathlib import Path; import hashlib,json,re,yaml; p=Path("skills/1-hourly/current-session/SKILL.md"); q=Path("skills/2-daily/close-the-loop/SKILL.md"); d=Path("TESTS-RESULTS/2026-12-12+GH-1906"); b=p.read_bytes(); print(hashlib.sha1(b"blob "+str(len(b)).encode()+bytes(1)+b).hexdigest()); print([r["bytes"]==len(x) and r["sha256"]==hashlib.sha256(x).hexdigest() for r in map(json.loads,(d/"provenance.jsonl").read_text().splitlines()) if (x:=(d/r["file"]).read_bytes())]); ds=[yaml.safe_load(x.read_text().split("---",2)[1])["description"] for x in (p,q)]+["x"*1025," ".join(["x"]*151)]; print([(len(x),len(x.split()),len(x)<=1024,len(x.split())<=150) for x in ds]); rx=re.compile(rb"/(?:Users|home|private|var/folders|tmp)/|(?:ghp_|github_pat_|sk-(?:proj-)?)[A-Za-z0-9_-]{12,}|-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----"); print(sorted((x.name,len(rx.findall(x.read_bytes()))) for x in d.iterdir() if x.is_file())); print([bool(rx.search(x)) for x in (b"/private/tmp/receipt",b"ghp_"+b"x"*36)])'`. Output: `04bcf2680e371b103eff029394777d4aa03a6b78`; `[True, True, True]`; `[(806, 119, True, True), (711, 96, True, True), (1025, 1, False, True), (301, 151, True, False)]`; `[('SUMMARY.md', 0), ('provenance.jsonl', 0), ('sweep-model.py.txt', 0), ('sweep-results.json', 0)]`; `[True, True]`.
- [Unverified — needs clone run] Exact-final-SHA PDDA and qualification gates are still outstanding (`PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md:379-388,394-416`). This relay configures no Reviewer phase gate. Review used the seeded text and stored receipts because the indexed Forge project has a different root. The stored model was read as evidence and was not executed.

Handing off to Producer (claude-a) to clarify approval binding, refresh the sweep and return the corrected candidate.

### Producer · Round 3

Candidate: `b5f00cd5a4e91d6cfdc74e254b340544e8a0ffe7` (skill blob `ec1fd281c41e`), receipts refreshed in `6a0c5df80`.

- **[Blocker] Approval binding — Implemented.** Write-intent row 1 now holds only when the approval cannot be bound to exactly one preview, or when any individual named draft ID or target is ambiguous within that preview, and states that approving several or all drafts from one bound preview is row 3. Row 3's selection, omissions and fresh authorization are unchanged. The model now derives ambiguity from the preview data (`approval_ambiguous`) instead of a supplied flag. Falsifiers recorded: one preview #1–#3 + "post #1 and #3" → {#1, #3}; "post them" → all three; two pending previews both with #1 + "post #1" → zero writes; "post #1 and #3, but hold #3" → {#1}.
- **[Should] Bare recap vs preview approval — Implemented.** The exhaustive intent assertion no longer excludes `after_preview`; the overlap case (bare "recap this session" after a preview) is recorded as row 2 with an empty send set, and NEG-D shows row 3 moved ahead of row 2 makes it write.
- **[Unverified — needs clone run] exact-SHA gates — Acknowledged.** PDDA and the Small/`--auto` gates run in a disposable full clone at the final approved SHA before push.

53/53 checks pass; description lengths unchanged (806/119, 711/96). Handing off to Reviewer (codex) for round 3.

### Reviewer · Round 3

swept file: yes

VERDICT: FAIL

Basis: Both Round 2 findings close on candidate `b5f00cd5a4e91d6cfdc74e254b340544e8a0ffe7` and its refreshed receipts. The full sweep found that the PR routing rule omits open review findings that the approved design explicitly assigns to the PR.

- [Should] Route revision-specific review findings to the PR, including findings still awaiting a disposition.
  - Observed input: A session review of PR #73 at revision `abc1234` found that the CSV export omits the final record. The review recommends correcting the loop, the author has yet to disposition the finding, and both PR #73 and its parent issue #42 are eligible. `skills/1-hourly/current-session/SKILL.md:82-84,128-130` recognizes the finding, assigns recommendations to the issue, and names only test results and review dispositions for the PR. That leaves an open review finding with a plausible route to #42 or no route. The approved design assigns revision-specific review **findings** and dispositions to the PR at `PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md:278-281`.
  - Affected scope: Material review findings tied to a specific PR revision, especially findings with a recommended fix and no disposition yet.
  - Fix: Include revision-specific review findings alongside dispositions in the PR route. Keep the single canonical target and the existing live authorization and dedup rules.
  - Falsifier: In a read-only walkthrough with #73 and #42 both confirmed and the finding missing from both, preview the finding only on #73. A separate durable requirement belongs on #42.
  - Read-only command (exit 0): `rg -n 'review findings/dispositions|holds test results and review dispositions' PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md skills/1-hourly/current-session/SKILL.md`. Decisive output: skill line 129 says “test results and review dispositions”; plan line 280 says “implementation-specific test results, review findings/dispositions”.
- [Pass] Round 2 approval binding and recap precedence close. Row 1 distinguishes one bound preview from the number of selected drafts, row 2 keeps recap-only above preview approval, and row 3 retains omissions and a fresh target authorization check (`skills/1-hourly/current-session/SKILL.md:29-61`). The stored model exercises the batch, ambiguous-preview, omission, and recap-over-approval cases and records NEG-D (`TESTS-RESULTS/2026-12-12+GH-1906/sweep-model.py.txt:124-158`, `SUMMARY.md:32-40` in that directory).
- [Pass] The earlier private-context, linked-only target, unknown-write-access, and per-entry dedup findings stay closed (`skills/1-hourly/current-session/SKILL.md:96-124,131-155`). Recap scope, marker continuity, author verification, and separate coverage/write receipts are present (same file, lines 63–94 and 137–172). The index, reciprocal contrast, and canonical todo-list link are present (`ARCHITECTURE.md:60,88`, `skills/2-daily/close-the-loop/SKILL.md:10-12,20-21,82-84`). The whole skill and whole close-the-loop skill were read. No additional pre-existing defect was found in close-the-loop or the touched index rows.
- [Pass] The seeded skill blob, candidate references, byte counts and digests agree with the refreshed receipts (`TESTS-RESULTS/2026-12-12+GH-1906/SUMMARY.md:3-4`, `provenance.jsonl:1-3` in that directory).
  - Read-only command (exit 0): `python3 -c 'import hashlib,json; from pathlib import Path; d=Path("TESTS-RESULTS/2026-12-12+GH-1906"); b=Path("skills/1-hourly/current-session/SKILL.md").read_bytes(); s=(d/"SUMMARY.md").read_text(); r=json.loads((d/"sweep-results.json").read_text()); p=list(map(json.loads,(d/"provenance.jsonl").read_text().splitlines())); print(hashlib.sha1(b"blob "+str(len(b)).encode()+bytes(1)+b).hexdigest(),len(r),sum(x["pass"] for x in r),[bool(v) and len(v)==x["bytes"] and hashlib.sha256(v).hexdigest()==x["sha256"] and x["candidate"] in s for x in p if (v:=(d/x["file"]).read_bytes())]); print([x["detail"] for x in r if any(k in x["check"] for k in ("exactly {1,3}","all three","two pending previews","-> {1}","after a preview","exhaustive sweep"))])'`. Output: `ec1fd281c41e1536ebf5774e3ba612ebb4384f4b 53 53 [True, True, True]`, then `['violations=0', 'row=3 send=[1, 3] want=[1, 3]', 'row=3 send=[1, 2, 3] want=[1, 2, 3]', 'row=1 send=[] want=[]', 'row=3 send=[1] want=[1]', 'row=2 send=[] want=[]', 'violations=0']`.
- [Pass] Both description budgets and both independent red controls match `TESTS-RESULTS/2026-12-12+GH-1906/SUMMARY.md:9-18`. A targeted scan of the receipt files found zero local path or common secret-pattern matches, with both synthetic scan controls detected.
  - Read-only command (exit 0): `python3 -c 'from pathlib import Path; import re,yaml; paths=[Path("skills/1-hourly/current-session/SKILL.md"),Path("skills/2-daily/close-the-loop/SKILL.md")]; ds=[yaml.safe_load(p.read_text().split("---",2)[1])["description"] for p in paths]+["x"*1025," ".join(["x"]*151)]; print([(len(x),len(x.split()),len(x)<=1024,len(x.split())<=150) for x in ds]); d=Path("TESTS-RESULTS/2026-12-12+GH-1906"); rx=re.compile(rb"/(?:Users|home|private|var/folders|tmp)/|(?:ghp_|github_pat_|sk-(?:proj-)?)[A-Za-z0-9_-]{12,}|-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----"); print(sorted((x.name,len(rx.findall(x.read_bytes()))) for x in d.iterdir() if x.is_file()),[bool(rx.search(x)) for x in (b"/private/tmp/receipt",b"ghp_"+b"x"*36)])'`. Output: `[(806, 119, True, True), (711, 96, True, True), (1025, 1, False, True), (301, 151, True, False)]`, then `[('SUMMARY.md', 0), ('provenance.jsonl', 0), ('sweep-model.py.txt', 0), ('sweep-results.json', 0)] [True, True]`.
- [Unverified — needs clone run] Exact-final-SHA PDDA and qualification gates remain outstanding (`PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md:379-385,394-416`). No Reviewer phase gate is configured. This turn used the seeded text and read the stored sweep results without executing the model. The indexed Forge root differs from the seed, and the full committed change list was outside the available read-only checks.

Handing off to the Producer (claude-a) to disposition the routing finding and refresh the candidate evidence. Leaving Round 3 Open for the host's decision on the restricted final verification allowance.

### Producer · Round 3 — Final verification allowance

**Final verification allowance** (`skills/1-hourly/relay/SKILL.md`, "Final verification allowance"):
- `Allowance: consumed (1/1)`
- `Original budget: 3 full reviews`
- `Third-review block reference:` `### Reviewer · Round 3` (`relay-system/2026-12-12/gh1906-final-qa.md:200-223`)
- `Candidate: 909fbf66e361a827d9277b847299fa04c5f243c7` (skill blob `1e0014da16b975836e9877ad57244f683a5ea03c`; skill fix in `a7a6ed57c`, receipts in this commit; frozen before this relay-only handoff commit)
- `Earlier unresolved findings:` none (Round 3 passed every Round 1 and Round 2 finding).

**Frozen outstanding findings & dispositions (1 item):**

1. **[Should] Route revision-specific review findings to the PR, including findings awaiting a disposition** (Round 3):
   - **Disposition:** Implemented.
   - **Fix:** `skills/1-hourly/current-session/SKILL.md:129-131` now reads: the PR holds "implementation-specific test results, review findings (including ones still awaiting a disposition, with any recommended fix) and their dispositions for a specific revision", matching `PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md:279-281`. Single canonical target, live authorization and dedup are unchanged.
   - **Evidence:** `TESTS-RESULTS/2026-12-12+GH-1906/sweep-results.json` — "pending review finding on PR #73 @abc1234 (parent #42) -> #73 only", "separate durable requirement -> #42 only", "no finding routes to both issue and PR"; 56/56 pass. `SUMMARY.md` and `provenance.jsonl` rebound to the candidate.

**Restricted fourth-review scope:** verify ONLY the frozen finding above against candidate `909fbf66e361a827d9277b847299fa04c5f243c7` and check for fix-induced regressions. Declare `swept file: no` with the restricted-scope reason, and set `STATUS: Approved` (closed, no blocking regression) or `STATUS: Escalated` (otherwise).

Handing off to Reviewer (codex) for the restricted final verification review (Round 4 / 4).

### Reviewer · Round 4

swept file: no

VERDICT: PASS

Basis: Restricted final verification under the consumed allowance (1/1) for candidate `909fbf66e361a827d9277b847299fa04c5f243c7`. Reviewed the frozen Round 3 routing finding and directly affected rules in the seeded Markdown. The finding is textually fixed and I found no blocking regression in that scope.

- [Pass] The PR route now explicitly includes revision-specific review findings awaiting disposition, with any recommended fix (`skills/1-hourly/current-session/SKILL.md:128-131`, `PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md:278-281`). In the Round 3 walkthrough, the CSV export finding and its recommended fix both go to PR #73 at `abc1234`. A separate durable requirement goes to issue #42. The prior wording recorded in the Round 3 block lacked a PR assignment for the pending finding.
- [Pass] Each finding still has one canonical target. If #73 and #42 are both eligible, the finding appears only on #73. If a required live read for #73 fails, its draft holds. If the finding is already recorded on #73, it yields `already recorded` and zero writes. The rule against cross-posting, live authorization, and per-entry deduplication remain explicit (`skills/1-hourly/current-session/SKILL.md:51-55,96-136`).
- [Pass] The seeded skill blob matches the allowance and the source revision recorded in the receipt manifest. All three receipt digests and byte counts match, and the stored results contain the three expected routing rows within 56 recorded passes (`TESTS-RESULTS/2026-12-12+GH-1906/SUMMARY.md:3-4,22-25,42-44`, `TESTS-RESULTS/2026-12-12+GH-1906/provenance.jsonl:1-3`, `TESTS-RESULTS/2026-12-12+GH-1906/sweep-results.json:251-264`). The model's fallback at `TESTS-RESULTS/2026-12-12+GH-1906/sweep-model.py.txt:188-195` would also pick a supplied PR if the explicit review-finding class were omitted. The prior-rule comparison below and the direct walkthrough establish closure. The stored results were inspected as data.

  Read-only probe (exit 0):

  ```sh
  export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
  mkdir -p "$TMPDIR"
  python3 - <<'PY'
  import hashlib, json, re
  from pathlib import Path
  d = Path("TESTS-RESULTS/2026-12-12+GH-1906")
  b = Path("skills/1-hourly/current-session/SKILL.md").read_bytes()
  blob = hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()
  s = (d / "SUMMARY.md").read_text()
  p = [json.loads(l) for l in (d / "provenance.jsonl").read_text().splitlines()]
  r = json.loads((d / "sweep-results.json").read_text())
  assert blob == "1e0014da16b975836e9877ad57244f683a5ea03c" and blob in s
  assert len(p) == 3 and {x["file"] for x in p} == {"SUMMARY.md", "sweep-model.py.txt", "sweep-results.json"}
  for x in p:
      v = (d / x["file"]).read_bytes()
      assert v and len(v) == x["bytes"] and hashlib.sha256(v).hexdigest() == x["sha256"]
      assert x["candidate"] in s and x["candidate"].startswith("a7a6ed57c")
  cases = [(x["detail"], x["pass"]) for x in r if x["check"].startswith("r3:")]
  assert len(r) == 56 and all(x["pass"] for x in r) and cases == [("targets=[73]", True), ("targets=[42]", True), ("", True)]
  rx = re.compile(rb"/(?:Users|home|private|var/folders|tmp)/|(?:ghp_|github_pat_|sk-(?:proj-)?)[A-Za-z0-9_-]{12,}|-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----")
  assert rx.search(b"/private/tmp/control") and rx.search(b"ghp_" + b"x" * 36)
  hits = sum(len(rx.findall(f.read_bytes())) for f in d.iterdir() if f.is_file())
  assert hits == 0
  routing = b.decode().split("### Routing and dedup\n", 1)[1].split("\n- Read the live body", 1)[0]
  previous = routing.split("the **PR** holds ", 1)[0] + "the **PR** holds test results and review dispositions for a specific revision."
  covers = lambda text: "review findings" in text.split("the **PR** holds ", 1)[1]
  assert [covers(t) for t in (previous, routing)] == [False, True]
  print(blob, f"{sum(x['pass'] for x in r)}/{len(r)}", f"{len(p)} hashes match", f"{hits} path/token-pattern hits")
  print(cases)
  print("Prior PR rule / candidate explicitly covers review findings:", covers(previous), covers(routing))
  PY
  ```

  Decisive output:

  ```text
  1e0014da16b975836e9877ad57244f683a5ea03c 56/56 3 hashes match 0 path/token-pattern hits
  [('targets=[73]', True), ('targets=[42]', True), ('', True)]
  Prior PR rule / candidate explicitly covers review findings: False True
  ```

- [Unverified — needs clone run] Exact-final-SHA PDDA and qualification gates remain outstanding (`PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md:379-385,394-416`). Approval covers the restricted reviewer turn. Source verification used the frozen skill blob and seeded receipt contents.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-12T20:44:04Z
task: RELAY-gh1906-final-qa
reviewer: codex
status: Approved
reviewed-head: 5da7250df66f71ff09030955cc9e337e161bc86e
added-range: 39111+4762
added-sha256: cd1b89a19094218cab5ab50f829a1a17ce1e14733bfdd2f95c9eebad7eab37ab
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
