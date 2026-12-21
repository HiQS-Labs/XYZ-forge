# Daily planner goal continuity · GH-1459

Manual documentation check at the ledger entry point, with no live writes.

- Red control. The parent skill had no audit branch, confirmation file, pending-answer hold, claim-set comparison or standalone goal note. Checked absence there and presence in the candidate. The revised YAML identifies daily-planner.
- Offline discovery with stubbed issue listings selected the operator's issue, a peer's issue and the lower of two duplicate numbers. An empty successful listing allowed a fresh start. A simulated lookup failure reported failed coverage. The existing parser ignored an ordinary Overall goal comment as a claim.
- Walkthrough. An empty peer ledger still triggers audit. A prior confirmed, active RC1 goal carries its original date. A peer suggestion alone or a completed RC1 prompts the operator and holds publication. A changed issue or PR set blocks claim publication, while a reorder preserves membership. The goal note has separate permission and authorship checks.

The walkthrough checks instructions. It does not simulate model compliance or exercise GitHub writes.

## Approval and partial publication

Replayed the Round 1 offline probe in a disposable clone. A preview of issue 42 dispatched 43 after reassignment. A create attempt preceded a failed prior comment lookup and exit 3. These engine behaviors remain unchanged.

Manual red control against the first candidate and revised Step 4. The first candidate would run on approval of a fixed preview and implied no creation on comment failure. The revision explicitly withholds the command for fixed approval. A reorder alone remains eligible with live approval. For a failed comment after creation the revised path rediscovers and reports the issue before considering another attempt.

## Manual decision checks at Step 4

For each case, I read the instructions with the relevant clause omitted, then followed the intact instructions on the same inputs. These are manual controls, not automated agent runs.

| Input | Without the clause | Intact skill decision |
| --- | --- | --- |
| Same ledger, assignment changes from 42 to 43 during the final refresh | Without the return and renewal clause, the old approval could be reused | Stop before writing, repeat the audit and request fresh approval for 43 |
| Live recomputation approved, receipt succeeds with 43 after a preview of 42 | Without the comparison and reporting step, success hides the substitution | Report that 43 was claimed in place of 42 |
| Required read fails at refresh | Without the preflight hold and refresh check, the command could run with a known gap | Withhold publication until the read succeeds |
| Live membership changes allowed only with complete coverage | The previous revision did not distinguish this condition | Do not invoke the command because complete coverage cannot be guaranteed |
| Operator accepts possible coverage loss, ledger 14 and empty sets unchanged, write succeeds after open issues lookup fails | Previous receipt comparison omitted coverage and could report a clean match | Report the successful write and the open issues gap separately, even though no ID changed |

The last case replays the Round 2 in-memory probe. Open issues changed from ok to failed, the stub received empty claims and the engine returned 0. The instructions change how the assistant obtains consent and reports that result. They cannot prevent a concurrent change inside the engine.
