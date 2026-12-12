#!/usr/bin/env python3
"""GH-1727 manual-check builder (evidence, not a registered test; AGENTS.md GH-831).

Writes <clone>/test/zz-gh1727-manual.sh: a COPY of test/gh280-jog-marathon-adapter.sh with
(1) stub-preamble.sh inserted into its stub `gh`, and (2) cases.sh inserted before section G11.
The copy is deleted after the run; nothing is committed under test/.
Usage: build-overlay.py <clone>
"""
import pathlib
import sys

here = pathlib.Path(__file__).resolve().parent
clone = pathlib.Path(sys.argv[1]).resolve()
src = (clone / "test" / "gh280-jog-marathon-adapter.sh").read_text()
stub_anchor = "printf '%s\\n' \"$*\" >> \"${GH_STUB_LOG:?}\"\n"
case_anchor = "# G11: a recorded prepared_commit that cannot be checked refuses"
assert src.count(stub_anchor) == 1 and src.count(case_anchor) == 1, "anchors moved"
out = src.replace(stub_anchor, stub_anchor + (here / "stub-preamble.sh").read_text())
out = out.replace(case_anchor, (here / "cases.sh").read_text() + "\n" + case_anchor)
(clone / "test" / "zz-gh1727-manual.sh").write_text(out)
print(clone / "test" / "zz-gh1727-manual.sh")
