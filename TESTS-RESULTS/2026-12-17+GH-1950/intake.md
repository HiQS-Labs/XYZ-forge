# GH-1950 · Standalone intake correction

The first walkthrough at f3d82e704 exercised the classifier but missed the contradiction in its caller. At that revision, reading Phase 0 from line 90 rules out the sole parent for standalone PR 1607 before reaching the classifier. The cited first-round review correctly rejected this result.

At c123d0071 select PR 1607 alone from merge-cleanup Step 7. Lines 90–91 now send it directly to the rule at line 122. The recorded count is two. There is no ordered rebase match, the unique update covers the exact parent to tip, the caller policy explicitly permits squash, and the clean replay matches despite the moved base. Use that parent for the review and report it at line 167. As a batch member the same input now follows the same route. Replace the update with a rebase spanning two commits and remove its pin. The ordered match stops at UNKNOWN at line 138. If there is no ordered match the earlier before OID fails line 148. Neither path can use just the final patch.

In the disposable clone at c123d0071, bash test/path-integrity.sh passed 3/3 and bash test/gh778-review-code-skill.sh passed 44/44 again. The four clone identity values were unchanged.
