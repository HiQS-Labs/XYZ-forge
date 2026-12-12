#!/usr/bin/env python3
"""GH-1690 acceptance check (fail-closed). usage: check.py <pinned-base-commit> <candidate SKILL.md> [path-in-repo]

1. Extract the BASE file with `git show <ref>:<path>`; refuse empty output, a failed git call, or a
   missing forecast reminder line.
2. Audit every reviewed edit in strip_tags.EDITS: it must be a pure deletion (difflib shows only deletes,
   and deleted text is a tag, a tag-attached word, or connecting punctuation), except the listed
   substitutions (the three in-file anchors and the line 322 subject fix).
3. Replay the edits on the base and require the candidate body (everything before `## Provenance`) to be
   byte-identical to the result.
4. Line 318 is byte-identical to the base. Tag count outside TESTS-RESULTS paths is reported.
Exit 0 only if every step passes.
"""
import difflib
import re
import subprocess
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import strip_tags  # noqa: E402

PATH = "skills/2-daily/merge-cleanup/SKILL.md"
REMINDER = "When presenting the forecast for a batch of three or more PRs, remind the operator once"
TAG = re.compile(r"(?:#|GH-)\d{3,4}")
PATHPTR = re.compile(r"TESTS-RESULTS/[^\s|`]*")
TAG_WORDS = re.compile(r"(?:A\.[134]|D5|delivery 1|(?<= )per(?= )|(?<=#510 )class|(?<=GH-985 )pattern|(?<=GH-1576 )stands)")
HISTORY = "GH-1064 moved the record from caller prose into the script. "  # the one history sentence deleted (kept in the table)
# edits that are not pure deletions: (old substring) -> why
SUBST = {
    "#batch-issue-protocol-gh-944-gh-1064--script-owned-record-for-queues-of-two-or-more": "anchor",
    "#landing-without-unrelated-checkout-teardown-gh-1470": "anchor",
    "(#landing-without-unrelated-checkout-teardown-gh-1470)": "anchor",
    "GH-1470 also names": "the single permitted wording edit (parent decision, line 322: subject added, no rule change)",
}


def die(msg):
    print("FAIL", msg)
    sys.exit(1)


def main(ref, cand_path, path=PATH):
    r = subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        die(f"cannot extract base {ref}:{path} (rc={r.returncode})")
    base = r.stdout.split("\n")
    if len(base) < 700 or REMINDER not in base[317]:
        die("base extraction does not look like merge-cleanup SKILL.md (forecast reminder not on line 318)")
    cand = open(cand_path, encoding="utf-8").read().split("\n")
    if "## Provenance" not in cand:
        die("candidate has no ## Provenance section")
    body = cand[: cand.index("## Provenance")]
    while body and body[-1] == "":
        body.pop()
    while base and base[-1] == "":
        base.pop()

    # 2. audit each edit
    bad = 0
    for ln, old, new, *n in strip_tags.EDITS:
        if old in SUBST:
            continue
        sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag in ("insert", "replace"):
                bad += 1
                print(f"FAIL audit L{ln}: not a pure deletion: {old!r} -> {new!r}")
            elif tag == "delete":
                left = old[i1:i2].replace(HISTORY, "")
                left = TAG.sub("", TAG_WORDS.sub("", left))
                left = re.sub(r"[ ,()\[\]:;—+/.]", "", left)
                if left:
                    bad += 1
                    print(f"FAIL audit L{ln}: deleted non-tag text {old[i1:i2]!r}")
    if bad:
        die(f"{bad} edit audit failures")

    # 3. replay
    lines = list(base)
    for ln, old, new, *n in strip_tags.EDITS:
        if lines[ln - 1].count(old) != (n[0] if n else 1):
            die(f"replay: L{ln} {old!r} does not match the base")
        lines[ln - 1] = lines[ln - 1].replace(old, new)
    if lines != body:
        for i, (x, y) in enumerate(zip(lines, body), 1):
            if x != y:
                print(f"FAIL replay mismatch L{i}\n  expected: {x[:220]}\n  candidate: {y[:220]}")
                break
        die(f"candidate body differs from base + reviewed edits (lines {len(lines)} vs {len(body)})")

    # 4. line 318 and counts
    if base[317] != body[317] or REMINDER not in body[317]:
        die("forecast reminder line 318 changed")
    tags = lambda ls: sum(len(TAG.findall(PATHPTR.sub("", s))) for s in ls)
    print(f"edits_audited={len(strip_tags.EDITS)} replay=identical line318=identical "
          f"tags_before={tags(base)} tags_after={tags(body)} regex_matches_after={sum(len(TAG.findall(s)) for s in body)}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
