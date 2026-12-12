# GH-1845 local grouped candidate

Operator authorized local on-disk merge sequence, minimal checks between merges, full CI at the end and then origin publication. Integration base 81667da66747a830a2cecae231a21dc67c9ca61d. Local fold complete; publication, final independent candidate review and full qualification pending at this checkpoint. No sampled PR head was amended or pushed.

| PR | Pinned head | Local merge commit | Focused checks |
|---|---|---|---|
| #1844 | `f17ffb9dc8ca87ad4f37c599f51b84c15f6d3291` | `85bf46a47b96de5d997083ac561d8a57bc9fc41f` | releases check exit 0; empty unmerged index; changed Python AST parsed |
| #1796 | `cdb0373eb889a1378b0b90a1e8e0591ffa13ee72` | `4ad9ac06a5f43379b2cc21c07597f2b45154eb2b` | releases check exit 0; empty unmerged index; changed Python AST parsed |
| #1798 | `8ee520d9847d5eca23851fff11b5cea8dc1d53af` | `e3decc37a89500d17327e43528fb6313883bb5c5` | releases check exit 0; empty unmerged index; changed Python AST parsed |
| #1800 | `ef3220f2d5f4e2731445cbcdc8ab379496580acb` | `4daec50a60118cae025c8ebf509232789bc09605` | releases check exit 0; empty unmerged index; changed Python AST parsed |
| #1814 | `2cca479753d1ccf8ee89a98a10689ba079ca4574` | `a1d4d0111b9b3c1f0d61d3e28b9996e2098f48e5` | releases check exit 0; empty unmerged index; changed Python AST parsed |
| #1830 | `ebe85746ca7d9c15e6ae1d9c0f48bf5e2007ab50` | `1729e5dd68d6be2d315b75688a81e222bd2ac42e` | releases check exit 0; empty unmerged index; changed Python AST parsed |
| #1839 | `4165e8e80947e72cee0e91549c5b6bb587c9bbde` | `4ecfc818f1cac0198287a2aedc1d95e858b0cbe3` | releases check exit 0; empty unmerged index; changed Python AST parsed |

All seven merge commits have exact parents (previous candidate, pinned PR head). Six subsequent ledger conflicts were repaired via the existing classifier, canonical writer and resolver, one primary-owned ponytail repair reservation each, no reset or SQL union. Every intermediate `releases check` passed, the unmerged index was empty and changed Python source parsed. No full suite ran between merges.

#1800's LESSONS conflict was staged before B1. `pr-1800-lessons-proof.json` records exact common base and blob digests proving both sides were prefix-additive, existing history remained intact, and the incoming addition was retained in full. No arbitrary whole-side choice.

`ledger-row-readback.json` positively verifies one expected row for each admitted task. Individual and final code remains subject to final combined-candidate review, including #1830's gate_receipt/rtl changes, then full CI in an independent disposable clone. This artifact adds no registered test or gate. Final publication must recheck live base and every member head after full CI, never assume the lease protects the member pins. Governance requires confirmed MERGED metadata and follows in clean per-member local commits, one metadata push; full-candidate and metadata-tip evidence are distinct. Held #1783/#1802/#1809/#1824/#1829 remain excluded. Batch issue #1847, sequence #1845.
