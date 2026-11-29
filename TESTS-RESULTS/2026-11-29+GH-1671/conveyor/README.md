# Run D Conveyor verification

All three captures resolved at development `b257020386632a82638351bd5fa300d858219b08` in a separate full clone. Jog's contract parser and freshness refusal check accepted the three inputs. Swarm Preflight exited 0 with one unfixed probe for each issue. The [provenance records](provenance.jsonl) preserve the verdicts, ref, advisory unknowns, ledger read-back and red witness digests.

| Issue | Baseline control | Candidate verification for pickup |
|---|---|---|
| GH-1671 | The existing GH-1653 extended-wake probe paused the owner for 11 seconds. Both entrants entered, then the assertion failed at exit 1. [Transcript](1671-red.log) | Repeat at the candidate's acquisition boundary and check abandoned recovery. |
| GH-1673 | A fresh full checkpoint clone with an installed hook and local bare origin ran `checkpoint --push` with no attempt context. Exit 1 left the new snapshot committed locally and the remote branch absent. [Transcript](1673-red.log) | Show real hook admission with canonical reservation, accounting and retry controls. |
| GH-1665 | An in-memory call to `check_acceptance_fidelity` reproduced divergence on the issue input. A reasonless declaration diverged and a single-delimiter declaration matched. [Transcript](1665-red.log) | Run the existing fidelity suite with the repeated-delimiter case. |

GH-1671 and GH-1673 use prose expectations on GitHub, so the automated fidelity check reports `unknown/no-issue-section`. GH-1665 matched all three issue checkboxes. These receipts cover preparation and the baseline controls.
