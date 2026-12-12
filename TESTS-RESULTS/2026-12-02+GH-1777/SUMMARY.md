# GH-1777 manual instruction verification

Base 656c307588d28b1ab62498511bf9303b50b575b0. This is author verification, not independent QA or a live factory qualification. `checks.json` records observed byte/discovery facts and pre-change red controls. Default Python lacks tomllib, so discovery inspection checked only the two relevant top-level config keys with anchored matching; both absent. No config/global instruction content is retained.

## Main and adjacent instruction walkthrough

Read ROUTER startup steps 1-5, then AGENTS Semi-autonomous work, then linked principles/skill/policy. These are concrete textual routing observations, not executed factory runs.

| Input | Observed instruction route and outcome |
|---|---|
| Authorized Forge run: routine reversible implementation defect, one previous repair, two tool attempts available | Semi-autonomous bullet 2 permits repair without re-asking; use owner's reservation, keep prior count. R8 link supplies ladder; one remaining owner repair plus workhorse cannot exceed three total rounds. PASS. |
| Resume in a new conversation after three failed rounds | Bullet 2 denies new budget via session/ID; bullet 4 files/updates blocker and preserves history. No fresh attempt granted. PASS. |
| Two-fire lane exhausted but only one R2 round spent | Either exhausted limit stops next attempt; lane cap is not replaced by the three-round ceiling. PASS. |
| Repair risks overwriting a ledger row whose owner is uncertain, while another queue item appears ready | Bullet 3 stops affected writes/retries before ladder, permits read-only evidence and escalation. Bullet 4 permits other work only if authorization, dependencies and locks establish independence; apparent readiness alone is insufficient. PASS. |
| LTVera host vendors XYZ, ordinary task is authorized to use host CI and land | Opening scope paragraph says vendoring does not adopt Forge policy; host authorization/gates/ledger/delivery remain authoritative. R9 bullet requires a live-repo Flywheel run under that policy, so ordinary host work is not halted at PR creation. PASS. |
| Host explicitly selects live-repo Flywheel under #1328 R9/#1768 | Final bullet ends that selected run at viable PR + terminal handoff, overriding older skill landing prose. It prohibits landing/merge sequencing/post-handback refresh, while separate receivers retain host rules. PASS. |
| Controlled disposable landing test or separately authorized landing receiver | Explicit carve-out retains their own rules; terminal Flywheel handoff is not a general merge ban. PASS. |
| Agent repairs deployed implementation during a qualification window | Bullet 5 reports agent-assisted and preserves candidate/window resets and failed attempts; no unattended credit or acceptance redefinition. PASS. |

## Vendor path (read-only, no host mutation)

`relay-automation/xyz-vendor.sh` VENDOR_DIRS/materialize_vendor copies named harness directories, not root AGENTS.md. Ledger mode uses its explicit LEDGER_MANIFEST. `utils/pdda/pdda-install.sh` uses a separate create-only target scaffold. `utils/pdda/templates/AGENTS.target.md` Installed governance preserves target startup documents and policies. None changed here. This verifies instruction scope/distribution, not a new vendor installation or LTVera runtime behavior.

## Compression obligations preserved

- Startup principles and large-refactor required reading retain their targets; the new block retains the #1328 link without the removed heading.
- Lead/bet/blast-radius/list/proof/triviality wording is shortened with the same duties.
- Reversibility keeps one-day threshold, rollback requirement and explicit one-way confirmation.
- Red-control examples are shortened; witnessed failure, existing-suite/manual route and GH-377/GH-379 remain.
- GH-527 retains copy-before-experiment, recovery-not-permission and its guard path; Danger commands remain byte-identical.
- GH-564 retains disposable-full-clone requirement and shared-state risk; identity comparisons, path containment, same-width comparison and failure semantics are unchanged.
- GH-195 retains invocation-variant coverage, timestamp-correlated write tracing and evidence link.
- Branch rename retains replacement PR and pointer-comment consequence.
- Promotion section is byte-identical. No frozen twin, runtime, test or skill was edited.

## Instruction budget

Default effective cap 32,768 bytes; neither project_doc_max_bytes nor fallback names configured. No global AGENTS/override or root override exists on the observed host; at repository-root CWD only root AGENTS is selected: 28,003 bytes, 4,765 headroom. A 4,096-byte populated global plus a two-byte join yields 32,101 (<32,768). This is a stated example, not a claim about every user's global/nested configuration. Fallback names are alternatives per directory, not additional files to sum. Official discovery reference: https://learn.chatgpt.com/docs/agent-configuration/agents-md.

Edit verdict: startup clarity helped in the above textual walkthrough; runtime productivity/reliability has no observed effect because no factory run was conducted. NO_ENTRY for a general runtime lesson.

## Final QA round 2 correction

The compression had attached rollback to the one-day threshold. Restored the unconditional All Costly changes requirement. Adjacent walkthrough: a small event-shape edit is Costly by the existing shared-surface rule even if undo is quick; it now explicitly requires a rollback path. This was a real wording regression, corrected before publication.

## Post-approval integration

Development advanced to 79fa052a1 with #1768 implementation after the original final QA approved. Merged that base, preserving both owned ledger rows and all receipts through releases-merge-resolve.sh. Removed only the now-stale pending-policy clause; host scope and all operating rules unchanged. Fresh integration-delta QA follows, separate from the completed three-round original QA; no unresolved finding budget was reset. Current host/selected-Flywheel walkthroughs remain valid against the aligned skill.
