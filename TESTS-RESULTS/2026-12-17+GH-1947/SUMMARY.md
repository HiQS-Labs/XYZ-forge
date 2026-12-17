# GH-1947 · Sharpen and Sanity Check

Compared `0b9e90d2e` and `105e6d806`. These are source checks and manual decision traces. No claim of app discovery, automated skill activation, or external advice.

## Description and links

Read both descriptions with Ruby YAML.load_file, count characters with size and words with split.size. Fail above 1024 characters or 150 words. The original Sanity Check failed with 1035 characters and 167 words. The edited descriptions passed.

- Sanity Check reached 832 characters and 125 words. Its nine phrases from GH-1861 (triggers-current.txt) and the three Prune phrases all match the parsed string.
- Sharpen reached 420 characters and 55 words. All four explicit frontmatter examples remain.
- Resolved both relative links between these skills plus the link to consult from Sanity Check. All three targets exist.

## Manual decision traces

- **Output precedence.** On the original 22-item input in GH-1945, "before any handback" plus Reframe's "only this" allowed five lines without dispositions. The requested verdict now owns the output. A confused "what is all this for?" still calls for Reframe, as does a status handback. Credible ongoing harm still bypasses that path. Asking for a list that cannot be found still requires locating it or asking the operator.
- **Composition.** Ask to sharpen, then prune, a plan with required restore test R, unread report D and launch L. A worker calls both R and D obsolete. Previously Sharpen could propose dropping both and leave Prune only L. Now R stays safety/Critical before L, even with stale contrary advice. D needs proof that no decision reads it before ceremony/Cut. L is progress. Changing L's timing keeps its ID. Adding a distinct step A yields four assignments including D. A trim-only request starts no research. A standalone refresh runs no Prune.
- **Nested lists.** Section "Launch" has children X and X. The second X adds its own approval beyond a child with no ID. Counting every line would include a heading. Counting leaves would lose approval. Keep both qualified X entries and P1, three assignments.
- **Substitutions.** A proposed CI check replacing mandatory two-person approval lacks equivalent protection. Retain approval as safety and mark the swap Debatable. With explicit consult this goes to advisors alongside any proposed cuts. A claim of equivalence without evidence leaves it Debatable. A proven equivalent implementation can be Simplify without expanding the panel. The old wording already required equivalent protection but left competing report formats. Keep one verdict with disagreements. A request with only keepers skips the call.

## Independent combined exercise

Fable 5.2 read both skills at `105e6d806` and applied “/sharpen this plan with zero workers, then /sanity-check prune the result” to the 22-item input in [GH-1945](../2026-12-16+GH-1945/SUMMARY.md) before reading its recorded answer. The supplied list was the only evidence. No external workers or consult. The response kept the protection and proof needed for a safe settings release.

| Disposition | Count | IDs and basis |
|---|---:|---|
| Critical | 4 | A1 fixes lost edits, A2 and A3 enforce access and release controls, A4 demonstrates the original failure. |
| Keep | 9 | A14–A20, P1, P2 retain agreed interface behavior. |
| Simplify | 2 | A8 uses a literal count and A9 one parameterized fixture. |
| Debatable | 2 | A5 depends on the first fix actually covering the paths. A11 needs a reproduced keyboard issue. |
| Defer | 2 | A12 and A13 depend on the new API and template. |
| Cut | 3 | A6 and A7 repeat a review or add an unread report. A10 has no threshold or identified slowdown driving a decision. |

Coverage 22/22. The revised sequence starts with A4, fixes A1 with A2 in force, checks the paths and interface, then requires A3 before release. The delta preserved proposed cuts for the audit and added no work. The producer agrees that A5 must wait for verified coverage, even though the earlier illustrative walkthrough assumed a successful future fix. A10 would need reconsideration if someone identified a real performance decision.

Final wording check after review: listing “A3 requires approval before release” in the result keeps all 22 decisions. A separate “may I release?” still triggers Reframe. Naming a gate grants no authority to execute it.
