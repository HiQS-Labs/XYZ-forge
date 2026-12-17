---
name: sharpen
description: Run a read-only two-pass parallel research and primary-source verification loop for fresh questions (including non-code decisions) or existing-plan refreshes. Activate only on explicit triggers such as /sharpen, sharpen this plan, sharpen this question, or two-pass research check. Do not activate on routine edits, /recon, /consult, /better-options, /triangulate, or tasks requiring file or GitHub writes.
---

# Sharpen

Run a strictly read-only two-pass loop to pressure-test a fresh question (including non-code decisions) or refresh an existing plan. Pass one dispatches lightweight parallel workers across three research lenses, and pass two verifies decision-changing claims against primary sources before delivering one prioritized recommendation or a concrete plan delta.

## Explicit Triggers and Non-Triggers

Activate only when the user explicitly requests this workflow with phrases such as `/sharpen`, "sharpen this plan", "sharpen my plan", "sharpen this question", "research and sharpen this", or "run a two-pass research check".

Do not activate on any of the following requests.

- Routine code edits, bug fixes, refactoring, or direct implementation work.
- Codebase blast-radius or call-chain mapping (use `/recon`).
- Cross-model CLI panels in a git worktree (use `/consult`).
- Option-menu comparison without parallel worker research (use `/better-options`).
- Effort-depth scoping without parallel worker research (use `/triangulate`).
- GitHub issue triage or closing sweeps (use `/stale-issues`).
- Any task expecting file edits, commits, or GitHub writes.

## Operating Guardrails

- **Read-only end to end** — Never edit files, run mutating commands, commit changes, or write to GitHub during a `/sharpen` run.
- **No recursive delegation** — Pass-one workers gather evidence and recommend a course of action. Forbid workers from spawning subagents or launching background jobs.
- **Minimal disclosure** — Send each worker only the bounded question or relevant plan excerpt, its lane objective, applicable constraints, and the return contract below. Withhold unrelated repository files, secrets, credentials, and personal context.
- **Source freshness** — Record publication, commit, or verification dates on external and internal facts. Flag undated or potentially stale claims so pass two can re-verify them.
- **Missing baseline check** — When the user asks to refresh an existing plan and the baseline cannot be located in the conversation, supplied material, or accessible project sources, stop immediately and ask for the baseline rather than inventing one. When a fresh question lacks enough framing to anchor research, ask one concise clarifying question before dispatching workers.

## Pass 1 — Parallel Worker Research

Identify the mode from the request (Fresh Question or Existing-Plan Refresh), then run three research lenses.

1. **Current Evidence** — Gather up-to-date facts, primary documentation, real constraints, and current state relevant to the decision or baseline plan.
2. **Alternatives** — Surface competing options, adjacent approaches, tradeoffs, and overlooked paths not yet represented in the question or plan.
3. **Challenges** — Stress-test assumptions, expose failure modes, hidden costs, stale premises, and direct counter-evidence against the leading direction.

### Model and Count Policy

- **Default workers** — Launch three parallel read-only subagents and prefer Haiku only when the host platform supports selecting Haiku.
- **Explicit overrides** — Honor any user-specified model, provider, or worker count. Treat zero workers as a request for solo analysis. Never silently substitute a different model, provider, or count. If the host cannot satisfy an explicit constraint, stop and inform the user clearly instead of substituting silently.
- **Truthful fallback** — When running with defaults and Haiku is unavailable, use the lightest supported read-only model and name the actual model used in the final output. When the host cannot run parallel subagents, run the same three lenses serially yourself in order and disclose that serial fallback explicitly.
- **Custom counts** — When the user explicitly requests a worker count other than three, assign the three lenses cleanly across the requested worker count so Current Evidence, Alternatives, and Challenges are all still covered and reported, and note that mapping in the execution disclosure.

### Worker Return Contract

Instruct every worker to stay read-only, avoid spawning subagents, note source dates or freshness status, and return all four elements.

1. **Sourced findings** — Concrete facts with file paths, URLs, or citations and dates.
2. **Initial recommendation** — A clear call from that lens.
3. **Uncertainty** — Assumptions, confidence limits, and undated or stale points.
4. **Evidence gaps** — Specific high-leverage claims the outer agent should verify directly.

## Pass 2 — Outer Verification and Synthesis

The outer agent owns the final call. If a worker fails or returns no evidence, disclose the gap and check that lens yourself where possible. Respect explicit constraints and never count a failed worker as a completed review.

1. **Verify decision-changing claims** — Independently check every claim that changes the recommendation or modifies a plan step against primary sources (official documentation, specifications, source files, or authoritative records). Do not carry unverified worker claims forward as settled fact.
2. **Resolve disagreements on evidence** — When lanes conflict, inspect primary sources to settle the split rather than voting or averaging. When primary evidence cannot settle a conflict, preserve the disagreement openly under Remaining Uncertainty.
3. **Audit freshness** — Discard or qualify outdated claims and call out baseline assumptions that drifted since the original plan was written.
4. **Synthesize the result** — For a fresh question, produce one prioritized recommendation with clear next steps. For an existing-plan refresh, produce a sharpened plan with an explicit **Plan Delta** separating what to keep, change, add, and drop relative to the baseline, tying each change to verified evidence.

## Output Structure

Lead with the recommendation or revised plan. Fold the following details into one concise answer, avoiding duplicate summaries.

- **Execution Disclosure** — State the mode (Fresh Question or Existing-Plan Refresh), worker count, actual worker model (unknown if hidden by the host) or serial fallback, and any honored user constraints.
- **Pass-One Lane Snapshot** — Summarize each lens's sourced findings, initial recommendation, and points of disagreement.
- **Primary-Source Verification** — List the decision-changing claims checked directly, the primary sources consulted, freshness notes, and how worker disagreements were resolved.
- **Recommendation or Plan Delta** — Deliver one prioritized recommendation for fresh questions, or an explicit Keep, Change, Add, and Drop delta plus the sharpened plan for plan refreshes.
- **Reasoning and Remaining Uncertainty** — Explain the core tradeoffs briefly and list unresolved risks, stale-source caveats, or evidence gaps.

## Examples

- `/sharpen Should our remote team replace two of four annual offsites with regional meetups?` Compare actual travel costs, alternative schedules and access for isolated teammates. Check the budget and attendance records before recommending a change. If those records are missing, say what would change the call.
- `/sharpen docs/migration-plan.md using 2 Sonnet workers` Give one worker current evidence and challenges, the other alternatives. Check disputed API deadlines against current vendor notices. Return revised sequencing and explain which steps changed. Leave the file untouched.
