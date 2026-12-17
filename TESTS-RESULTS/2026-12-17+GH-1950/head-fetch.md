# GH-1950 · Missing PR head in a disposable checkout

The post-review edit at 1a66dda2a adds an object lookup before patch comparison and full-tree replay. The earlier six-case walkthrough used available objects. This supplemental check exercises fetching separately.

1. In a disposable Forge clone at c123d0071 with canonical origin, set expected to the published #1951 head 81c2142ded0406df2f6433fda859968b691a5105. With lazy fetch disabled, git cat-file -e on the expected commit failed. The old instructions had no recovery step.
2. Ran `git fetch --no-tags origin refs/pull/1951/head` and `git rev-parse --verify 'FETCH_HEAD^{commit}'`. The result exactly matched the expected OID. The same equality check with the clone's original HEAD as a deliberately incorrect pin rejected the mismatch. A later fetch changed FETCH_HEAD while the pinned commit still resolved. Failed retrieval or disagreement leaves the start UNKNOWN.
3. Verified the reporting repository's pull refs for 1607 and 1622 matched the recorded head OIDs with git ls-remote. No edits to that repository. This used an open PR for the missing-object fetch and merged PRs for remote ref checks.
4. At 1a66dda2a ran bash test/path-integrity.sh (3 passed) and bash test/gh778-review-code-skill.sh (44 passed). HEAD, bare state, remotes and local email remained stable around the fetch exercise and around the tests.

The earlier patch in diff.md records the independently reviewed revision. The missing-head amendment was reviewed by the producer after the hosted review. The smoke record now distinguishes the classifier trace from the corrected standalone route.
