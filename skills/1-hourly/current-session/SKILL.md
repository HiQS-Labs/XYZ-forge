---
name: current-session
description: >-
  Recap every operator request in the current session, from session start to the last agent
  reply, in plain English with issue/PR numbers quoted; then close open GitHub feedback loops by
  posting findings, decisions, test results, recommendations and recon that never reached their
  existing issue or PR. Posts by default on /current-session or "recap this session and update
  GitHub"; --preview, --hold, "preview first" or "don't post yet" drafts everything and posts
  nothing until approved. Bare "recap this session" never writes. Never creates new issues
  (routes untracked findings to /idea or /file-xyz-bug). Not for unfinished-work hunting
  (close-the-loop) or open/rotting triage (standup). Use for /current-session, "close session
  feedback loops", or "what did I ask for this session and is it on GitHub".
---

# Current session

Two parts, in order: **Part 1** recaps what the operator asked for this session; **Part 2** writes
what the session learned back to the GitHub issue or PR that should hold it. The skill is
Markdown-only: no scripts, state files, timers or new issues.

Neighbours: unfinished commitments and missing downstream handoffs belong to
[`close-the-loop`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/close-the-loop/SKILL.md)
("what did we leave unfinished?"); open/rotting work belongs to
[`standup`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/1-hourly/standup/SKILL.md)
("where are we?", "what's open?"); new issues belong to
[`idea`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/1-hourly/idea/SKILL.md) or
[`file-xyz-bug`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/file-xyz-bug/SKILL.md);
a full session closeout (this skill's two parts plus owed work, checklist ticks and checkout
retirement) belongs to
[`end-session-xyz`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/end-session-xyz/SKILL.md).

## Write intent (first match wins; holds come before posts)

1. **Session-wide hold or preview** — `--preview`, `--hold`, "preview first", "dry run", "don't
   post yet", "hold all writes", "post #1, but hold all writes for now", any hold whose scope or
   target cannot be mapped reliably, an approval that cannot be bound to exactly one preview, or an
   approval in which any individual named draft ID or target is ambiguous within that preview (for
   example two outstanding previews that both have a `#1`). Approving several drafts, or all of
   them, from one bound preview is not ambiguous; that is row 3.
   Run Part 1, read live state where available, draft exact comments, **post nothing**, and ask
   which draft or scope is meant. A clear hold naming only specific, resolvable draft IDs or
   targets inside a posting request ("post #1, but hold #3", "post updates, but hold the update to
   acme/widget#42") is not session-wide; it is an explicit omission under row 3 or 4.
2. **Recap-only wording** — "just recap" or "summary only" anywhere in the request (even alongside
   `/current-session` or a mention of GitHub), or bare "recap this session" without
   `/current-session` and without naming GitHub updates. Run Part 1, list proposed updates, **post
   nothing**.
3. **Approval of one unambiguous preview** — the approval must bind to exactly one preview shown in
   this conversation, with every named draft ID mapping to one draft in it (otherwise row 1).
   Send set = `(selected ∩ previewed) \ explicit omissions`.
   - General approval ("go ahead", "post them") selects every previewed eligible draft and never
     sweeps in a row-5 external draft or a row-4 disclosure hold.
   - Selective approval ("post #1 and #3", "post #1, but hold #3") selects only the named drafts;
     a hold on a named draft is an omission.
   - A held row-5 draft joins `selected` only when the operator approves that exact target and
     draft by name (plus separate row-4 disclosure approval when that row applies).
   - Before each write, re-resolve `owner/repo#N`, rerun the **whole** Target authorization table
     and live dedup. Hold anything now ambiguous or disallowed (for example a private sibling repo
     that turned public). Re-preview any draft that changed or any session with new work since the
     preview.
4. **`/current-session`, or a request naming GitHub updates** ("recap this session and update the
   issues/PRs") — run Part 1, send set = `eligible \ explicit omissions`. Each omitted target gets
   `held — operator excluded`, zero writes, and its draft kept in chat. If a named hold cannot be
   resolved, fall back to row 1 and post nothing. Post the rest by default.

## Part 1 — Plain-English recap

- **Line 1, scope:** `Scope: full session`, or `Scope: partial — turns before <point> come from a
  compaction summary; earlier requests may be missing.` Never imply access to turns you lack.
- **Line 2, marker:** ``Marker: `<!-- current-session update: <session-key> -->` ``. The key is the
  harness's stable session ID when exposed, otherwise the session-start UTC time `YYYYMMDDTHHMMZ`.
  On a rerun, reuse the key already echoed earlier in the conversation. This visible line must equal
  line 1 of every drafted or posted comment, so the key survives compaction.
- **Then a numbered list** (`1..N`, chronological) of every distinct operator request from session
  start through the last agent reply before this invocation (not the invocation itself). Fold only
  pure repeat nudges ("continue"); keep pivots, cancellations, deferrals and unanswered asks.
- Each item: 1–2 plain sentences in the operator's own terms, an outcome label (`done`, `partly
  done`, `pivoted`, `dropped`, `deferred`, `still open`), and quoted numbers (`#N` or
  `owner/repo#N`). No play-by-play of what the agent ran.

## Part 2 — Close open GitHub feedback loops

### What counts

Scan the session for findings, decisions, test results, recommendations and recon, using the
review discipline of `close-the-loop` (respect corrections and superseding decisions; bind numbers
to the right repo; failed lookups mean unverified, not absent). Classify each item:

- **Observed this session** (command output, test run, file read, commit SHA, receipt) — post as
  observed. Report failures as faithfully as passes. Cite repo-relative paths or SHAs, never local
  absolute paths.
- **Claimed, inferred, recalled, or only in a compaction summary** — post only labelled
  `unverified`.
- **Brainstorms, unaccepted suggestions, superseded options** — exclude, unless the rejection was
  itself an accepted decision worth recording.
- **Sensitive** — strip credentials, tokens, raw transcripts, local paths and unrelated private
  context.

### Target authorization (first match wins; hold/stop before post)

1. **No existing issue/PR** — do not create one. List it under `Untracked findings` with evidence
   and a route (`/idea`, `/file-xyz-bug`, or `PARKED/`).
2. **Ambiguous repo or number** (`owner/repo#N` unresolved) — hold; name the ambiguity.
3. **A required live read failed, or repo visibility / issue state is unknown** — hold. No consent
   of any kind overrides a missing live read.
4. **Public target, and the finding or any context in the draft came from a private repo** (same
   org included) without separate, explicit disclosure approval for that exact target and draft —
   hold and ask. Removing the private context instead clears this row. Row-5 approval alone never
   clears this row.
5. **Third-party, public upstream, or merely read/mentioned/linked repo** (not explicitly
   established this session as an authorized work target; org membership or a link in chat is not
   authorization) without explicit approval for that exact target and draft — hold and render
   `Paste to owner/repo#N`. General approval never clears this row.
6. **Issue closed or PR merged, and no material missing evidence still matters** — skip
   (`closed — no material missing evidence`).
7. **Comment-write access not established.** Rows 1–6 cleared, but:
   - the authenticated `gh` account is known to lack comment permission (locked conversation,
     archived repo, missing permission in metadata) — do not attempt a write; render the
     paste-ready draft and receipt `unposted — no comment permission`; or
   - access cannot be determined from the live reads — do not attempt a write; render the
     paste-ready draft and receipt `held — comment access unknown`.
   Read coverage stays `checked` in both cases.
8. **Eligible** — a confirmed issue/PR that cleared rows 1–7 **with comment-write access
   established**, not omitted by an operator hold, in (a) the current repo, (b) a sibling repo
   explicitly established this session as an authorized work target, or (c) a row-5 repo with
   explicit per-target approval (plus row-4 disclosure approval when it applies). Post, or draft
   only when Write intent says hold.

### Routing and dedup

- One canonical target per finding: the **issue** holds durable decisions, requirements, recon and
  recommendations; the **PR** holds implementation-specific test results, review findings
  (including ones still awaiting a disposition, with any recommended fix) and their dispositions
  for a specific revision. Never cross-post the same prose to both.
- Read the live body and **all** comments first (`--paginate`), including `start-task closeout`,
  `todo-list closeout` and human comments. Drop anything already recorded. If nothing new remains,
  make **zero writes** and report `already recorded`; never post a "nothing new" comment. Dedup is
  per entry: an earlier closeout on the target drops only what it already says, so genuinely new
  evidence still gets this skill's own comment.

### Comment mechanics

Reuse only the lookup, create/PATCH and paste mechanics of
[`todo-list` §4](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/todo-list/SKILL.md#4-close-the-loop-on-github)
(its steps 3–4). Its target scope and "no second comment after a `start-task closeout`" rule do
not apply here; target selection and dedup are this skill's own (above). Differences:

- First line of every comment: `<!-- current-session update: <session-key> -->` (the Part 1
  marker, byte for byte). Then short sections as needed: **Findings**, **Decisions**, **Evidence**,
  **Recommendations**, **Still open**.
- Lookup: `gh api repos/OWNER/REPO/issues/N/comments --paginate --jq '.[] | select(.body |
  startswith("<marker>")) | .id'` — `startswith`, never `contains` (a comment quoting the marker
  must not match). Works for issue and PR conversation comments. Never `--edit-last`.
- Before PATCHing a matched comment, confirm its `user.login` equals `gh api user --jq .login`, and
  keep every earlier valid entry in it so a compacted rerun never erases earlier turns. If
  continuity is unclear, hold that target instead of overwriting.
- Only a lookup that exits 0 with no match permits a create. A failed lookup, create or PATCH is
  `unposted` (or `unknown` when the write may have landed — read back before retrying); keep the
  rendered body in chat and claim no URL.
- Never close, reopen, relabel, submit PR reviews, or edit issue/PR titles or bodies.

### Degraded mode and receipt

- Scope every failure and every `Paste to owner/repo#N` block to the affected target only, and keep
  going with independent targets. Say which kind of failure it was: `unposted — live lookup failed
  (unchecked)`, `unposted — live comments incompletely checked`, or `unknown — write outcome
  uncertain; read back before retrying`. Without a working, authenticated `gh`, render every draft
  for paste.
- Report write outcome and read coverage separately, from the actual receipts:
  - `Writes: 0 posted` only when every target's receipt is zero-write.
  - Comments `checked` (every evaluated target fully paginated), `incompletely checked` (any read
    or page failed), or `unchecked` (no live lookup ran). A `--preview` run that read live comments
    reports `checked`.
- End with one line per target: `posted` + URL, `updated` + URL, `already recorded`, `closed — no
  material missing evidence`, `held` + reason, `unposted` + reason, `unknown` + read-back reminder,
  or `rendered for paste`. Then `Untracked findings`, if any.
