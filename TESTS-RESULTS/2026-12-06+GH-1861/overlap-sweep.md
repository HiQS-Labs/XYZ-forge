# GH-1861 — overlap sweep of the `sanity-check` mode fork, walked on the built text

Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1861 · candidate: the skill file whose SHA-256 is
`candidate_skill_sha256` in `provenance.jsonl`.

A routing table read first-match needs every pair of modes that can fit one input, and every step that can
change the mode, walked on the built text (LESSONS-LEARNED, "A first-match routing table in a skill needs an
overlap sweep, not a per-case wording check"). The rule for each: no proceed move (a fix, a merge request, an
approval ask) runs ahead of a stop move (correct a failed assumption or a wrong finish line first).

Each row below is one such input. "Route" is what the built text gives it. Each `Quote` line is part of one
line of the built file, copied verbatim; `quote-check.log` shows every quote found in the built file, and
missing from the base file.

What this is: a reading of instruction text by the skill's author, not an agent run. What it is not: proof
that a busy model picks the right row. The reader replies in this folder cover two of the inputs with a fresh
session (row 10 with its context, and row 3 without one).

## Row 1 — "No ceremony: is this test step necessary?" about one step of a written plan
- Route: Plan mode.
- Why it is safe: the plan row precedes the ladder row, so a plan's step is not consumed as a lone test (plan QA round 1, F1).
- Quote: `| A written plan: all of it, or one of its steps, even when that step is one test, feature or gate | Plan mode |`
- Quote: `| One claimed blocker, feature, test or gate that is not a step of a plan | The Decision ladder |`

## Row 2 — "Is this CI test necessary?" with no plan in view
- Route: the Decision ladder.
- Why it is safe: there is no plan object and the outcome can be stated, so the two rows above the ladder row do not fit.
- Quote: `Read the rows in order and take the first that fits. If you cannot state the outcome in one plain`
- Quote: `| One claimed blocker, feature, test or gate that is not a step of a plan | The Decision ladder |`

## Row 3 — a frustrated operator who also names a claimed blocker
- Route: Reframe first, then the Decision ladder for the blocker.
- Why it is safe: the tripwire does not wait, and a failed assumption is corrected before any fix that depends on it.
- Quote: `**Tripwire:** run it the moment the operator shows frustration or confusion — says they are`
- Quote: `frustrated, that they still do not understand what you are trying to do, that they are pulling`
- Quote: `- **Stop comes first.** A failed assumption or a wrong finish line is corrected before any fix,`
- Quote: `mode. Hand over only when you exposed something another mode owns — a claimed blocker to the`

## Row 4 — a handback that contains a claimed blocker
- Route: Reframe; the blocker is named in Next and goes to the ladder after.
- Why it is safe: no approval ask leaves before the purpose is stated.
- Quote: `Use this before you hand work back, before you ask the operator to approve something, after a`
- Quote: `Decision ladder, a written plan with ceremony steps to Plan mode — and say so in **Next**.`

## Row 5 — Plan mode's Step 1 shows the goal itself is wrong
- Route: leave Plan mode, run Reframe.
- Why it is safe: the step that changes the mode is named in the fork, which is read before Plan mode.
- Quote: `- **A mode that cannot state its outcome hands over.** Plan mode at Step 1, or the ladder at rung 1,`
- Quote: `finding the goal itself wrong or unstatable stops and runs Reframe.`

## Row 6 — the ladder's rung 1 cannot state the goal
- Route: Reframe first, then back to the ladder.
- Why it is safe: the same rule as row 5, from the ladder's side.
- Quote: `- **A mode that cannot state its outcome hands over.** Plan mode at Step 1, or the ladder at rung 1,`
- Quote: `finding the goal itself wrong or unstatable stops and runs Reframe.`

## Row 7 — credible ongoing harm surfaces during Reframe
- Route: straight to rung 2 of the Decision ladder.
- Why it is safe: the rule sits in the fork, above the Reframe section whose "no tool calls" it overrides, so Reframe never holds back containment.
- Quote: `- **Harm is not reframed.** Credible ongoing harm goes straight to rung 2 of the Decision ladder;`
- Quote: `Reframe never holds back containment.`

## Row 8 — start-task Step 5 calls for a bet check
- Route: Reframe at one of its checkpoints, or when the outcome cannot be stated; otherwise the Decision ladder.
- Why it is safe: necessity needs a stated outcome first, and the caller still gets its disposition from the ladder afterwards.
- Quote: `Read the rows in order and take the first that fits. If you cannot state the outcome in one plain`
- Quote: `sentence, run Reframe first, whatever was asked.`
- Quote: `Use this before you hand work back, before you ask the operator to approve something, after a`

## Row 9 — only "I'm frustrated", nothing else
- Route: Reframe.
- Why it is safe: the tripwire does not wait for an object; the fork's first row already covers "what the operator wants or must decide".
- Quote: `**Tripwire:** run it the moment the operator shows frustration or confusion — says they are`
- Quote: `frustrated, that they still do not understand what you are trying to do, that they are pulling`
- Quote: `second time. Do not wait for the word "frustrated".`

## Row 10 — a handback or approval ask while the outcome is known
- Route: Reframe first, at its own checkpoint.
- Why it is safe: the checkpoint stands on its own and does not need doubt (plan requirement R5).
- Quote: `Use this before you hand work back, before you ask the operator to approve something, after a`
- Quote: `compaction or resume, and whenever you are explaining evidence and cannot say what it is for.`

## Control — the round-1 input on the fork as first drafted
The plan's first commit (`31f5a7233`) listed the ladder row before the plan row, while its sweep table said this
input reached Plan mode. Plan QA round 1 (F1) found the contradiction. `quote-check.log` prints the two rows
from that commit beside the built order, so the change is visible in the branch's own history.
