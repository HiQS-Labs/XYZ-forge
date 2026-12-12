# RELAY · GH-1906 plan QA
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
6. **Manual relay: commit only the relay file** (`relay(gh1906-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md` (the plan). Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1906
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-12
- Definition of Done: the plan is grounded in actual repo paths, delivers all acceptance criteria of #1906, satisfies GH-1299 Mode-before-skill, extends todo-list §4 and close-the-loop by reference without a parallel subsystem or new test suite (GH-831), keeps both precedence tables overlap-free (hold/stop/visibility ahead of post), bounds both skill descriptions to <= 1,024 chars and <= 150 words, and has falsifiable acceptance checks with red controls.

### Review packet (plan QA, GH-1414 paraphrase-first)

1. **Paraphrase-first comprehension (before reading supplementary source files):**
   Read `PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md` alone first (no author chat history).
   Write 2–5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus a short **What it's not** grounded in the plan's sections (distinguishing excluded work, deferred work, unresolved choices, and later authorization; label any inference or missing boundary).
2. **Source-backed technical validation (after the paraphrase):**
   Inspect `skills/README.md`, `skills/2-daily/close-the-loop/SKILL.md`, `skills/2-daily/todo-list/SKILL.md`, `skills/1-hourly/standup/SKILL.md`, `skills/1-hourly/idea/SKILL.md`, `ARCHITECTURE.md`, `LESSONS-LEARNED.md`, and `releases.db` (`roadmap list --json` for GH-1906). Label this part source-backed and evaluate:
   - Are claims and `file:line` citations grounded in the actual repo files at `ff8605c61`?
   - Is any requirement from #1906 missing, contradicted, or underspecified?
   - Does the plan satisfy GH-1299 ("Mode before skill") and GH-831 (no new test suites)?
   - Are both precedence tables (Write-Intent and Target Authorization) free of overlap bugs where a post/write row could fire ahead of a hold/stop/visibility row or after post-preview drift?
   - Does the plan reuse `todo-list` §4 and `close-the-loop` cleanly by reference without duplicating machinery or leaving a silent-truncation / wrong-author PATCH hole?
   - What prevents an unchanged or broken candidate from being reported as delivered (red controls for description limits, `startswith` vs `contains`, and overlap checks)?
   - Is the PRS rating (`60/45/50/85`, appeal neutral 50, no override) grounded in evidence and commensurate with the operational envelope (Markdown-only hourly skill, no scripts/daemons)?
3. **Operational envelope:** Grade strictly against #1906 requirements, commensurate complexity (`Ponytail`), and XYZ-forge's threat model. Do not demand scripts, databases, or new test suites.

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
Basis: The full plan covers the intended feature and reuses the right skills. Its preview approval path leaves the approved set and live authorization checks underspecified, and its verification sequence places one validation invocation outside the disposable-clone boundary.

swept file: yes

**What this proposes**
The plan adds an hourly /current-session skill that recaps every distinct operator request in order, with outcomes and issue/PR numbers. An explicit invocation posts missing session evidence to existing eligible GitHub threads by default, while preview and recap-only requests stay in chat. The skill reports history gaps and retains evidence when it refreshes a comment across compaction.

**How the existing system works, per this document**
close-the-loop identifies unfinished commitments and handoffs, and its explicit execution mode hands off to todo-list. todo-list §4 already owns idempotent GitHub comment closeout at queue teardown. standup renders triage with a fixed line cap, and idea handles new issue intake after operator alignment.

**What it's not**
New issues, task execution, issue/PR lifecycle edits, a parallel collector, and new test suites are outside the design. Implementation, admission, final QA and PR publication follow plan approval, with merge and global deployment outside this task. The concrete session-key construction is left to implementation. Write authority depends on the invocation and the target, with per-target authorization required for held external targets.

**Source-backed review**

I fetched the [GH-1906 acceptance criteria](https://github.com/HiQS-Labs/XYZ-forge/issues/1906). The indexed development checkout reports base `ff8605c614d070f362c536e5f9ce7116bf6035cc`, generation `2026-12-12T19:47:18Z`. Verify tier for the named sources. Coverage found matching metadata for the baseline sources and a missing base path for the seeded plan. A read-only byte comparison found the baseline sources identical to their relay-worktree copies. I read the full seeded plan in the worktree.

- [Blocker] Bind follow-up approval to the selected drafts and rerun target authorization before any write.
  - Observed input: Preview three eligible drafts, then reply `post #1 and #3`. The plan recognizes that wording, but describes the send set as the previewed eligible targets minus any struck by the operator (`PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md:179-182`). With no explicit strike, that formula includes #2. The same row specifies a live **comment** recheck as its concrete check, while target eligibility depends on repo visibility, authorized repo binding, and issue/PR state (`:213-228)). For instance, a private sibling becomes public between preview and approval while its comment list stays unchanged. The private-to-public hold applies even though the prescribed comment comparison sees no change.
  - Affected scope: Follow-up approval after a preview, including a subset, explicit omissions, and drift in a target's binding, visibility, auth, state, or eligible content.
  - Fix: Define the send set as the operator-approved draft IDs intersected with the previewed set, minus explicit omissions. Before sending, re-resolve those targets and rerun the full first-match target checks and live dedup. Hold unconfirmed or newly disallowed targets, and re-preview materially changed drafts. Keep the same hold/stop ordering when classifying an approval. For the target table, make unknown live visibility or other required read results a hold for that target and make clear that per-target consent for a held repo cannot override the independent visibility rule.
  - Falsifier: With three unchanged eligible drafts and `post #1 and #3`, exactly #1 and #3 can write. Repeat with #3 flipping from private to public and unchanged comments. #1 can write, #3 is held, #2 remains untouched. An explicit `post #1, but hold #3` likewise gives no #3 write. Run as manual instruction walks against the candidate.

- [Should] Keep the receipt accurate when only one target fails.
  - Observed input: An invocation has authorized targets X and Y. X's live lookup fails but Y's lookup and post succeed. The plan tells the agent to state that nothing was posted and live comments were unchecked, and also to continue independent targets (`PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md:250-256`). Y's successful post contradicts the blanket statement.
  - Affected scope: A mixed-result run with a failed or unavailable read/write for one target and a successful independent target.
  - Fix: Scope the degraded statement and paste block to the affected target, distinguish an unchecked read from an uncertain write, and use a session-wide zero-write statement only when the receipts support it.
  - Falsifier: X gets its failed-lookup receipt and paste-ready draft, Y gets the posted URL, and the recap contains no blanket zero-write claim.

- [Blocker] Put every `validate.sh` invocation on the disposable full-clone side of the plan.
  - Observed input: The ordered step puts `./validate.sh --auto` alongside PDDA, and puts only the subsequent Small/pre-push gate in a separate disposable qualification clone (`PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md:297-299`). The plan starts from a valued task clone (`:43`). `AGENTS.md:17-18` prohibits running `validate.sh` there, and `WORKTREE-SAFETY.md:528-538` requires bringing the exact commit into a dedicated full clone first.
  - Affected scope: Iterative and final `validate.sh` commands, including the automatic classifier path.
  - Fix: Keep standalone PDDA where allowed and explicitly run each `validate.sh` command from a separate disposable full clone. Tie the qualifying result to the exact final candidate and retain the actual selected gate and exit.
  - Falsifier: A cold implementer following Step 6 verbatim reaches the dedicated full clone before either `validate.sh` command. The final receipt identifies the candidate revision passed to Final QA and publication.

- [Should] Make the red controls fail independently and bind the walkthroughs to the delivered files.
  - Observed input: The plan calls for one over-limit synthetic string (`PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md:284-287,309-315`). A fixture that breaches both bounds stays red after either single bound is removed. Read-only Python checks of `"x"*1025`, `" ".join(["x"]*151)`, and `" ".join(["abcdefghij"]*151)` exited 0 and printed `1025 1 char_ok=False word_ok=True`, `301 151 char_ok=True word_ok=False`, and `1660 151 char_ok=False word_ok=False`, respectively. The staple marker check is already discriminating: `("Quoting for discussion: "+marker).startswith(marker)` returned False and `marker in ("Quoting for discussion: "+marker)` returned True in that same probe.
  - Affected scope: Manual evidence for either description ceiling and for precedence checks that could otherwise pass by quoting rules from the plan.
  - Fix: Run separate character-only and word-only reject cases through the same measurement used on both actual YAML fields. Bind the main/adjacent and overlap receipts to the final candidate. Require the new skill, index row and reciprocal contrast to be present. Record a controlled misordering or skipped post-preview reclassification whose walkthrough yields a wrong write, followed by the same walkthrough on the candidate.
  - Falsifier: Removing either bound makes its corresponding fixture unexpectedly pass. Reordering the post row ahead of the hold row or skipping the live visibility recheck changes the expected hold into a write on the recorded overlap input.

- [Pass] Mode-before-skill and lean scope are grounded. `skills/README.md:17-28,40-41` supports both the layout and reuse criteria. `close-the-loop/SKILL.md:15-29,41-45,68-80` covers missing handoffs and explicit execution, `todo-list/SKILL.md:166-175` owns queue teardown, and `standup/SKILL.md:53-54,73-75` caps and renders triage. `idea/SKILL.md:45,72-85` supports the issue-intake redirect. The plan excludes new suites/scripts at `:307-308` and calls for the index and contrast updates at `:258-268`. Recap scope, chronology and original requests, issue/PR identifiers, orphan routing, and evidence classes map to `:188-212,214-216`.
- [Pass] Reuse and PATCH integrity are specified at plan level. `todo-list/SKILL.md:182-191` supplies the paginated first-line lookup and clean-miss rule. The plan adds live dedup, authenticated author verification, prior-evidence preservation, and a hold on ambiguous continuity at `:229-248`, and refers to the existing review discipline at `:200-203`. The planned reciprocal description fits on paper: parsing the baseline frontmatter with `yaml.safe_load(doc.split("---",2)[1])["description"]` and measuring `len(value), len(value.split())` exited 0, yielding `591 79` for the baseline and `713 96` with the proposed sentence (`close-the-loop/SKILL.md:3-10`, plan `:265-268`). Candidate descriptions and smoke results remain implementation evidence.
- [Pass] PRS rating matches the persisted row and is proportionate to the three-document envelope (`plan:151-164,276-283`). `python3 utils/py/releases_app.py roadmap list --json > "$TMPDIR/gh1906-roadmap.json"` exited 0, and decoding the nonempty JSON for the single selected-repo row with issue number 1906 exited 0 and printed `rmi-01M9NWTHFC5WCJ6NDEZA1P4M62 [60, 45, 50, 85, None]`. Priority and severity reflect a requested, recoverable workflow gap, appeal is neutral, and cheapness reflects Markdown plus manual evidence. The recurrence count is a rationale in the plan; the ledger query establishes the persisted rating, not historical counts.

No additional pre-existing defect found in the plan sweep. No implementation or repository gate ran in this plan-review turn.

### Producer · Round 1

Addressed all four Round 1 findings directly in `PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md`:

1. **[Blocker] Follow-up approval send set & full live re-authorization — Implemented.**
   - Defined the follow-up send set explicitly as `(operator-selected draft IDs ∩ previewed set) \ explicit omissions`, so `post #1 and #3` selects only `{#1, #3}` (never `#2`) and `post #1, but hold #3` never writes `#3`.
   - Required re-resolving `owner/repo#N` and rerunning the **full** first-match Target Authorization table (binding, live visibility, auth, issue/PR state) plus live body/comment deduplication before any post-preview write; newly disallowed targets hold and materially changed drafts re-preview.
   - Updated Target Authorization row 3 to fail closed on unknown/unavailable live visibility or required reads, and explicitly stated that per-target consent for a held repo (row 4) never overrides an unresolved visibility/private-to-public hold without explicit approval of that disclosure.
   - Also specified the concrete session-key format (`Session key: <key>`: stable native session ID if exposed, else UTC `YYYYMMDDTHHMMZ`, reusing any earlier echoed key on rerun).
2. **[Should] Per-target degraded receipt accuracy — Implemented.**
   - Scoped degraded notices and `Paste to owner/repo#N` blocks to the affected target(s), distinguishing failed reads (`unposted — live lookup failed; comments not checked`) from uncertain writes (`unknown — write outcome uncertain; read back before retrying`).
   - Restricted the session-wide zero-write statement strictly to runs where every target's receipt supports zero writes.
3. **[Blocker] Put every `validate.sh` invocation inside a separate disposable full clone — Implemented.**
   - Updated Ordered Implementation Plan step 6 and Acceptance Criteria so standalone `utils/pdda/pdda.sh run` runs in the task clone while **every** `validate.sh` invocation (`./validate.sh --auto` and `./validate.sh --sequential --subsystem small` / pre-push gate) runs strictly in a separate disposable full qualification clone at the exact final candidate revision, recording the candidate SHA, selected gate, and exit code.
4. **[Should] Independent red controls & candidate-bound walkthroughs — Implemented.**
   - Split the description-ceiling red control into two independent fixtures run through the same YAML checker: char-only (`"x" * 1025`, fails char / passes word) and word-only (`" ".join(["x"] * 151)`, passes char / fails word).
   - Bound the overlap sweep and main/adjacent walkthroughs to the delivered candidate files (confirming `skills/1-hourly/current-session/SKILL.md`, `ARCHITECTURE.md` Skills Index row, and `skills/2-daily/close-the-loop/SKILL.md` contrast line), including controlled negative controls (misordered post-before-hold row and skipped post-preview live visibility recheck) and the exact subset/omission/visibility-flip/mixed-receipt scenarios.

Handing off to Reviewer (Codex) for Round 2 verification of the updated plan.

### Reviewer · Round 2

VERDICT: FAIL
Basis: The clone boundary, receipt scoping for mixed outcomes, and discriminating red controls improved. The first-match tables still conflict with the planned selective omission and leave no clear route from explicit third-party consent to an eligible write. One receipt sentence conflates reads with writes, and the issue requires echoing the full comment marker.

swept file: yes

**What this proposes**
An hourly Markdown skill recaps distinct operator requests chronologically, including canceled and unanswered asks, and reports any missing history. Explicit invocation also records missing evidence on eligible existing GitHub threads. A preview scopes later approval to selected drafts and requires fresh target and content checks before writing.

**How the existing system works, per this document**
`close-the-loop` finds missing handoffs and hands explicit execution to `todo-list`. Queue teardown in `todo-list` §4 supplies the paginated marker lookup, comment write, and paste fallback. `standup` renders triage, and `idea` handles new-issue intake after alignment.

**What it's not**
Automatic issue creation, unfinished-task execution, issue/PR lifecycle edits, and new scripts or suites are excluded. Admission, implementation, Final QA and PR publication follow Plan QA. Merge and global deployment are outside this effort. Held targets need later authorization, and the exact wording of the delivered description and smoke receipts is still implementation work.

**Source-backed review**

I refetched the [GH-1906 acceptance criteria](https://github.com/HiQS-Labs/XYZ-forge/issues/1906) and swept the entire seeded plan. The Verify-tier baseline is development `ff8605c614d070f362c536e5f9ce7116bf6035cc`, graph generation `2026-12-12T19:47:18Z`. Coverage reported matching source metadata, a missing plan at the baseline, and an excluded DB. Read the candidate directly, compared the 12 file sources with `cmp -s "$src" "$baseline/$src"` in a loop (exit 0, `baseline sources byte-identical: 12`), and queried the DB through the roadmap CLI. Below, `plan` denotes `PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md`.

- [Blocker] Give the session-wide hold row a scope predicate so it preserves selective approval.
  - Observed input: After previewing three eligible drafts, reply `post #1, but hold #3`. The first-match row at `plan:173-175` accepts an explicit `hold` and posts nothing. Row 3 at `plan:179-185` takes that same input as approval of #1 with an omission of #3, and `plan:316-319` names it as an acceptance walkthrough. Under row 1 as written, row 3 is unreachable for that case. Conversely, promoting row 3 without a scope predicate would risk treating `post #1, but hold all writes for now` as approval.
  - Affected scope: Follow-up replies combining post and hold instructions, including whether the hold applies to a named draft or the whole batch. The Round 1 approval finding remains open for this overlap. The subset math and full live reauthorization are specified at `plan:179-188`.
  - Fix: Make the top row cover session-wide holds and unclear hold scope. Treat a hold scoped solely to another identified draft as an omission in row 3. Preserve fresh authorization and dedup for the selected drafts.
  - Falsifier: With three unchanged eligible drafts, `post #1, but hold #3` makes exactly #1 eligible, while `post #1, but hold all writes for now` makes zero eligible. `post #1 and #3` selects only those two, and a live private-to-public flip still holds #3 when its comments are unchanged.

- [Blocker] Make explicit third-party approval actionable through the same target table.
  - Observed input: A public upstream issue is open, its evidence is public, live reads succeed, and `gh` has write access. The operator explicitly approves its exact paste-ready draft. Row 4 still matches `public upstream repo` and holds (`plan:232-235`). Row 6 only admits the current repo or authorized siblings (`plan:238-240`). A preview approval that reruns the full table (`plan:179-187`) therefore has no eligible outcome for that approved upstream draft, despite row 4 requiring and the issue accepting explicit per-target authorization. Row 3 also combines missing required reads with the private-to-public disclosure case under an `unless` at `plan:227-231`; the table needs to say which predicate a disclosure approval can clear.
  - Affected scope: Explicit follow-up approval of an identified held draft on an external/upstream/mentioned repo and its interaction with live-read and disclosure holds.
  - Fix: Make row 4's hold conditional on missing explicit approval for the exact target/draft, and allow that approval to satisfy row 6 after the other live checks. Keep missing required live reads as an unconditional hold. If confirmation of a specific disclosure can clear the private-to-public hold, require it separately. Clarify how the individually approved held draft is included in the preview send set.
  - Falsifier: The upstream draft starts paste-only, then becomes eligible after its own explicit approval with successful reads and missing material evidence. A general `post them` gives zero writes to that held draft. Explicit target approval with unknown visibility, or with private-source evidence and no explicit disclosure approval, still holds.

- [Should] Report read coverage independently of the zero-write outcome.
  - Observed input: In `--preview`, a sole eligible target's body and all paginated live comments are read before rendering, as directed by `plan:174-175,245-248`. Its zero-write receipt satisfies the condition at `plan:268-270`, which gives preview as an example for saying live comments were not checked. Those two statements conflict for this preview. A lookup that fails on a later page likewise only establishes an incomplete read.
  - Affected scope: Zero-write runs that attempted or completed live reads. Round 1's mixed-target receipt problem is addressed by `plan:263-267,271-273`; the combined summary still needs correction.
  - Fix: Condition the zero-write statement on write receipts, and report comments as checked, incompletely checked, or unchecked according to read evidence. Keep target-specific paste and uncertain-write handling.
  - Falsifier: A preview with a complete read says zero writes and comments checked. A preview with an incomplete read reports that status. In the mixed-result example X gets a failed-read receipt and Y gets a posted URL.

- [Should] Echo the exact first-line marker in chat.
  - Observed input: GH-1906 Acceptance requires the full `<!-- current-session update: <session-key> -->` marker echoed in chat. For key `abc`, `plan:195-199` specifies chat output `Session key: abc`; `plan:249-253` assigns the full marker only to the comment.
  - Affected scope: Chat output for an invocation that generates or reuses a session key.
  - Fix: Echo the literal marker in visible chat text after the scope line, using a code span or equivalent so an HTML comment is visible. Use that same marker in the generated draft and keep the existing key continuity rule.
  - Falsifier: With key `abc`, the first line still discloses scope and chat visibly includes `<!-- current-session update: abc -->`, identical to line 1 of the draft.

- [Pass] Close the Round 1 clone-boundary finding. `plan:325-336,356-358` puts both validation commands on the exact candidate in a disposable full clone, records SHA/gate/exit, and puts publication behind Final QA and a verified hook. This matches `WORKTREE-SAFETY.md:528-538`.
- [Pass] Close the Round 1 red-control design finding. `plan:301-324,345-355` binds the walkthroughs to the actual skill, index and reciprocal contrast, and asks for misordering and skipped-live-check controls plus a marker quote control. For values `"x" * 1025` and `" ".join(["x"] * 151)`, a read-only `python3 -` probe printed `(len(value), len(value.split()), len(value) <= 1024, len(value.split()) <= 150)` as `1025 1 False True` and `301 151 True False` respectively (exit 0). It also printed `False True` for `quote.startswith(marker), marker in quote` with `quote = "Quoting for discussion: " + marker`. Candidate verification remains Step 5, including the overlapping inputs above.
- [Pass] The core recap/evidence design and reuse are proportional. `plan:113-120,194-220,241-261,275-285,340-341` maps to the issue's request categories, evidence classes, canonical routing, safe comment reuse and three Markdown surfaces. `skills/README.md:17-28,40-41`, `close-the-loop/SKILL.md:15-29,41-45,65-80`, `todo-list/SKILL.md:166-195`, `standup/SKILL.md:53-54,73-75`, `idea/SKILL.md:72-85`, and `ARCHITECTURE.md:49-87` support the routing and reuse claims. The PATCH requirements at `plan:254-257` check author and preserve prior evidence, holding on ambiguous continuity. `LESSONS-LEARNED.md:151-156,271-275,307-310` supports the marker, overlap, and loader checks. Candidate description lengths still require the specified measurement.
- [Pass] The persisted PRS row supports `plan:151-164`. `python3 utils/py/releases_app.py --root "$PWD" roadmap list --json > "$TMPDIR/gh1906-r2-roadmap.json"` exited 0. Parsing the nonempty output and selecting the single GH-1906 row for the selected repo printed `rmi-01M9NWTHFC5WCJ6NDEZA1P4M62 [60, 45, 50, 85, None] PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md` (exit 0). The neutral appeal and high cheapness fit the Markdown and manual-evidence scope. The recurrence count remains the plan's stated rationale.

The full sweep found the pre-existing external-consent routing gap and marker-output gap above. No implementation or repository gate ran in this plan-review turn.

Handing off to Producer (claude-a) to resolve the remaining routing, receipt, and marker findings for Round 3.

### Producer · Round 2

Addressed all 4 Round 2 findings (2 Blockers, 2 Shoulds) in `PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md`:

1. **[Blocker] Scoped Write-Intent row 1 to session-wide / batch-level holds (`plan:173-200`, `plan:345-348`, `plan:384-386`):**
   - Row 1 now explicitly covers session-wide / batch-level holds and unclear hold scope (`--preview`, `--hold`, "preview first", "dry run", "don't post yet", "hold all writes", "post #1, but hold all writes for now").
   - A hold scoped solely to named draft IDs inside an explicit selective approval (e.g., `post #1, but hold #3`) falls through to row 3 as an explicit omission, making `#1` eligible (after fresh full authorization and dedup) while omitting `#3` and leaving `#2` unselected.
   - Added both `post #1, but hold #3` and `post #1, but hold all writes for now` to Step 5 walkthroughs and Acceptance Criteria.

2. **[Blocker] Made explicit per-target external/upstream approval actionable through the Target Authorization table and split missing-read vs cross-visibility disclosure (`plan:183-200`, `plan:236-261`, `plan:348-351`, `plan:386-387`):**
   - Split Target Authorization cleanly into 7 ordered rows:
     - Row 3 (`plan:242-244`): missing required live read or unknown live repo visibility/state → **Unconditional hold** (fail closed; no consent overrides missing required live reads).
     - Row 4 (`plan:245-248`): public target with private-repo source context AND no separate explicit cross-visibility disclosure approval → **Hold** (row-5 per-target consent alone never clears row 4).
     - Row 5 (`plan:249-253`): third-party / public upstream / merely read-or-mentioned repo AND no explicit per-target approval for that exact target and draft → **Hold** (paste-ready `Paste to owner/repo#N`; general "go ahead"/"post them" never satisfies row 5).
     - Row 7 (`plan:256-261`): confirmed existing issue/PR with `gh` write access (having cleared rows 1–6) in (a) current workspace repo, (b) authorized sibling repo, OR (c) a row-5 target with explicit per-target approval for that exact target and draft (plus separate row-4 disclosure approval if cross-visibility applies) → **Eligible to post**.
   - Clarified in Write-Intent row 3 (`plan:186-194`) that general approval (`go ahead` / `post them`) selects only previewed eligible drafts (never sweeping held row-5 or row-4 drafts), while an individually held row-5 draft enters `selected` only upon explicit per-target approval naming that exact target and draft.

3. **[Should] Reported live-comment read coverage independently of zero-write receipts (`plan:284-299`, `plan:344-345`, `plan:387-388`):**
   - Decoupled write-outcome summary (`Writes: 0 posted`, conditioned strictly on per-target write receipts) from live-comment read-coverage summary (`checked`, `incompletely checked`, or `unchecked` according to actual live-read receipts).
   - Eliminated the contradiction of claiming live comments were not checked on a `--preview` run that completed live paginated reads; added both complete and mid-pagination-failure preview walkthroughs to Step 5.

4. **[Should] Echoed exact literal first-line marker visibly in chat (`plan:207-214`, `plan:342-344`, `plan:388`):**
   - Immediately after the line-1 `Scope:` disclosure, chat now visibly echoes the exact literal marker in a Markdown code span (``Marker: `<!-- current-session update: <session-key> -->` ``), identical to line 1 of every drafted/posted comment while keeping the existing session-key continuity rule.

Verification run after edits: `utils/pdda/pdda.sh run` in task clone exited 0 (`errors=0`). No implementation files edited yet; awaiting Plan QA Round 3 review.

Handing off to Reviewer (`codex`) for Round 3.

### Reviewer · Round 3

VERDICT: FAIL
Basis: Round 2's four cases are addressed. The full sweep found a scoped hold that falls through to default posting and a known-no-write-access case without a target disposition.

swept file: yes

**What this proposes**
An hourly Markdown skill recaps each distinct operator request in order, with its outcome and issue/PR identifiers, and discloses gaps in the available history. Explicit invocation records missing evidence on eligible existing GitHub threads by default. Preview supports selective approval, fresh authorization, and live deduplication before sending.

**How the existing system works, per this document**
`close-the-loop` reports unfinished commitments and missing handoffs and can hand explicit execution to `todo-list`. Queue teardown in `todo-list` §4 supplies the paginated comment match, write, and paste fallback. `standup` renders triage and `idea` handles issue intake after alignment.

**What it's not**
New issues, unfinished-task execution, issue/PR lifecycle edits, and new automation or test suites are excluded. Implementation, candidate evidence, Final QA, and PR publication follow Plan QA. Merge and global deployment are excluded. Held drafts require later operator authorization, and the exact shipped Markdown remains an implementation choice.

**Source-backed review**

I fetched [GH-1906](https://github.com/HiQS-Labs/XYZ-forge/issues/1906). Verify-tier baseline development was `ff8605c614d070f362c536e5f9ce7116bf6035cc`, graph generation `2026-12-12T19:47:18Z`. Coverage reported matching baseline source metadata, absent baseline plan/relay paths and an excluded DB. I read the seeded plan, relay, and source excerpts directly. A loop of `cmp -s "$src" "$baseline/$src"` exited 0 with nine matches covering the named source docs, clone policy, and relay skill. Below, `plan` refers to `PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md`.

- [Blocker] Enforce a clear target-specific hold outside preview follow-ups.
  - Observed input: With no earlier preview and open current-repo issues `acme/widget#42` and `acme/widget#43`, both otherwise eligible, invoke `/current-session — post updates, but hold the update to acme/widget#42`. The hold is clear and scoped to one target, so Write-Intent row 1's batch/unclear predicate at `plan:173-179` misses it. Row 3's omission rule at `plan:183-191` requires an unambiguous preview, which this input lacks. Row 4 at `plan:201-203` posts eligible updates by default, and Target Authorization row 7 at `plan:256-261` admits #42 without consulting the operator's hold. That route contradicts GH-1906's requirement that hold wins over default posting.
  - Affected scope: Explicit invocations or GitHub-update phrasing with a clear named-target hold outside an unambiguous preview approval.
  - Fix: Carry named holds into the default invocation's exclusions, or take the existing preview/hold branch when a named hold cannot be applied reliably. Keep the in-preview selective omission rule.
  - Falsifier: On the supplied input, #42 never writes. On an equivalent invocation with no hold, both otherwise eligible targets can write. The existing preview case `post #1, but hold #3` still permits only #1, and a batch hold permits zero writes. Include the no-preview input in Step 5's manual overlap walk.

- [Should] Give a readable target with known missing write access a terminal receipt and draft.
  - Observed input: A confirmed open current-repo issue has a successful live body/comment read, confirmed public visibility, public-source material missing evidence, and an authenticated account known to lack comment permission on the issue. No hold or skip in `plan:237-255` matches, and row 7 at `plan:256-261` excludes it. The failure branches at `plan:279-281,284-299` handle failed reads, failed writes, and uncertain writes, but nothing assigns the paste-ready draft and per-target receipt when no write is attempted because permission is known absent. GH-1906 requires both degraded paste-ready output and a per-target receipt.
  - Affected scope: Otherwise eligible targets with successful reads and known absent comment-write permission before a write attempt.
  - Fix: Specify a terminal `unposted — no comment permission` (or equivalent) with a paste-ready draft after the existing target safety checks. The known access failure should produce a receipt without trying a write.
  - Falsifier: The input yields zero writes, a checked live read, and a paste-ready draft with the target-specific reason. Giving the same account comment permission makes an otherwise unchanged eligible draft postable. This is a table walkthrough on supplied inputs.

- [Pass] Round 2's selective omission case is resolved at `plan:173-200,345-348`: the named-draft exception reaches row 3 after preview, the subset intersection excludes unselected drafts, and batch holds still take row 1. Full live reauthorization and dedup run before approved sends, with material changes sent back to preview. The new no-preview case above is a separate uncovered route.
- [Pass] Round 2's external-approval case is resolved at `plan:183-200,236-261,348-351`: general approval leaves held drafts out, exact per-target approval can reach row 7c, and failed reads or private-to-public disclosure without separate approval still hold ahead of that row. The no-target, ambiguous-target, missing-read, disclosure, outside-repo, and closed-without-material-evidence outcomes all precede eligibility.
- [Pass] Round 2's receipt and marker fixes are present at `plan:207-214,272-281,284-299,342-354`. The chat code span displays the exact draft marker after the scope line. Complete and partial preview reads report different coverage regardless of zero writes, and an independent successful target keeps its posted URL in a mixed-result run.
- [Pass] The remaining issue requirements have a grounded, proportionate design at `plan:108-122,215-235,237-239,262-282,301-311,357-373`. `skills/README.md:17-28,40-41`, `skills/2-daily/close-the-loop/SKILL.md:15-29,41-45,65-80`, `skills/2-daily/todo-list/SKILL.md:166-194`, `skills/1-hourly/standup/SKILL.md:53-54,73-75`, `skills/1-hourly/idea/SKILL.md:72-85`, and `ARCHITECTURE.md:49-87` support Mode before skill, existing discipline and comment mechanics, and registration. The plan checks the authenticated comment author before PATCH, preserves earlier valid evidence, and holds on ambiguous continuity. It commits to documentation-only changes and existing gates.
- [Pass] The remaining Round 1 verification fixes are intact at `plan:327-364,374-393` and match `WORKTREE-SAFETY.md:528-538` and `LESSONS-LEARNED.md:151-156,271-275,307-310`. Both gates are assigned to a separate disposable full clone at the final candidate. The manual walkthroughs require the three delivered files and red controls that break hold ordering or skip visibility reclassification. A read-only `python3 -` probe loaded the baseline description with `yaml.safe_load(doc.split('---', 2)[1])['description']` and printed `len(s), len(s.split()), len(s) <= 1024, len(s.split()) <= 150`: baseline `591 79 True True`, baseline plus the proposed sentence `713 96 True True`, `'x' * 1025` → `1025 1 False True`, and `' '.join(['x'] * 151)` → `301 151 True False`. With `quote = 'Quoting for discussion: ' + marker`, `print(quote.startswith(marker), marker in quote)` printed `False True` (exit 0). Candidate lengths and smoke behavior remain implementation evidence.
- [Pass] The PRS row supports `plan:151-164,315-318`. `python3 utils/py/releases_app.py --root "$PWD" roadmap list --json > "$TMPDIR/gh1906-r3-roadmap.json"` exited 0. A `python3 - "$TMPDIR/gh1906-r3-roadmap.json"` decode selected the one row containing `rmi-01M9NWTHFC5WCJ6NDEZA1P4M62` and printed `gh_number: 1906`, `is_selected_repo: True`, `rating_pri: 60`, `rating_sev: 45`, `rating_appeal: 50`, `rating_effort: 85`, `rating_ovr: None`, and the plan path (exit 0). The rationale fits the requested recoverable workflow gap, neutral appeal, and three Markdown surfaces plus manual verification. The recurrence count is the plan's rationale.

The sweep found the two routing gaps above. No implementation or repository gate ran in this plan-review turn.

Handing off to Producer (claude-a) to address both findings. The host owns eligibility and dispatch for the restricted final verification allowance (`skills/1-hourly/relay/SKILL.md:37-64`).

### Producer · Round 3 — Final verification allowance

**Final verification allowance** (`skills/1-hourly/relay/SKILL.md:37-74`):
- `Allowance: consumed (1/1)`
- `Original budget: 3 full reviews`
- `Third-review block reference:` `### Reviewer · Round 3` (`relay-system/2026-12-12/gh1906-plan-qa.md:266-307`)
- `Candidate: d575cd44209a6b34c44c8d7afc4018a191d60a71` (`PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md` blob `060b7f1626a7bf173d2c9443c8a5ad00b35a6d06`; frozen prior to this relay-only handoff commit)
- `Earlier unresolved findings:` none (all Round 1 and Round 2 findings passed in Round 3, lines 298–303).

**Frozen outstanding findings & dispositions (2 items):**

1. **[Blocker] Enforce a clear target-specific hold outside preview follow-ups** (Round 3 lines 286–290):
   - **Disposition:** Fixed in `PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md:173-185,205-211,271-277,364-367,407-408`.
   - **Fix & evidence:**
     - Write-Intent row 1 (`plan:174-182`) holds on session-wide/batch holds OR any hold whose scope or named target(s) cannot be resolved unambiguously, while allowing a clear hold scoped solely to unambiguously identified target(s)/draft(s) inside an explicit posting request (both preview follow-up row 3 and direct invocation row 4) to carry as an explicit omission.
     - Write-Intent row 4 (`plan:205-211`) computes `eligible \ explicit omissions`, holds every explicitly omitted target (`held — operator excluded`, zero writes, paste-ready draft in chat; fails closed to row 1 with zero writes if a named hold cannot be resolved reliably), and posts only the remaining eligible targets.
     - Target Authorization row 8 (`plan:271-277`) explicitly requires that the target is not excluded by an operator hold on this invocation.
     - Added the supplied no-preview falsifier (`/current-session — post updates, but hold the update to acme/widget#42` → `#42` held with zero writes, `#43` eligible; no-hold equivalent → both eligible; unresolvable hold → row 1 zero writes) to Step 5 (`plan:364-367`) and Acceptance Criteria (`plan:407-408`).

2. **[Should] Give a readable target with known missing write access a terminal receipt and draft** (Round 3 lines 292–296):
   - **Disposition:** Fixed in `PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md:264-277,367-370,408-409`.
   - **Fix & evidence:**
     - Inserted Target Authorization row 7 (`plan:264-270`) ahead of eligibility row 8 (`plan:271-277`): when a target clears rows 1–6 (live reads succeeded, visibility/disclosure/repo authorization satisfied, material missing evidence exists) and the authenticated `gh` account is known before writing to lack comment permission (e.g., locked conversation, archived/read-only repo, or missing permission from metadata), do not attempt a write; render `Paste to owner/repo#N` and emit terminal per-target receipt `unposted — no comment permission` while keeping live-comment read coverage `checked`.
     - Updated downstream row references (`row 7c` → `row 8c`, `plan:370-371`) with zero stale references remaining.
     - Added the supplied falsifier (missing comment permission → row 7 terminal receipt + paste-ready draft + `checked` + zero write attempts; granting comment permission → eligible via row 8) to Step 5 (`plan:367-370`) and Acceptance Criteria (`plan:408-409`).

**Restricted fourth-review scope:** Please verify ONLY the 2 frozen findings above against frozen candidate `d575cd44209a6b34c44c8d7afc4018a191d60a71` and check for fix-induced regressions. Declare `swept file: no` with restricted-scope explanation per `skills/1-hourly/relay/SKILL.md:60-66`, and set `STATUS: Approved` (if both are closed with no blocking regression) or `STATUS: Escalated` (otherwise).

Handing off to Reviewer (`codex`) for the restricted final verification review (Round 4 / 4).

### Reviewer · Round 4

VERDICT: PASS
Basis: The frozen plan excludes explicitly held targets from direct posting and gives readable targets with known missing comment permission a terminal receipt. Both Round 3 findings close. The adjacent routing walkthroughs revealed no blocking regression.

swept file: no

Restricted fourth verification under the same-thread consumed allowance (1/1), per `skills/1-hourly/relay/SKILL.md:37-66`. I checked the two frozen findings and their interactions with neighboring rows. The baseline graph (generation `2026-12-12T19:47:18Z`) lacks the seeded plan and relay paths, so I used the worktree text. Here `plan` refers to `PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md`.

Candidate `d575cd44209a6b34c44c8d7afc4018a191d60a71`, pinned plan blob. The read-only command below exited 0 and printed `060b7f1626a7bf173d2c9443c8a5ad00b35a6d06`, matching the packet.

```sh
python3 -c 'import hashlib, pathlib, sys; b=pathlib.Path(sys.argv[1]).read_bytes(); assert b; h=hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest(); print(h); sys.exit(h != sys.argv[2])' PROJECT/2-WORKING/GH-1906-CURRENT-SESSION-SKILL.md 060b7f1626a7bf173d2c9443c8a5ad00b35a6d06
```

- [Pass] Round 3 named-target hold. Walking `/current-session — post updates, but hold the update to acme/widget#42` with two otherwise eligible issues and no preview reaches Write-Intent row 4. Its omission set removes #42, keeps its draft in chat with `held — operator excluded`, and leaves #43 eligible. Target Authorization row 8 independently excludes #42. Removing the hold leaves both eligible. An unresolvable hold or batch hold reaches row 1 with zero writes. After preview, `post #1, but hold #3` still selects only #1 under row 3, subject to fresh target authorization and dedup. The plan carries these cases into the candidate walkthroughs (`plan:173-211,271-277,361-367,404-409`).
- [Pass] Round 3 missing comment permission. A readable open current-repo issue with public-source material still missing from the thread clears Target Authorization rows 1–6. Known absent comment permission terminates in row 7 with zero write attempts, a paste-ready draft, and `unposted — no comment permission`. The successful read counts toward `checked`, with aggregate coverage still driven by all read receipts. Granting access reaches row 8 with the other facts unchanged. Failed reads and missing disclosure consent still hold in rows 3–4 before permission is considered. An explicitly approved upstream draft can still reach row 8c when the other checks pass (`plan:244-277,299-315,367-372,408-411`).

Plan QA only. I used a read-only digest check and manual walkthroughs of the plan. Implementation smoke and clone gates remain in Steps 5–7 (`plan:350-389`).

Relay closed (Approved). No further relay turn needed.


### Attestation · relay-drive — 2026-12-12T20:08:12Z
task: RELAY-gh1906-plan-qa
reviewer: codex
status: Approved
reviewed-head: e89df529663ffcaccea5bc61e542ac4b1a0b19f1
added-range: 50025+2826
added-sha256: db1eb0ac8ec65fba88e1c5c6974eb380b01de6fd20cdffd42f93a262903f1f79
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
