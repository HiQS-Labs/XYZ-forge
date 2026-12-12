# GH-1906 — `current-session` candidate verification (plan Steps 4–5)

- **Candidate commit:** `05f2591ba4ccb3f6b3aea20ecc440f508663d79a`
- **Skill blob:** `skills/1-hourly/current-session/SKILL.md` = `5d20087193efc85fb73878c3bc05086fe6157dbe`
- **Recorded:** 2026-12-12, by Claude Opus 5.5 (took over the task clone from Gemini 4 Neon / agy after its quota ran out)
- **Scope:** Markdown-only skill. No `test/` suite, `validate.sh` entry or executable script added (GH-831).
  The sweep model is kept as `sweep-model.py.txt` for audit only; it is not wired into any gate.

## Step 4 — description limits (GH-1861: ≤ 1,024 chars AND ≤ 150 words)

| Input | Chars | Words | Char bound | Word bound |
|---|---|---|---|---|
| `current-session` description | 806 | 119 | pass | pass |
| `close-the-loop` description (with new contrast line) | 711 | 96 | pass | pass |
| Red control, char-only (`"x" * 1025`) | 1025 | 1 | **fail** | pass |
| Red control, word-only (`" ".join(["x"] * 151)`) | 301 | 151 | pass | **fail** |

Each red control fails only the ceiling it targets, so the checker catches both limits independently.

## Step 5 — precedence sweep and walkthroughs

`sweep-model.py.txt` encodes both first-match tables exactly as written in the candidate skill
(Write intent rows 1–4; Target authorization rows 1–8) and walks the plan's scenarios.
Result: **36 checks, 36 pass, 0 fail** (`sweep-results.json`, exit 0).

- **Exhaustive overlap sweep, Target authorization:** all 1,024 combinations of the ten target
  facts — a post happens if and only if no hold/stop row (1–7) or operator omission fires.
  Pairwise: zero combinations where any stop row fires and row 8 still posts.
- **Exhaustive sweep, Write intent:** all 64 utterance combinations — a session-wide or
  unresolvable hold, or recap-only wording, never yields a write.
- **Negative controls (broken order writes, candidate holds):**
  - NEG-A: row 8 moved ahead of row 4 → private-source finding posts to a public repo; candidate holds.
  - NEG-B: approval reuses the preview verdict without the live recheck → posts after a
    private→public flip on `#3`; candidate rerun of the whole table holds.
  - NEG-C: Write-intent row 4 ahead of row 1 → `/current-session --preview` writes; candidate posts nothing.
- **Walkthroughs (all pass):** default `/current-session` posts all eligible; `--preview` posts
  nothing; `post #1 and #3` → {#1, #3}; `post #1, but hold #3` → {#1}; `post #1, but hold all
  writes for now` → none; bare "recap this session" → none; direct invocation with `hold
  acme/widget#42` → only #43, without the hold → both, unresolvable hold → none; public upstream
  draft held under general `post them`, eligible on explicit per-target approval (8c), still held on
  unknown visibility (row 3) or undisclosed private source (row 4); known missing comment
  permission → row 7 `unposted — no comment permission`, granting it → row 8; orphan finding →
  `Untracked findings`; closed with nothing material → skip.
- **Receipts:** mixed run (X lookup fails, Y posts) → 1 write, `incompletely checked`, no blanket
  zero-write claim; `--preview` full read → `Writes: 0 posted`, `checked`; mid-pagination failure
  → `incompletely checked`; no `gh` → `unchecked`.
- **Marker:** `startswith` matches the skill's own comment and rejects a comment quoting the
  marker; red control — `contains` wrongly matches the quoting comment. The visible chat code span
  equals draft line 1 byte for byte.
- **Dedupe / compaction:** unchanged rerun → `already recorded`, zero writes; compacted rerun
  PATCH keeps the turn-1 entry and adds the new one; PATCH refused when the comment author is not
  the authenticated user.

## Limits of this evidence

This is a model of the written tables, not a live agent run against GitHub. It proves the order
and wording of the rules do what the plan requires; it does not prove a given agent will follow
them. Final QA (plan Step 7) reviews the skill text directly.
