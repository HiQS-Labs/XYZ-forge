---
gh_issue: 1906
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1906
title: "GH-1906: add 1-hourly current-session recap and GitHub feedback-loop skill"
status: Plan drafted — awaiting Step 6 Codex Plan QA
created: 2026-12-12
updated: 2026-12-12
owner: operator (via /start-task)
doc_type: feature
effort: 1
complexity: 1
risk: 1
phases: 1
ratings_provisional: false
branch: feat/XYZ-forge-gh1906-current-session-skill-2026-12-12
non_goals:
  - Creating brand-new GitHub issues automatically (delegated to /idea or /file-xyz-bug)
  - Executing unfinished tasks or chaining into todo-list (owned by /close-the-loop)
  - Closing, reopening, relabeling, or editing GitHub issue/PR titles or bodies
  - Auto-posting to third-party, public-upstream, or merely-mentioned repositories, or cross-posting private-repo findings into public repositories
  - Adding scripts, databases, schedulers, resume notes, consult passes, or new CI test suites (GH-831)
  - Merging the PR or deploying globally via skills-army-hq
related:
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1077
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1299
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1341
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1742
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1861
goal: >
  Add a lean, Markdown-only 1-hourly skill (skills/1-hourly/current-session/SKILL.md) that recaps
  all operator requests from session start through the last agent reply in plain English with
  quoted issue/PR numbers, then closes open GitHub feedback loops by posting missing session
  findings, decisions, test results, recommendations, and recon to existing authorized issues/PRs
  by default (with explicit preview/hold mode).
---

# GH-1906 — `current-session` (`1-hourly` skill)

## Status

| What was just completed | What's next |
|---|---|
| Cross-model `$consult` (Claude Fable 5.2 + Codex Astra 6.3) adjudicated, issue #1906 created, fresh full clone provisioned at `ff8605c61`, intake + PRS rating (`60/45/50/85`) registered, and surgical plan drafted | Run Step 6 Codex Plan QA via `relay-xyz`, admit via `--accepted-start`, implement `skills/1-hourly/current-session/SKILL.md` + `ARCHITECTURE.md` + `close-the-loop` contrast pointer, run smoke checks + PDDA/Small gate, and run Step 8 Final QA |

## Observed problem

Long multi-turn sessions accumulate operator requests, pivots, recon conclusions, test results,
decisions, and recommendations that stay trapped in chat history. Today:

- Operators have no single `1-hourly` command that both (a) recaps **every operator request** from
  session start to the last agent reply in simple English with quoted issue/PR numbers, and
  (b) sweeps for missed feedback-loop updates and posts them back to the relevant existing GitHub
  issues/PRs by default (with an explicit preview/hold escape hatch).
- Adjacent skills serve different jobs: `close-the-loop` is strictly report-only for unfinished
  downstream tasks/handoffs; `todo-list` §4 only runs at the end of a todo queue; `standup` is
  script-rendered triage that explicitly forbids narrating session work.

## Recon & Ground Truth

Inspected at base revision `ff8605c614d070f362c536e5f9ce7116bf6035cc` (`origin/development`):

- **Skill layout & GH-1299 contract** (`skills/README.md:3-28,40-41`): scanners glob
  `skills/*/*/SKILL.md` (two-level depth is load-bearing); adding a skill includes adding its row
  in `ARCHITECTURE.md` Skills Index; cross-skill links use canonical repository URLs so they stay
  valid in the flat deployed collection; GH-1299 ("Mode before skill") requires naming existing
  skills checked and why each could not carry the change.
- **`close-the-loop`** (`skills/2-daily/close-the-loop/SKILL.md:1-81`): `description` is currently
  591 chars / 79 words. Scopes to unfinished commitments and missing downstream handoffs; strictly
  report-only by default (`:17`, `:45`, `:65-66`) with `--execute` chaining into `todo-list`.
  Owns conversation-scope disclosure (`:21-23`), correction/brainstorm filtering (`:36-39`), and
  repo-binding / unverified-on-error discipline (`:41-45`).
- **`todo-list` §4** (`skills/2-daily/todo-list/SKILL.md:166-195`): owns the canonical idempotent
  GitHub comment pattern — first-line marker, `gh api ... --paginate` with `startswith` (never
  `contains`, never `--edit-last`), PATCH on match, create only on clean exit-0 miss, failed writes
  reported as `unposted`/`unknown` with text preserved, paste-ready fallback (`paste to
  owner/repo#N`), secret/transcript/local-path scrubbing, never closing/relabeling.
- **`standup`** (`skills/1-hourly/standup/SKILL.md:1-86`): script-rendered (`triage.py`), capped
  at 15 lines, forbids narrating agent/session work (`:73-75`), owns triggers "where are we",
  "what's open", "what did I leave hanging".
- **`idea`** (`skills/1-hourly/idea/SKILL.md`): owns new GitHub issue creation (operator
  alignment, duplicate check, consult, explicit confirmation before filing).
- **`ARCHITECTURE.md`** (`ARCHITECTURE.md:40-113`): Skills Index under `### 1-hourly` (`:49-76`)
  and `close-the-loop` row (`:87`).
- **Source-text pin scan (`grep -rn 'close-the-loop\|Skills Index' test/ utils/`)**: only
  `test/gh267-express-skill.sh` references `skills/2-daily/close-the-loop` (in synthetic fixtures)
  and `utils/README.md:6` mentions `Skills Index`. No existing suite pins exact prose inside
  `close-the-loop/SKILL.md` or `ARCHITECTURE.md`'s Skills Index rows.
- **Relevant `LESSONS-LEARNED.md` rules**:
  - `:151` (GH-1341): anchor issue-comment marker lookup to line 1 with `startswith`, never
    `contains`.
  - `:271` (GH-1742): any first-match routing/precedence table in an instruction-only skill needs
    an explicit pairwise overlap sweep so no write/action row can run ahead of a hold/stop row.
  - `:307` (GH-1861): measure every created or edited skill frontmatter `description` — must be
    `<= 1,024` characters AND `<= 150` words.

## Triangulate Routing & Preflight Bet Check

- **Triangulate routing:** Reversible (Markdown skill + index row; clean `git revert`) × Crossing
  (adds a default-write GitHub skill, updates `ARCHITECTURE.md` Skills Index and
  `close-the-loop/SKILL.md` contrast line) → floor = **`recon-lite + falsify`** (satisfied by
  source recon above, cross-model `$consult`, pairwise precedence overlap sweep, and deterministic
  description-length + red-control verification).
- **Reversibility:** **Easy** — deleting or reverting three Markdown files restores prior state;
  any individual GitHub comments posted later by the skill are standard editable/deletable comments.
- **Outcome sought:** Operators can run one hourly command at any point in a working session to get
  a plain-English recap of all their requests and close open GitHub feedback loops on existing
  issues/PRs without manually hunting through chat or duplicating already-posted updates.
- **Smallest viable bet:** One concise Markdown-only `skills/1-hourly/current-session/SKILL.md`
  reusing `todo-list` §4 and `close-the-loop` review rules by reference, plus one row in
  `ARCHITECTURE.md` and one contrast sentence in `skills/2-daily/close-the-loop/SKILL.md`.
  Explicitly NOT building: collector scripts, state files, timers, new issue auto-creation, or new
  test suites.
- **Alternatives rejected (GH-1299 "Mode before skill" justification):**
  - *Mode on `close-the-loop`:* rejected because `close-the-loop` judges *unfinished work/handoffs*
    and its core safety contract forbids GitHub writes (`:17,45,65-66`). A default-write recap +
    feedback-recording mode would invert its read-only promise and muddy two distinct user intents.
  - *Extending `todo-list` §4:* rejected because `todo-list` §4 only runs at teardown of an active
    todo-list queue and does not recap session requests or work outside a todo-list run.
  - *Mode on `standup`:* rejected because `standup` is a 15-line script-rendered triage report that
    explicitly prohibits narrating session history (`:73-75`).
- **Rollback / containment:** Revert the PR commit to remove the skill; no runtime hooks, DB
  schemas, or harness code are altered.

## Cross-Model Consult Summary & Adjudication

Ran `$consult` with Claude Fable 5.2 (`claude-fable-5-2`) and Codex Astra 6.3 (`gpt-6.3-astra`) in
parallel, adjudicated blind before revealing `key.json`:

- **Converged decisions:** Separate lean Markdown-only skill in `1-hourly`; never auto-create new
  GitHub issues (list untracked findings in chat pointing to `/idea` or `/file-xyz-bug`); reuse
  `todo-list` §4 comment mechanics by reference with a skill-specific first-line marker + live
  body/comment deduplication (zero writes when already covered); explicit write-intent guard so
  bare "recap this session" never writes silently; disclose compaction on line 1; canonical
  issue-vs-PR routing with no cross-posting duplicates; paste-ready degraded mode; per-target
  receipt; add Skills Index row + one-line `close-the-loop` contrast.
- **Adjudicated divergences:**
  1. *Cross-repo target authorization:* Adopted Codex's tighter rule (current repo OR sibling repo
     explicitly established as an authorized work target this session — org membership alone is not
     authorization) combined with Claude's private-to-public visibility leak guard (never auto-post
     findings from a private repo to a public repo).
  2. *Compaction-safe PATCH & author verification:* Adopted Codex's rule (verify authenticated
     author identity before PATCHing and preserve prior valid evidence in the existing comment so
     compaction never truncates earlier turns) paired with Claude's concrete chat-echoed fallback
     key (`<!-- current-session update: <session-key> -->`).
  3. *Closed issues / merged PRs:* Adopted Codex's rule — comment only when material missing
     evidence still matters; otherwise skip and report `closed — no material missing evidence`.
  4. *Recap completeness:* Preserved all distinct operator requests chronologically (including
     pivots, cancellations, deferrals, and unanswered asks — folding only pure duplicate nudges)
     in 1–2 plain-English sentences each, matching the operator's literal ask.

## PRS Rating Rationale

- **Persisted rating:** `rated 60/45/50/85` (calc = 240, no `ovr`, row
  `rmi-01M9NWTHFC5WCJ6NDEZA1P4M62`).
- **`pri` (60):** Operator-requested hourly workflow capability; high everyday utility, not an
  outage or critical blocker.
- **`sev` (45):** Workflow friction (lost session findings/decisions not written back to GitHub);
  recoverable and non-corrupting.
- **Recurrence evidence (2026-11-28..2026-12-12 vs 2026-11-14..2026-11-28):** 0 defect issues
  (greenfield skill); adjacent prior capabilities `#1077` (`close-the-loop`) and `#1346`
  (`todo-list` closeout) are completed.
- **`appeal` (50):** Neutral default (no operator score specified).
- **`effort` (85):** High cheapness — Markdown-only change touching 3 docs plus manual verification
  evidence.

## Design Specification

### 1. `skills/1-hourly/current-session/SKILL.md`
- **Frontmatter:** `name: current-session`, concise `description` (`<= 1,024` chars AND `<= 150`
  words) covering triggers (`/current-session`, "recap this session and update GitHub", "close
  session feedback loops"), preview/hold opt-out, non-overlap with `standup` / `close-the-loop`, and
  no auto-creation of new issues.
- **Invocation & Write-Intent Precedence Table (first-match, hold/read-only before post):**
  1. Session-wide / batch-level hold or preview, OR any hold whose scope or named target(s) cannot
     be resolved unambiguously (`--preview`, `--hold`, "preview first", "dry run", "don't post
     yet", "hold all writes", "post #1, but hold all writes for now", or a named-target hold that
     cannot be mapped reliably) → Run Part 1 + read live state where available + draft exact
     comments; **post nothing**; wait for explicit go-ahead. A clear hold scoped solely to
     unambiguously identified draft ID(s) or target(s) inside an explicit posting request (e.g.,
     `post #1, but hold #3` after a preview, or `/current-session — post updates, but hold the
     update to acme/widget#42`) is **not** a session-wide hold; it is carried as an explicit
     omission under row 3 or row 4.
  2. Recap-only phrasing ("just recap", "summary only", or bare "recap this session" without
     `/current-session` and without naming GitHub updates) → Run Part 1 + list proposed updates;
     **post nothing** (never write silently on casual recap wording).
  3. Follow-up approval after an unambiguous preview ("go ahead", "post them", "post #1 and #3",
     "post #1, but hold #3", or explicit per-target approval of an identified held draft) →
     Compute the send set as `(selected ∩ previewed set) \ explicit omissions`:
     - General approval ("go ahead", "post them") sets `selected` to all previewed eligible drafts
       only — it **never** sweeps held row-5 external/upstream paste drafts or row-4
       private-to-public disclosure holds.
     - Selective approval ("post #1 and #3", "post #1, but hold #3") sets `selected` strictly to
       the explicitly approved draft IDs, and treats any clear hold scoped solely to named draft
       IDs (e.g., `hold #3`) as an explicit omission (never posting unselected or omitted drafts).
     - An individually held row-5 external/upstream draft enters `selected` **only** when the
       operator gives explicit per-target approval naming that exact target and draft (and if
       row 4 private-to-public disclosure also applies, separate explicit disclosure approval).
     - Before writing any target in the send set, re-resolve `owner/repo#N` and rerun the **full**
       first-match Target Authorization table (binding, live reads & repo visibility, disclosure
       consent, per-target consent, comment-write permission, issue/PR state) plus live
       body/comment deduplication. Hold any unconfirmed, ambiguous, or newly disallowed target
       (e.g., a private sibling repo that flipped to public with unchanged comments), and
       re-preview any materially changed draft or session where new work occurred between preview
       and approval.
  4. Explicit `/current-session` (without session-wide hold/preview flags) or natural language
     naming GitHub updates ("recap this session and update the issues/PRs", including with a clear
     named-target hold such as `/current-session — post updates, but hold the update to
     acme/widget#42`) → Run Part 1, compute the send set as `eligible \ explicit omissions`, hold
     every explicitly omitted target (`held — operator excluded`, zero writes, paste-ready draft
     kept in chat; if a named hold cannot be resolved reliably, fail closed to row 1 and post
     nothing), and post the remaining eligible Part 2 updates by default.
  - Note: explicit boundary routes — "what did we leave unfinished?" → `close-the-loop`; "where are
    we?" / "what's open?" → `standup`.
- **Part 1 — Plain-English Session Recap:**
  - Line 1 discloses history scope verbatim (e.g., `Scope: full session` or `Scope: partial — turns
    before <point> come from a compaction summary; earlier requests may be missing.`). Immediately
    after the scope line, visibly echo the exact literal first-line marker in a Markdown code span
    (``Marker: `<!-- current-session update: <session-key> -->` ``, where `<session-key>` uses the
    harness's stable native session ID when exposed, otherwise the session-start UTC timestamp
    `YYYYMMDDTHHMMZ`, and reuses any earlier echoed marker/key from the conversation on rerun) so
    the visible chat marker is identical to line 1 of every drafted or posted comment and survives
    compaction.
  - Chronological numbered list (`1..N`) of every distinct operator request from session start
    through the last assistant reply before invocation (excluding the `/current-session` invocation
    itself). Fold only pure duplicate nudges ("continue"); preserve pivots, cancellations,
    deferrals, and unanswered asks.
  - Simple English, minimal jargon, 1–2 sentences per item, outcome label (`done` / `partly done` /
    `pivoted` / `dropped` / `deferred` / `still open`), and quoted issue/PR numbers (`#N` or
    `owner/repo#N`). No play-by-play agent narration.
- **Part 2 — Close Open GitHub Feedback Loops:**
  - **Discovery & evidence discipline** (reusing
    [`close-the-loop`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/close-the-loop/SKILL.md)
    review discipline by reference): scan findings, decisions, test results, recommendations, and
    recon from the session. Classify strictly:
    - *Observed this session* (command output, test run, file read, commit SHA, receipt link) → post
      as observed (include failed tests as faithfully as passes; cite durable repo-relative paths
      or SHAs, never absolute local paths).
    - *Claimed, inferred, recalled, or compaction-summary-only* → post only if explicitly labelled
      `unverified`.
    - *Brainstorms, unaccepted agent suggestions, superseded options* → exclude unless a rejection
      itself was an accepted decision worth recording.
    - *Sensitive data* → strip credentials, tokens, raw transcripts, local absolute paths, and
      unrelated private context.
  - **Target Authorization Precedence Table (first-match, hold/stop before post):**
    1. No existing GitHub issue/PR for the finding → **Do not create an issue**; place in
       `Untracked findings` in chat with evidence and suggested route (`/idea`, `/file-xyz-bug`, or
       `PARKED/`).
    2. Ambiguous repository or issue/PR number (`owner/repo#N` unresolved) → **Unconditional
       hold**; name the ambiguity.
    3. Any required live target read failed, or live repository visibility / issue state is
       unknown/unavailable → **Unconditional hold** (fail closed; neither per-target consent nor
       disclosure approval can override missing required live reads).
    4. Target repo is public while the finding or context came from a private repo (even same org)
       AND the operator has **not** given separate, explicit cross-visibility disclosure approval
       for that exact target and draft → **Hold** that target and ask before posting (per-target
       external-repo approval in row 5 alone never clears row 4).
    5. Third-party repo, public upstream repo, or a repo only read/mentioned/linked (not
       established as an authorized work target this session) AND the operator has **not** given
       explicit per-target approval for that exact target and draft → **Hold**; render paste-ready
       text (`Paste to owner/repo#N`). General approval ("go ahead", "post them") never satisfies
       row 5.
    6. Target issue is closed or PR is merged, and no material missing evidence still matters →
       **Skip** (`closed — no material missing evidence`).
    7. Target cleared rows 1–6 (live reads succeeded, visibility/disclosure/repo authorization
       satisfied, material missing evidence exists), **and** the authenticated `gh` account is
       known before writing to lack comment permission on the target (e.g., locked conversation,
       archived/read-only repo, or missing comment permission from repo/issue metadata) → **Do not
       attempt a write**; render paste-ready draft (`Paste to owner/repo#N`) and emit terminal
       per-target receipt `unposted — no comment permission` (keeping live-comment read coverage as
       `checked`).
    8. Target is a confirmed existing issue/PR (having cleared rows 1–7 with comment-write access
       and not excluded by an operator hold on this invocation) in (a) the current workspace repo,
       (b) a sibling repo explicitly established as an authorized work target this session, OR (c)
       a row-5 external/upstream/mentioned repo for which the operator gave explicit per-target
       approval for that exact target and draft (plus separate row-4 disclosure approval whenever
       private-source evidence targets a public repo) → **Eligible to post** (or preview if in hold
       mode).
  - **Canonical Routing & Live Deduplication:**
    - One canonical target per finding (issue = durable decisions, requirements, recon,
      recommendations; PR = implementation-specific test results, review findings/dispositions on a
      revision). Do not cross-post duplicate prose to both.
    - Read the live issue/PR body and all comments (`--paginate`) first — including `start-task
      closeout`, `todo-list closeout`, and human comments. Drop anything already recorded; if
      nothing genuinely new remains, make **zero writes** and report `already recorded`. Never post
      "nothing new" comments.
  - **Idempotent Comment Mechanics (by reference to
    [`todo-list` §4](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/todo-list/SKILL.md#4-close-the-loop-on-github)):**
    - First-line marker: `<!-- current-session update: <session-key> -->`.
    - Lookup via `gh api repos/OWNER/REPO/issues/N/comments --paginate` anchored with `startswith`
      (never `contains`; works for both issues and PR conversation comments; never `--edit-last`).
    - Before PATCHing an existing matched comment: verify its `user.login` matches the
      authenticated `gh` user (`gh api user --jq .login`), and preserve any earlier valid evidence
      from that comment when appending/refreshing so compaction never truncates prior turns. If
      continuity is ambiguous, hold that target rather than overwriting.
    - Only a lookup exiting 0 with no match permits creating a new comment. Failed lookup/create/
      PATCH is reported as `unposted` or `unknown` (read back before retrying) with the rendered
      body kept in chat.
    - Never close, reopen, relabel, submit PR reviews, or edit issue/PR titles or bodies.
  - **Degraded Mode & Final Receipt:**
    - Scope every failure/degraded notice and `Paste to owner/repo#N` block to the **affected
      target(s)** so a mixed-result run stays truthful: distinguish a failed/partial read
      (`unposted — live lookup failed (unchecked)` or `unposted — live comments incompletely
      checked`) from an uncertain write (`unknown — write outcome uncertain; read back before
      retrying`). Continue independent eligible targets when one target fails.
    - Report write outcome and live-comment read coverage **independently** from actual receipts:
      - Emit a zero-write summary (e.g., `Writes: 0 posted`) strictly when every target's write
        receipt is zero-write (preview/hold, already recorded, skipped, held, or unposted).
      - Separately report live-comment read coverage truthfully as `checked` (all paginated live
        comments read for every evaluated target), `incompletely checked` (any target read or
        pagination page failed), or `unchecked` (no live lookup ran, e.g., global `gh`
        unavailable/unauthenticated or read-only offline harness). Never report "live comments were
        not checked" after a `--preview` run that actually read live comments.
    - End with a compact per-target receipt (`posted` + URL, `updated` + URL, `already recorded`,
      `closed — no material missing evidence`, `held` + reason, `unposted` + reason, `unknown` +
      readback reminder, or `rendered for paste`), followed by `Untracked findings` (if any).

### 2. `ARCHITECTURE.md`
- Insert `[current-session](skills/1-hourly/current-session/SKILL.md)` in alphabetical order under
  `### 1-hourly` (`ARCHITECTURE.md:49-76`).
- Sharpen the `[close-the-loop]` row (`ARCHITECTURE.md:87`) with a brief contrast pointer
  (`report-only; for session recap and posting GitHub updates see current-session`).

### 3. `skills/2-daily/close-the-loop/SKILL.md`
- Add one concise reciprocal contrast sentence in the frontmatter `description` (verified
  `<= 1,024` chars and `<= 150` words) and body intro:
  *"For a plain-English recap of all session requests with GitHub feedback updates posted by
  default, use `/current-session`."*

## Ordered Implementation Plan

1. **Admit task in RELEASES ledger (after Approved Step 6 Plan QA, before first edit):** Run
   `python3 utils/py/releases_app.py roadmap update --gid rmi-01M9NWTHFC5WCJ6NDEZA1P4M62 --accepted-start`
   and read back `roadmap list --json` -> expect accepted start recorded without altering
   `rated 60/45/50/85`.
2. **Author `skills/1-hourly/current-session/SKILL.md`:** Write the concise Markdown-only skill
   implementing every contract item in the Design Specification above (using canonical repo URLs
   for cross-skill references) -> expect file created at two-level depth
   `skills/1-hourly/current-session/SKILL.md`.
3. **Update `ARCHITECTURE.md` and `skills/2-daily/close-the-loop/SKILL.md`:** Add the `1-hourly`
   Skills Index row, sharpen `close-the-loop`'s index row, and add the reciprocal contrast line in
   `skills/2-daily/close-the-loop/SKILL.md` -> expect `git diff` limited to the 3 doc surfaces +
   plan/ledger/receipts.
4. **Verify description limits & independent red controls:** Run a deterministic Python check
   measuring exact character and word counts of both delivered `current-session/SKILL.md` and
   `close-the-loop/SKILL.md` frontmatter `description` fields, plus **two independent red
   controls** through the same checker: a character-only over-limit string (`"x" * 1025`: fails
   char bound, passes word bound) and a word-only over-limit string (`" ".join(["x"] * 151)`:
   passes char bound, fails word bound) -> expect both delivered files `<= 1,024` chars and
   `<= 150` words, and each red control fails only its targeted ceiling.
5. **Run candidate-bound pairwise overlap sweep & manual smoke checks:** Record under
   `TESTS-RESULTS/2026-12-12+GH-1906/` (with `provenance.jsonl`) verification bound directly to the
   delivered candidate files (`skills/1-hourly/current-session/SKILL.md`, `ARCHITECTURE.md` Skills
   Index row, and `skills/2-daily/close-the-loop/SKILL.md` reciprocal contrast):
   - Pairwise overlap sweep of both precedence tables (proving no post/write row can fire ahead of
     a hold/stop/visibility row), plus **two controlled negative controls** (misordering a post row
     ahead of a hold row, and skipping post-preview live visibility recheck) showing the broken
     order yields an unintended write while the candidate holds.
   - Main-path and adjacent-path instruction walkthroughs against the candidate: default
     `/current-session` update (including line-1 scope + visible code-span literal marker matching
     draft line 1); `--preview` of 3 drafts with complete read (`Writes: 0 posted`, comments
     `checked`) vs mid-pagination failure (`incompletely checked`), followed by subset approval
     `post #1 and #3`, scoped omission `post #1, but hold #3` (only `#1` eligible), batch hold
     `post #1, but hold all writes for now` (zero writes), and private→public visibility flip on
     `#3` with unchanged comments; no-preview direct invocation with named-target hold
     (`/current-session — post updates, but hold the update to acme/widget#42` → `#42` held with
     zero writes while `#43` is eligible, vs no hold where both are eligible, vs unresolvable hold
     failing closed to row 1 with zero writes); readable target with known missing comment
     permission (row 7 terminal receipt `unposted — no comment permission` + paste-ready draft +
     comments `checked` + zero write attempts, vs granting comment permission making it eligible
     via row 8); public upstream paste-only draft → general `post them` (zero writes) → explicit
     per-target approval (eligible via row 8c) vs explicit target approval with unknown visibility
     (row 3 hold) or private-source evidence without separate disclosure approval (row 4 hold);
     bare "recap this session" hold; mixed-result run (target X lookup fails, target Y posts — no
     blanket zero-write claim); unchanged rerun / already-recorded dedupe; compacted session +
     author-safe PATCH preservation; orphan finding → `/idea`; and the `startswith` vs `contains`
     marker red control.
   -> expect `SUMMARY.md` + `provenance.jsonl` committed cleanly with zero local absolute paths or
   secrets.
6. **Run PDDA (task clone) and ALL `validate.sh` gates in a separate disposable full clone:**
   Run standalone `utils/pdda/pdda.sh run` in the task clone (`AGENTS.md:17-18` and
   `WORKTREE-SAFETY.md:528-538` forbid running `validate.sh` in a valued task clone). Then
   provision a separate disposable full qualification clone (recorded in Checkout Manifest) at the
   exact final candidate commit and run **every** `validate.sh` command (`./validate.sh --auto` and
   `./validate.sh --sequential --subsystem small` / pre-push gate) there -> expect exit 0 with zero
   errors, recorded candidate revision SHA, selected gate, exit code, and no new test files added
   (GH-831).
7. **Complete Step 8 Final Codex Relay QA & Step 9 PR publication:** Drive Final QA to Approved on
   the exact committed diff + smoke receipts, push from a disposable qualification clone with hook
   verified, open ready PR against `development`, audit/retire checkouts, and post the
   `start-task closeout` comment on #1906.

## Acceptance Criteria & Verification Scope

- **Test non-scope (GH-831):** No new `test/` suite, `validate.sh` registry entry, or executable
  script is added.
- **Deterministic checks:**
  - `utils/pdda/pdda.sh run` exits 0 in the task clone (frontmatter, status table, roadmap
    coverage, links).
  - Description-length check confirms delivered `current-session` and `close-the-loop` frontmatter
    `description` are both `<= 1,024` chars and `<= 150` words, witnessed by independent char-only
    (`1025 chars / 1 word`) and word-only (`301 chars / 151 words`) red controls.
  - `startswith` vs `contains` marker lookup red control (quoting comment rejected by `startswith`,
    matched by `contains`) recorded in `TESTS-RESULTS/2026-12-12+GH-1906/`.
  - Candidate-bound pairwise overlap sweep over both precedence tables (plus controlled misordering
    and skipped-visibility-recheck negative controls) proving hold/stop/visibility always wins.
  - Candidate-bound main-path and adjacent-path instruction walkthroughs (including subset approval
    `post #1 and #3`, scoped omission `post #1, but hold #3` vs batch hold `post #1, but hold all
    writes for now`, no-preview named-target hold (`hold acme/widget#42`), readable target with
    known missing comment permission (row 7 terminal receipt + paste-ready draft), private→public
    flip, explicit per-target upstream approval vs general `post them` / unknown visibility /
    unapproved private-to-public disclosure, preview read-coverage reporting `checked` vs
    `incompletely checked`, visible literal marker echo, and mixed-result per-target receipts) recorded under `TESTS-RESULTS/2026-12-12+GH-1906/` with
    `provenance.jsonl`.
  - Every `validate.sh` invocation (`./validate.sh --auto` and `--sequential --subsystem small` /
    pre-push gate) runs strictly in a separate disposable full qualification clone at the exact
    final candidate SHA and exits 0.
