#!/usr/bin/env python3
"""GH-1690 recipe: strip provenance tags from merge-cleanup SKILL.md (scratch tool, not committed).

usage: python3 strip_tags.py <orig SKILL.md> <out SKILL.md> <provenance-md-out>  (manual-check tooling, GH-1690; not a test)
Every edit is (original line number, exact old substring, new substring) and must match once.
"""
import re
import sys

EDITS = [
    (22, " (GH-944, GH-1064, GH-1383).**", ".**"),
    (48, " (GH-1662)", ""),
    (50, ", GH-1576)", ")"),
    (52, "(GH-1576 stands: without the flag", "(without the flag"),
    (52, "GH-1656 local-merge rung", "local-merge rung"),
    (52, "(#landing-without-unrelated-checkout-teardown-gh-1470)", "(#landing-without-unrelated-checkout-teardown)"),
    (93, " (GH-1159)", ""),
    (98, " (GH-1383)", ""),
    (99, " (GH-1475)", ""),
    (105, " (#1131)", ""),
    (127, " (GH-1470)", ""),
    (139, " (GH-1059)", ""),
    (242, " (GH-1662)", ""),
    (242, "where GH-970 task clones", "where task clones"),
    (242, " (GH-722)", ""),
    (242, " (GH-534 A.1)", ""),
    (249, "GH-534 A.4, ", ""),
    (250, " (GH-1597)", ""),
    (256, " (GH-1226)", ""),
    (259, " (GH-534 A.3)", ""),
    (264, " (GH-728):", ":"),
    (273, " (GH-623):", ":"),
    (274, " (GH-1662):", ":"),
    (275, " (GH-623)", ""),
    (277, " (GH-1226)", ""),
    (287, " (GH-1226)", ""),
    (290, " (GH-1606)", ""),
    (290, " (GH-1627)", ""),
    (291, " (GH-1475)", ""),
    (300, " (GH-1158)", ""),
    (310, "the GH-1066 candidate", "the candidate"),
    (314, " (GH-1452, GH-1470)", ""),
    (322, "GH-1470 also names", "the forecast also names"),
    (325, "The GH-1158 decision", "The decision"),
    (327, " (GH-1470)", ""),
    (392, ", GH-736)", ")"),
    (392, ", GH-623)", ")"),
    (392, " (#444)", ""),
    (395, " (GH-1656)", ""),
    (395, "the GH-736 poll", "the poll"),
    (396, " (GH-789)", ""),
    (397, " (GH-789)", ""),
    (398, " (GH-789)", ""),
    (400, " + GH-623)", ")"),
    (400, " (GH-1064)", ""),
    (401, " (GH-623)", ""),
    (402, " (#510 class)", ""),
    (402, " (GH-852)", "", 2),
    (402, " (GH-851)", ""),
    (405, " (GH-1127, #1131)", ""),
    (406, ", #854 D5:", ":"),
    (422, " (GH-623)", ""),
    (434, " (GH-1452/GH-1470)", ""),
    (454, " — GH-1064)", ")"),
    (455, " (GH-1127)", ""),
    (460, "(GH-1475: a successful", "(a successful"),
    (465, " (GH-985 pattern)", ""),
    (501, " (GH-1383)", ""),
    (507, " (GH-1475)", ""),
    (519, " (GH-1475)", ""),
    (522, ", GH-1606)", ")"),
    (529, " (GH-944, GH-1064)", ""),
    (531, "GH-1064 moved the record from caller prose into the script. ", ""),
    (533, " (GH-831)", ""),
    (534, "(GH-1383) ", ""),
    (566, " (GH-1127, #1131)", ""),
    (569, " (GH-1383)", ""),
    (584, " (GH-1066)", ""),
    (586, ", GH-564,", ","),
    (587, " per GH-1127", ""),
    (687, "start-task's GH-970 location", "start-task's location"),
    (687, " (GH-1193)", ""),
    (688, " (GH-722)", ""),
    (700, " (GH-1493)", ""),
    (741, " (GH-623)", ""),
    (744, " (GH-1066)", ""),
    (747, "(GH-1066 checklist,", "(checklist,"),
    (763, " (GH-1108, delivery 1)", ""),
    (766, " (GH-1470)", ""),
    # in-file anchor to the retagged Batch issue protocol heading
    (444, "#batch-issue-protocol-gh-944-gh-1064--script-owned-record-for-queues-of-two-or-more",
          "#batch-issue-protocol--script-owned-record-for-queues-of-two-or-more"),
    (413, "#landing-without-unrelated-checkout-teardown-gh-1470", "#landing-without-unrelated-checkout-teardown"),
]

SUBREF = [  # sub-references that were attached to a tag in the prose
    ("Phase 1:", "GH-534", "GH-534 (A.1)"),
    ("Phase 2:", "GH-534", "GH-534 (A.4)"),
    ("Phase 3:", "GH-534", "GH-534 (A.3)"),
    ("Phase 5: Safe Execution", "#854", "#854 (D5)"),
    ("Jog post-merge", "GH-1108", "GH-1108 (delivery 1)"),
]
TAG = re.compile(r"(?:#|GH-)\d{3,4}")
PATH_PTR = re.compile(r"TESTS-RESULTS/[^\s|`]*")


def main(src, out, prov_out):
    lines = open(src, encoding="utf-8").read().split("\n")
    orig = list(lines)
    for ln, old, new, *n in EDITS:
        s = lines[ln - 1]
        if s.count(old) != (n[0] if n else 1):
            sys.exit(f"line {ln}: {old!r} matches {s.count(old)} times")
        lines[ln - 1] = s.replace(old, new)
    # section path (## > ### > ####) per line, from the EDITED file so headings are tag-free
    path_at = {}
    stack = {}
    in_fence = False
    order = []
    for i, s_ in enumerate(lines, 1):
        if s_.startswith("```"):
            in_fence = not in_fence
        m = re.match(r"^(#{2,6}) (.*)$", s_)
        if m and not in_fence:
            lvl = len(m.group(1))
            stack = {k: v for k, v in stack.items() if k < lvl}
            stack[lvl] = re.sub(r"\s+", " ", m.group(2)).strip()
        key = (stack.get(2) or "(preamble)") if in_fence else (stack[max(stack)] if stack else "(preamble)")
        path_at[i] = key
        if key not in order:
            order.append(key)
    rows = {}

    def add(i, t):
        rows.setdefault(path_at[i], {})
        n = int(re.sub(r"\D", "", t))
        prev = rows[path_at[i]].get(n)
        if prev is None or t.startswith("GH-"):
            rows[path_at[i]][n] = t if t.startswith("GH-") else "#" + str(n)

    for i, (a, b) in enumerate(zip(orig, lines), 1):
        ta = TAG.findall(PATH_PTR.sub("", a))
        tb = TAG.findall(PATH_PTR.sub("", b))
        for t in tb:
            ta.remove(t)
        for t in ta + tb:                       # removed tags AND kept tags
            add(i, t)
        for p_ in PATH_PTR.findall(a):          # evidence paths in the capability table
            for t in re.findall(r"GH-\d{3,4}", p_):
                add(i, t)
    open(out, "w", encoding="utf-8").write("\n".join(lines))
    out_rows = []
    for key in order:
        if key in rows:
            cell = ", ".join(rows[key][n] for n in sorted(rows[key]))
            for (pre, old_c, new_c) in SUBREF:
                if key.startswith(pre):
                    cell = re.sub(rf"(?<![\w-]){re.escape(old_c)}(?![\w(])", new_c, cell, count=1)
            if key.startswith("Batch issue protocol"):
                cell = cell.replace("GH-1064", "GH-1064 (moved the record from caller prose into the script)", 1)
            out_rows.append((key.replace("|", "\\|"), cell))
    body = ["## Provenance", "",
            "Issue tags were moved out of the headings and rule text above (GH-1690); this table maps each section to the issues behind it. "
            "A tag inside a code block is listed under its enclosing `##` section. Two tags stay inline because an unchanged script message "
            "or template quotes them: the merge-group heading and the batch-record template comment.",
            "", "| Section | Issues |", "|---|---|"]
    body += [f"| {h} | {t} |" for h, t in out_rows]
    open(prov_out, "w", encoding="utf-8").write("\n".join(body) + "\n")
    print(f"edits={len(EDITS)} rows={len(out_rows)}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
