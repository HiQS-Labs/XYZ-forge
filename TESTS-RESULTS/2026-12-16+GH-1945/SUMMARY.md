# GH-1945 · Prune walkthrough

Manual instruction checks from the Skills Index. Inputs are illustrative. No live advisor invocation, execution of the listed tasks or deployment is claimed here.

## Before and after

On fbb24f7ee, `grep -i prune skills/1-hourly/sanity-check/SKILL.md`, `grep -i sanity-check skills/1-hourly/sharpen/SKILL.md` and `grep -i 'sanity-check.*prune' ARCHITECTURE.md` each found no entry. At aa763806a all three resolve. Ruby YAML.safe_load found the expected names, triggers and nonempty bodies. Python pathlib resolved both directions plus sanity-check → consult. These checks show discoverability in source, not judgment quality.

## Input · /sanity-check prune the recommendations above

```text
Goal: ship a settings screen without losing edits or dropping mandatory controls. Prune these 22 recommendations.
A1 fix the lost-save race
A2 enforce the required permission check
A3 run the required release gate
A4 verify the failure on the previous implementation
A5 add another write handler duplicating A1 after the first is fixed
A6 rewrite a signed-off review verbatim for the same audience
A7 write a second report with no reader
A8 build a CSS parser to enforce a single literal limit a string count can enforce
A9 check three save paths in three separate fixtures when one parameterized fixture exercises the same paths
A10 repeat an export timing trial with no identified slowdown or decision threshold
A11 move the drawer script to address an unconfirmed keyboard problem
A12 move the component only after the shared API lands
A13 extract a second consumer after its agreed template is available
A14 retain an accessible status message
A15 keep the agreed inline help
A16 keep the approved mobile spacing
A17 preserve the established focus indicator
A18 retain a useful retry hint
A19 preserve the empty state
A20 retain a short example
[no ID] keep the agreed label
[no ID] keep the approved icon
```

## Observed manual result

**Critical** — A1 (progress) prevents a stale save from losing edits. A2 and A3 (safety) prevent unauthorized writes and release without the required check. Goal is a safe settings release. Can we reproduce the original loss and verify the fix?

3 Critical · 10 Keep · 2 Simplify · 2 Debatable · 2 Defer · 3 Cut

- **Debatable** — A10 and A11 (proof). Establish a timing threshold and reproduce the keyboard failure respectively before buying more work.
- **Simplify** — A8 (progress) use the equivalent literal count. A9 (proof) exercise all three paths with one parameterized fixture.
- **Defer** — A12 and A13 (progress) wait for the shared API and template respectively.
- **Cut** — A5 (ceremony) duplicates the verified fix once it lands. A6 and A7 (ceremony) would repeat a signed-off review or produce an unread report.
- **Keep** — A4 (proof) shows the failure is real. A14, A15, A16, A17, A18, A19, A20, P1 and P2 (progress) preserve the agreed interface. The final two use source order.

**22/22.** Reproduce the loss, fix the save path with permissions intact, verify all three paths and the retained UI with the smaller checks, then run the required gate before release. No advisor was requested.

### Coverage control

Manual comparison using Python `collections.Counter` on source IDs in the input (assign P1 and P2 to the last two) and the six disposition groups above. The following was evaluated with the Cut group last.

```python
groups = ['A1 A2 A3', 'A4 A14 A15 A16 A17 A18 A19 A20 P1 P2',
          'A8 A9', 'A10 A11', 'A12 A13', 'A5 A6 A7']
out = ' '.join(groups).split()
for ids in [out[:-1] + ['A6'], out]:
    print(Counter(src)-Counter(ids), Counter(ids)-Counter(src), len(ids), Counter(src)==Counter(ids))
```

Red with unchanged length — missing A7, extra A6, 22 False. Original — nothing missing or extra, 22 True. A total alone would pass both. No runner added.

## Adjacent prompts and overlap checks

- Same input **with consult** — walk one packet for A10, A11 and A5–A7 only, with labels, the safe-release goal and open question, A1 ownership, the signed-off review and missing evidence. If an advisor claims A7 has a reader, check the distribution record. A confirmed absence supports Cut. With conflicting records keep the proposed work Debatable and identify the missing decision, even with a majority for removal. Do not waive A3. Disclose unavailable advisors and never claim independent advice for a local call.
- Explicitly prune two items both called X, a mandatory gate and a proposed duplicate without coverage evidence. X@1 is safety/Critical. X@2 is proof/Debatable pending comparison. If equivalent coverage is established and the copy has no decision value, only X@2 becomes ceremony/Cut. With no disputed items or cuts, skip consultation.
- No list → locate it or ask. Unclear goal → Reframe. Ongoing data loss → containment first. One failed check outside a plan → ladder. Ordinary ceremony audit → original five-part verdict. Fresh /sharpen research → the two-pass workflow without automatic pruning. Review-only deferrals write no issues.
