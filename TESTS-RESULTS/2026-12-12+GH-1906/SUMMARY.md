# GH-1906 — `current-session` candidate verification (plan Steps 4–5)

- **Candidate commit:** `a7a6ed57ce66a4f4d397d1da517a033ede2a47c8` (after final QA round 3 fix; earlier candidates `05f2591ba`, `ea513684c`, `b5f00cd5a`)
- **Skill blob:** `skills/1-hourly/current-session/SKILL.md` = `1e0014da16b975836e9877ad57244f683a5ea03c`
- **Recorded:** 2026-12-12, by Claude Opus 5.5 (took over the task clone from Gemini 4 Neon / agy after its quota ran out)
- **Scope:** Markdown-only skill. No `test/` suite, `validate.sh` entry or executable script added (GH-831).
  The sweep model is kept as `sweep-model.py.txt` for audit only; it is not wired into any gate.

## Step 4 — description limits (GH-1861: ≤ 1,024 chars AND ≤ 150 words)

| Input | Chars | Words | Char bound | Word bound |
|---|---|---|---|---|
| `current-session` description (unchanged by r1 fixes) | 806 | 119 | pass | pass |
| `close-the-loop` description (with new contrast line) | 711 | 96 | pass | pass |
| Red control, char-only (`"x" * 1025`) | 1025 | 1 | **fail** | pass |
| Red control, word-only (`" ".join(["x"] * 151)`) | 301 | 151 | pass | **fail** |

Each red control fails only the ceiling it targets, so the checker catches both limits independently.

## Step 5 — precedence sweep and walkthroughs

`sweep-model.py.txt` encodes both first-match tables as written in the candidate skill
(Write intent rows 1–4; Target authorization rows 1–8 with row 7 split into known denial and
unknown access) and walks the plan's scenarios. Result: **56 checks, 56 pass, 0 fail**
(`sweep-results.json`, exit 0). Round 1 of final QA found the first model (36 checks) treated
"no known denial" as a grant and let "/current-session, just recap" write; both are corrected and
covered below. Round 2 found the model supplied approval ambiguity as an input flag and skipped
the bare-recap-after-preview overlap; ambiguity is now derived from the preview data and the
overlap is asserted.

- **Exhaustive overlap sweep, Target authorization:** all 16,384 combinations of the fourteen
  target facts — a post happens if and only if no hold/stop row (1–7) or operator omission fires.
  Pairwise: zero combinations where any stop row (1–7b) fires and row 8 still posts.
- **Exhaustive sweep, Write intent:** all 256 utterance combinations — a session-wide or
  unresolvable hold, an ambiguous approval, or recap-only wording (including bare recap after a
  preview) never yields a write.
- **Final QA r2 falsifiers (all pass, ambiguity derived from preview data):** one preview with
  #1–#3 + "post #1 and #3" → exactly {#1, #3}; same preview + "post them" → all three; two
  pending previews both holding a #1 + "post #1" → zero writes; one preview + "post #1 and #3,
  but hold #3" → {#1}; bare "recap this session" after a preview → row 2, nothing sent. NEG-D:
  row 3 moved ahead of row 2 makes that last case write; the candidate order does not.
- **Final QA r3 routing (all pass):** a pending review finding on PR #73 at one revision (parent
  issue #42) routes to #73 only; a separate durable requirement routes to #42 only; no finding kind
  routes to both.
- **Final QA r1 falsifiers (all pass):** "post #1" with two outstanding previews holding
  different #1 drafts → zero writes; one bound preview + "post #1 and #3" → exactly {#1, #3};
  "/current-session, just recap" and "summary only, update GitHub" → row 2, nothing sent; bare
  `/current-session` → row 4; public current-repo draft carrying private-sibling context → row 4
  hold, eligible once the context is removed; linked-only sibling with confirmed access → row 5
  hold; authorized sibling with unknown comment access → `held — comment access unknown`, no
  write; known denial → row 7 `unposted — no comment permission`; earlier `start-task closeout`
  holding decision A → only new decision B is sent, and a thread with A and B → `already
  recorded`.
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
