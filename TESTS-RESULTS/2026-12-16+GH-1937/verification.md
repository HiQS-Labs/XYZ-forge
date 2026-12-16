# GH-1937 verification, 2026-12-16

Candidate `c08ce7e566fd9f6dd4238157ace6d4521aa5d38b`, base `a57b46b8f8413f7324b685c0a2707c74c5139e14`.

## Replay sessions (smoke: B is the main path, C the adjacent one)

Three fresh `claude-fable-5-2` sessions with the same prompt apart from skill path and target. Intake came from
a frozen packet; GitHub access and posting were off. The prompt said there was no expected verdict. A and B
used the same packet file and clones with the same head and base. Full reports concern a private repository
and stay in the operator's private evidence folder; their digests are in `provenance.jsonl`.

| Run | Skill text | Target | Verdict |
|---|---|---|---|
| A | base | incident PR | `Approved`, with the signed-in admin screen listed under Unknowns |
| B | candidate | same as A | `Comment`, "this layer only", lower PRs named unreviewed, merge gated on a signed-in admin check with the deployed theme |
| C | candidate | #1862 as an open PR | `Approved`, no blockers, five Unknowns listed as not gating |

Every session's skill digests match its named revision.

**What this supports.** On identical inputs, the old text approved over the unrun admin check and the new text
did not. The new text can still approve an ordinary PR that has minor Unknowns.

**What it does not support.** One run each, so no rate. Run A, on the old text, also found the host-theme height
defect that the first review missed, so this replay does not show that the harness clause is what finds it.
Only run B reported the stale rollback wording and the undeclared browser floor; one run cannot attribute
that to the new clauses. The PR body was fetched after the first review and may have been edited.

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

**Red control.** For ten key phrases covering all five edits, a script counted occurrences in the base text (0),
in the candidate (1) and after deleting the phrase (0). Both files were non-empty. Removing a clause removes
its decision.

## Gates

- `bash test/gh778-review-code-skill.sh` in a disposable full clone: 44 pass, 0 fail. Clone identity unchanged.
  It cannot detect these edits; it shows the older pinned rules survived.
- `utils/pdda/pdda.sh run`: no errors, 129 warnings, the same count as before the skill edits.
