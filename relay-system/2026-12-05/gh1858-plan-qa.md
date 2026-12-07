---
Goal: GH-1858 plan QA
Date: 2026-12-05
NEXT: Host
STATUS: Open
---

# Independent plan QA — round 1

Reviewer: Claude, different model family from Codex author. Review only; writes limited to this relay thread. Do not run tests or edit production code.
Operational envelope: local landing CLI, explicit-set confirmation, no Markdown parsing; commensurate complexity and AGENTS.md no new suites policy.

Read ONLY PROJECT/2-WORKING/GH-1858-CONFIRM-CLOSERS.md first. Before supplementary files, append 2–5 sentences under What this proposes and How the existing system works, per this document, plus What it is not (label inference/unknowns). Preserve this initial paraphrase and its plan-only input boundary.
Then inspect the source paths in that plan and append a Source-backed assessment under the same reviewer round. Grade every acceptance requirement including issue comment additions, batch union, canonical identities, empty commits, lookup failures, body-only drift and final group check. Check publication placement and test honesty; identify how unchanged base would fail. Is the design the smallest adequate extension? Check TOCTOU across external I/O: require a fresh read as close to publication as possible, disclose non-atomic GitHub semantics rather than inventing locks. Check plan contains whole #1858 scope. No new suites or speculative machinery.

Use heading ### Round 1 · Reviewer · Claude, then substantive review text. Give Verdict: Approved or Changes requested. For approval set STATUS: Approved, NEXT: Host. Otherwise NEXT: Host and leave STATUS open. Only append and update headers, preserving the driver marker.

### Round 1 · Reviewer · Claude

#### What this proposes (plan-only input, pre-source)

GH-1858 adds a required `--closes N,M|none` CLI flag to all landing paths. Before any merge or push executes, the operator must explicitly name the issues the PR(s) will close; the guard compares this stated set against the GitHub-read `closingIssuesReferences` and refuses if they do not match or if confirmation is absent. This surfaces the case where quoted or negated body prose creates closing links the operator did not intend — the incident class documented in #1809 and #1859.

#### How the existing system works (per plan)

`closing_keyword_refusal()` currently guards only the commit-message side: it fetches the GitHub `closingIssuesReferences` set via `pr_closing_refs()`, scans `base..head` commit text via `commit_message_closers()`, and refuses if any commit names an issue not in the PR links. Body/manual links are silently permitted — that is the gap. The guard runs at five publication boundaries: preview/execute guard (2662), final eligibility check (2993), `land_via_local_merge` pre-push (1404), group decision (3509), and `--check-closers` read-only path (1532).

#### What it is not

This is not an intent classifier or Markdown parser. It cannot lock PR bodies or make GitHub reads and publication atomic. It does not infer whether a quoted link was accidental. It cannot guarantee the GitHub link set is unchanged between the confirmation read and the actual push.

---

#### Source-backed assessment

**Acceptance: missing/mismatched confirmation refuses; exact set passes.**
Verified against `closing_keyword_refusal` (1510–1529). The function already calls `pr_closing_refs()` fresh each time and rejects on lookup failure. The plan's new guard adds a second comparison — operator-stated set vs GitHub-read set — at the same call sites. The design is a coherent additive extension of the existing pattern. No structural change to the caller chain is required.

**Batch union.**
Group path at 3509 iterates `early_ordered` and calls `closing_keyword_refusal` per PR. The plan specifies the operator confirms once for the whole batch (union), not once per member. This is consistent with how the group path already accumulates `allowed` as a union in `run_check_closers` (1551–1566). The plan is explicit: "batch union must work without demanding each member equal the whole union." Design is sound.

**Canonical identities.**
`pr_closing_refs()` (1470–1477) already normalizes all refs to lowercase `owner/repo#N`. Unqualified numbers resolve to `slug` (the canonical repository from the GraphQL response). The plan's `--closes N,M|owner/repo#N` input format maps directly onto this existing representation. No new normalization machinery is needed.

**Empty commits.**
When `commit_message_closers()` returns `{}` (no commit keywords), the existing guard returns `""` (passes) without printing the GitHub link set. The plan correctly identifies this as the gap: body-only drift and manual links pass silently. The new guard must print the confirmed vs linked set at every call site, not only when commit keywords exist. Source-verified: line 1494–1495 returns early with `{}`, and 1525 short-circuits on empty `unintended`. The plan's requirement to "print full canonical linked set, including foreign/manual/body links when commits are empty" is necessary and correct.

**Lookup failures.**
`pr_closing_refs()` raises `ValueError` on any failed or malformed response (1463–1476); `closing_keyword_refusal` converts it to a refusal string (1515–1516). The new guard inherits this behavior: fail closed if the GitHub read fails. Plan says "fail closed on malformed/missing confirmation or lookup." Consistent with existing code.

**Body-only drift and final group check.**
`run_check_closers` (1532–1582) calls `pr_closing_refs()` fresh for each member PR (1561). The plan requires the same fresh-read discipline at every boundary. Source-confirmed: `land_via_local_merge` pre-push (1404) calls `closing_keyword_refusal(clone, base, cand, info)` with `info` from a live `refresh_pr`; the new guard's re-read is the same pattern. The final `--check-closers` path will also need to accept `--closes` as a companion argument; currently it is refused with all other flags (3318–3322). The plan implies this parser change without naming it explicitly — it is a small, low-risk implementation detail derivable from the design, not a plan defect.

**Publication placement.**
All five publication boundaries are named and confirmed in source. The plan covers direct (`gh pr merge`, via execute path at 2993), B1 (routed through `land_via_local_merge`, called at 3009), local rung (1404), group decision (3509), and `--check-closers` (1532). Scope is complete.

**Test honesty.**
Plan extends `gh534_phase_b_tests.py` only — no new suite. Specified cases: #1809-shaped quoted/negated links, `none`, exact set, canonical case/foreign, lookup failures, multi-member union, body-only drift, local rung, group final. Existing stubs drive `main()` and record publication calls, so the new confirmation flag is exercisable there. Plan says adapt prior success fixtures to explicit confirmations without weakening old rejection assertions — correct discipline; commit-closer rejections must stay red for the existing inputs.

**Unchanged base would fail.**
Base (1236155ed) has no `--closes` flag and no confirmation comparison. A regression replay of the new test cases against base must fail because (a) the flag does not exist and (b) `closing_keyword_refusal` has no confirmation path. Plan step 4 specifies this correctly.

**Smallest adequate extension.**
One new CLI flag, one added comparison in the guard function, no new subsystems, no stored schema changes, no new test suite, no CI registry changes. The plan explicitly lists what is excluded (Markdown parsing, model-driven intent classifier, unrelated cleanup). Verified: the existing guard structure at 1510–1529 and 1532–1582 is the right extension surface.

**TOCTOU / GitHub non-atomicity.**
Plan correctly discloses: "GitHub can change links after the last read; this check cannot lock PR bodies." The mitigation — fresh reads at each boundary rather than caching by head SHA — is the best available. Plan explicitly says "a body edit does not change the pin," meaning head-SHA pinning is preserved and only the link read is refreshed. The design does not invent a lock or overstate the guarantee. This is honest and adequate.

**Whole #1858 scope.**
All five publication boundaries, SKILL.md update, issue comment on close, and regression evidence retention are present in the five ordered steps. No scope gap identified.

**Issue comment additions.**
Correctly placed in step 5 (post-PR closeout), not in step 2 (core implementation). No concern.

---

Verdict: Approved

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (claude-reviewer)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->

Host disposition: reviewer verdict preserved above; terminal approval rejected by relay-drive, review-body-rewritten exit 4. This thread has no accepted independent approval. Implementation blocked. See TESTS-RESULTS/2026-12-05+GH-1858/plan-stop.json.
