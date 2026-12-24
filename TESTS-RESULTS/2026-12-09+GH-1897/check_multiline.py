"""GH-1897 hold fix: rendering a multi-line entry must never add, end or hide an entry.

Usage: PYTHONPATH=<utils/py under test> python3 check_multiline.py [cases]
Exit 1 when any named case, or any random entry the parser reads as one entry, changes structure
or reads back a marker other than the stored one (entries with a marker in a title or link excluded).
"""
import random
import sys
import tempfile
import time

import releases_app as a

HEAD, NEXT, STORED = "## Ledger\n\n### In progress\n\n", "\n- **GH-2 · next** 🚧 x\n", "✅"


def parse(raw):
    with tempfile.NamedTemporaryFile("w+", encoding="utf-8", newline="") as f:
        f.write(HEAD + raw + NEXT)
        f.flush()
        return a.parse_roadmap_ledger(f.name)


def shape(entries):
    return [(e["gh_number"], e["title"], e["section"], e["doc_path"]) for e in entries]


bad = 0
for tail in ("- 🆕 **GH-123** detail", "- 🆕[GH-123](PROJECT/X.md)", "🆕## other", "🆕### other", "#🆕## other",
             "##🆕 other", "-🆕 **GH-123** 🚧 d", "🆕- **GH-123** d", "  - 🆕 **GH-123** d", "  detail 🆕 ok",
             "see [x](<PROJECT/a)🆕.md>) 🆕 end", "see [x]( <PROJECT/a)🆕.md> ) 🆕 end"):
    raw = "- **GH-1 · first** 🆕 text\n" + tail
    shown = a._roadmap_with_marker(raw, STORED)
    before, after = parse(raw), parse(shown)
    ok = shape(before) == shape(after) and ("<" in tail or after[0]["status_marker"] == STORED)
    ok = ok and ("<" not in tail or "<PROJECT/a)🆕.md>" in shown)
    bad += not ok
    print("%-4s %-36r -> %r" % ("ok" if ok else "FAIL", tail, shown.split("\n", 1)[1]))

rng = random.Random(1897)
bits = ["🆕", "🚧", "✅", "⏸️", " ", "  ", "-", "- ", "**", "#", "##", "### ", "GH-9", "word", "\t", "\n", "\n", "\r\n", "\\", "[ ] "]
ran = failed = 0
for _ in range(int(sys.argv[1]) if len(sys.argv) > 1 else 20000):
    raw = "- **GH-1 · first** " + "".join(rng.choice(bits) for _ in range(rng.randint(3, 14)))
    before = parse(raw)
    if len(before) != 2 or any(e["section"] != "In progress" for e in before):
        continue  # not one legal entry
    ran += 1
    after = parse(a._roadmap_with_marker(raw, STORED))
    if shape(before) != shape(after) or after[0]["status_marker"] != STORED:
        failed += 1
        if failed <= 3:
            print("FAIL random %r" % raw)
print("random: %d entries, %d failed" % (ran, failed))
for n in (1000, 4000):
    t = time.time()
    a._roadmap_with_marker("- **GH-1** 🆕 " + "[" * n, STORED)
    print("%d unmatched '[': %.2fs" % (n, time.time() - t))
sys.exit(1 if bad or failed else 0)
