# GH-2017 · next-steps-mod Or: line — manual checks

Candidate: `8597595061e7eb9ed8a53c478bf88288b9c617c0` (branch `feat/XYZ-forge-gh2017-next-steps-or-line-2026-12-29`).
Base / old mod: `d5504ab6f` (origin/development). macOS darwin, Claude Code 2.1.347, Node 22.
No suite or registry entry was added (GH-831); these are manual checks.

## Results

| Check | Old (`d5504ab6f`) | New (candidate) | Verdict |
|---|---|---|---|
| Parser smoke, 7 cases ([parser-smoke.txt](parser-smoke.txt)) | 6/7, exit 1: drops the `Or:` line; the duplicate-`Next:` case gives the expected duplicate button | 7/7, exit 0 | PASS; red control fails as expected |
| Typecheck via `claude plugin validate` ([validate.txt](validate.txt)) | 0 TS errors | 0 TS errors; red control (render reads `found.also`) shows 4 | PASS |
| Model sample, scenario A: either/or ([model-sample.txt](model-sample.txt)) | 3/3 label the alternative `Also:` | 3/3 label it `Or:`; run 3 also adds a real follow-up as `Also:` | PASS |
| Model sample, scenario B: add-on step | 3/3 `Also:` | 2/3 `Also:`; run 2 `Or:` for "run CI first before opening the PR", a real alternative to opening it now | PASS (judgment call on run 2) |
| New parser over the 6 real new-policy outputs | — | every answer has its `Next:`; extras' kinds: A1 or · A2 or · A3 also,or · B1 also · B2 or · B3 also | PASS |

## How it was run

**Parser smoke.** `parser-smoke.js` reads a `register.tsx`, pulls out the real `LINE` regex and the
`parse` body (strips only the two type annotations and the `!` assertion), runs seven inputs, compares
each with the expected JSON, and exits 1 on any mismatch. Old and new results are normalised to
`{next, extras: [{text, kind}]}` (old `also` strings count as kind `also`).

```js
// usage: node parser-smoke.js <register.tsx> <old|new>
const fs = require('fs')
const [file, mode] = process.argv.slice(2)
const s = fs.readFileSync(file, 'utf8')
const LINE = eval(s.match(/const LINE = (.+)/)[1])
const start = s.indexOf('const parse = ')
const body = s.slice(s.indexOf('{', s.indexOf('=>', start)) + 1, s.indexOf('\n}\n', start))
  .replace(/const found: Steps/, 'const found')
  .replace(/\(text: string, kind: 'also' \| 'or'\)/, '(text, kind)')
  .replace(/m\[1\]!/g, 'm[1]')
const parse = new Function('answer', 'turnId', 'LINE', body)
const norm = r => ({ next: r.next, extras: r.alts ?? r.also.map(text => ({ text, kind: 'also' })) })
const cases = [
  ['main: Next + Or + bold Also', 'Done.\n\nNext: Apply the suggestions to PR #10, then merge\nOr: Merge PR #10 as approved; suggestions in a follow-up\n**Also:** Close issue #9 after the merge',
   { next: 'Apply the suggestions to PR #10, then merge', extras: [{ text: 'Merge PR #10 as approved; suggestions in a follow-up', kind: 'or' }, { text: 'Close issue #9 after the merge', kind: 'also' }] }],
  ['old: Next + two Also', 'x\nNext: Commit\nAlso: Open the PR\nAlso: Deploy',
   { next: 'Commit', extras: [{ text: 'Open the PR', kind: 'also' }, { text: 'Deploy', kind: 'also' }] }],
  ['old: duplicate Also', 'Next: Commit\nAlso: Open the PR\nAlso: Open the PR',
   { next: 'Commit', extras: [{ text: 'Open the PR', kind: 'also' }] }],
  ['old: third extra past the cap', 'Next: A\nAlso: B\nAlso: C\nAlso: D',
   { next: 'A', extras: [{ text: 'B', kind: 'also' }, { text: 'C', kind: 'also' }] }],
  ['old: second, different Next', 'Next: A\nNext: B\nAlso: C',
   { next: 'A', extras: [{ text: 'B', kind: 'also' }, { text: 'C', kind: 'also' }] }],
  ['old: no block', 'Just an answer.', { next: null, extras: [] }],
  // The one deliberate difference: a second Next identical to the first.
  ['dup Next (changed)', 'Next: A\nNext: A\nAlso: C',
   mode === 'old' ? { next: 'A', extras: [{ text: 'A', kind: 'also' }, { text: 'C', kind: 'also' }] }
                  : { next: 'A', extras: [{ text: 'C', kind: 'also' }] }],
]
let fail = 0
for (const [name, answer, want] of cases) {
  const got = norm(parse(answer, 't', LINE))
  const ok = JSON.stringify(got) === JSON.stringify(want)
  if (!ok) fail++
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}  got=${JSON.stringify(got)}`)
}
console.log(`${mode}: ${cases.length - fail}/${cases.length} as expected`)
process.exit(fail ? 1 : 0)
```

**Typecheck.** `claude plugin validate <mod>` typechecks `hooks/register.tsx` against `types/` but
reports TS diagnostics as warnings and exits 0 either way, so the check is the count of `error TS`
lines. Red control: the candidate with `found.alts.map` changed back to `found.also.map` → 4 errors
(`TS2339: Property 'also' does not exist on type 'Steps'` plus three implicit-any).

**Model sample.** Old and new mod copied out of git (`git archive <sha> skills/2-daily/next-steps-mod`),
each loaded with `--plugin-dir`, so the real `prompt.compose` hook supplies the policy:

```bash
claude -p "<scenario>" --setting-sources project --plugin-dir <copy> --tools '' --model sonnet --no-session-persistence
```

Run from an empty directory, 3 runs per scenario per version. Controls: the same command with no
`--plugin-dir`, asked whether its system prompt has a "Next steps (next-steps-mod)" section, answered
NO; with `--plugin-dir <new>` it answered YES. So the installed user-level mod did not leak into the sample.

- Scenario A: "PR #10 is approved by Jose and CI is green. He left two optional suggestions. I can
  either apply his suggestions before merging, or merge now as approved and put the suggestions in a
  follow-up PR. In one sentence, tell me where things stand."
- Scenario B: "I pushed the fix for issue #12 to branch fix-12 and the tests pass locally. No PR is
  open yet. In one sentence, tell me where things stand."

## Limits

- Small sample (3 runs per cell, one model): it shows the wording works, not how often real sessions follow it.
- The band (dim "or" before an `Or:` button) was not seen in a live session; only the typecheck covers the render code.
- A saved `steps-1` value read by the new code (or `steps-2` by the old) was not exercised; the
  engine's shape-tag contract (register.tsx comment at the atom) is relied on.
