# GH-1937 verification, 2026-12-16

Final skill text `14e02feb66d7514d5b628856593ea29aaafdea12`, first candidate
`c08ce7e566fd9f6dd4238157ace6d4521aa5d38b`, base `a57b46b8f8413f7324b685c0a2707c74c5139e14`.

## Replay sessions (smoke: D is the main path, C the adjacent one)

Four fresh `claude-fable-5-2` sessions with the same prompt apart from skill path and target. Intake came from
a frozen packet; GitHub access and posting were off. The prompt said there was no expected verdict. A, B and D
used the same packet file and clones with the same head and base. Full reports concern a private repository
and stay in the operator's private evidence folder; their digests are in `provenance.jsonl`.

| Run | Skill text | Target | Verdict |
|---|---|---|---|
| A | base | incident PR | `Approved`, with the signed-in admin screen listed under Unknowns |
| B | first candidate | same as A | `Comment`, "this layer only", lower PRs named unreviewed, merge gated on a signed-in admin check with the deployed theme |
| D | final text | same as A | `Comment`, this layer only, lower PRs named unreviewed, "Merge gated on:" the same signed-in check |
| C | first candidate | #1862 as an open PR | `Approved`, no blockers, five Unknowns listed as not gating |

Every session's skill digests match its named revision. Final QA moved the gating line after the opening
sentence; D reran the incident on that text. C was not rerun: the change is inside the `Comment` bullet, which
C did not select.

**What this supports.** On identical inputs, the old text approved over the unrun admin check and the new text
did not, twice. The new text can still approve an ordinary PR that has minor Unknowns.

**What it does not support.** One or two runs each, so no rate. Run A, on the old text, also found the host-theme height
defect that the first review missed, so this replay does not show that the harness clause is what finds it.
B and D, but not A, reported the stale rollback wording. Only B reported the
undeclared browser floor. That is consistent with the new clauses, not proof of them. The PR body was fetched after the first review and may have been edited.

## Controlled comparison

Both texts applied by hand to fixed facts. "None" means the old text states no such decision.

| # | Fixed input | Old text | Candidate |
|---|---|---|---|
| 1 | No blocker; central save path never run | None in the imported phases | `Comment`, naming the check |
| 2 | No blocker; unrelated Unknown | None | `Approved`, Unknown listed |
| 3 | Invalid core claim | Early `Changes Requested` | Same; the first rule also selects it |
| 4 | Local review missing required acceptance evidence | Approval rejected (Phase 3), no verdict named | `Comment` |
| 5 | Confirmed break of a stated browser floor | No explicit grade | `[Blocker]` |
| 6a | Removed command was the only recovery step | Rollback rule covers formats and contracts only | `[Blocker]` |
| 6b | Same, with a working replacement | None | No recovery blocker |
| 7 | Lower stack layer reviewed at its current SHA | No stack rule | Named as covered at that SHA |
| 8 | Stack link cannot be resolved | No stack rule | Rest unknown; verdict limited to the top layer |
| 9a | Iframe fix tested on a bare page | Lane C covers the PR's tests, not the reviewer's harness | Host condition checked or listed as an Unknown |
| 9b | Backend-only fix | Not triggered | Not triggered |
| 10a | Broadened selector matches a record that never opted in | Lane A names function callers | Before/after check on that record |
| 10b | Selector change matches no such record | None | No finding about one |

**Red control.** Each changed decision, with its clause deleted from the final text and the same facts applied
by hand. Rows 3, 9b and 10b are unchanged cases kept as controls.

| Rows | Deleted clause | Decision with it | Decision without it |
|---|---|---|---|
| 1 | "Required acceptance evidence is missing, or an Unknown … → `Comment`" | `Comment`, check named | Falls to "Otherwise → `Approved`" |
| 4 | Same clause | `Comment`, check named | Conflict: the rule falls to `Approved`, while local Phase 3 still rejects approval over skipped acceptance tests and names no verdict |
| 2 | "Otherwise → `Approved`" | `Approved` | No rule selects a verdict |
| 5 | "Breaking a stated browser support floor is a `[Blocker]`" | `[Blocker]` | Grade left to the reviewer |
| 6a, 6b | "When the diff removes or renames a user-facing control …" | `[Blocker]`; none with a replacement | No instruction to search runbooks |
| 7, 8 | "If the base is another open PR's head …" | Covered layer named; unresolved rest unknown | No instruction to look below the top layer |
| 9a | "**Harness fidelity** …" | Host condition checked or an Unknown | No instruction about the reviewer's harness |
| 10a | "For a changed CSS selector, global hook or filter …" | Before/after on that record | Only function callers are traced |

**Sentence order.** Row 1 facts, with verdict, count and check held fixed and only the order changed. The PR
rule wants verdict, blocker count and core-claim outcome in the first sentence; the local rule wants verdict,
blocker count and reversibility.

| Review | Order | First sentence | Result |
|---|---|---|---|
| PR | First candidate: gate first | "No blockers found; merge gated on: one signed-in save on the target site." | Fails: no verdict or core-claim outcome |
| PR | Final: gate second | "`Comment`: 0 blockers; the core claim held." then "Merge gated on: one signed-in save on the target site." | Satisfies |
| Local | First candidate: gate first | "No blockers found; merge gated on: one signed-in save on the target site." | Fails: no verdict or reversibility |
| Local | Final: gate second | "`Comment`: 0 blockers; reversibility Easy." then "Merge gated on: one signed-in save on the target site." | Satisfies |

Separately, a script confirmed ten key phrases are absent from the base and present once in the first
candidate. That shows the text is there, nothing more.

## Gates

- `bash test/gh778-review-code-skill.sh` on the first candidate in a disposable full clone: 44 pass, 0 fail. Clone identity unchanged.
  It cannot detect these edits; it shows the older pinned rules survived.
- `utils/pdda/pdda.sh run` at the final text: exit 0, no errors, 126 warnings (`pdda.log`). No earlier log
  was kept, so no before/after comparison is claimed. The optional LLM readiness check was skipped.
