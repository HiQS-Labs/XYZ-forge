# Run ATE against a CLI outside Forge

A settings command promises to leave its input untouched in preview mode. How do you catch a write when the command still exits successfully? Have the target harness check the file. Forge supplies the arguments.

Run the blocks in one Bash session from the full Forge checkout with Python 3.10+ and Forge's development dependencies. The example writes only synthetic data in a new temporary directory. When adapting it, point the wrapper at your own CLI and keep a fresh fixture per case.

## Create the example CLI and its check

The CLI reads a settings file and prepares an update. For the demonstration, setting `DEMO_BUG=1` makes it write in preview when given two identical labels.

```bash
set -eu
tools="$PWD/utils/py"
work=$(mktemp -d)
cd "$work"
unset DEMO_BUG
export PYTHONHASHSEED=0  # keep grid ordering stable across separate Python processes
cat > settings.py <<'PY'
import argparse, json, os
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument("--mode", choices=["preview", "apply"], required=True)
p.add_argument("--format", choices=["v1", "v2"], required=True)
p.add_argument("--extra", action="store_true")
p.add_argument("labels", nargs="*")
args = p.parse_args()
path = Path("settings.json")
data = json.loads(path.read_bytes())
data.update(version=args.format, extra=args.extra, labels=args.labels)
duplicate = len(args.labels) == 2 and args.labels[0] == args.labels[1]
if args.mode == "apply" or (os.getenv("DEMO_BUG") == "1" and duplicate):
    path.write_text(json.dumps(data), encoding="utf-8")
PY

cat > check.py <<'PY'
import json, subprocess, sys
from pathlib import Path

args = sys.argv[1:]
flags = args[:args.index("--")] if "--" in args else args
labels = args[len(flags)+1:]
path = Path("settings.json")
before = b'{"enabled":true}\n'
path.write_bytes(before)
subprocess.run([sys.executable, "settings.py", *args], check=True)
after = path.read_bytes()
if flags[flags.index("--mode")+1] == "preview":
    if after != before:
        sys.exit("error: preview changed settings.json")
else:
    expected = dict(enabled=True, version=flags[flags.index("--format")+1],
                    extra="--extra" in flags, labels=labels)
    if json.loads(after) != expected:
        sys.exit("error: apply produced the wrong settings")
PY
```

## Cover pairs of options

The third flag is optional. ATE omits it for false. Look for a nonempty case list, complete coverage of all 12 pairs, and a passing run. Pair coverage alone says nothing about the bytes on disk.

```bash
cat > grid.json <<'JSON'
{
  "flags": {"--mode":["preview","apply"], "--format":["v1","v2"], "--extra":[true,false]},
  "command": "python3 check.py {flags}"
}
JSON
python3 "$tools/adaptive_ate.py" --mode generate --grid grid.json --seed 7 --json
python3 "$tools/adaptive_ate.py" --mode run --grid grid.json --seed 7 \
  --cwd "$work" --telemetry-out matrix.jsonl
```

## Find and replay the unexpected write

Keep the mode and format fixed. Only the labels after `--` vary. Start with an empty corpus in the new directory. With seed 0 the third case duplicates the label. The fuzz command should exit 1 because the wrapper detected the write. Capture that expected exit without ignoring other failures.

```bash
target='python3 check.py --mode preview --format v1 -- {mutant}'
rc=0
python3 "$tools/fuzz_engine.py" --mode fuzz --target "$target" --base sample \
  --cwd "$work" --seed 0 --iterations 3 --corpus corpus --env DEMO_BUG=1 \
  --telemetry-out fuzz.jsonl --json > report.json || rc=$?
test "$rc" = 1
id=$(python3 - <<'PY'
import json
from pathlib import Path
report = json.loads(Path("report.json").read_text())
case = next(c for c in report["counterexamples"] if c["mutant"] == ["sample", "sample"])
print(case["corpus_id"])
PY
)
python3 "$tools/fuzz_engine.py" --mode replay --target "$target" \
  --cwd "$work" --corpus corpus --id "$id"
```

Replay restores the recorded environment and compares the exit code, signal and stderr digest. A matching signature alone cannot prove the same write occurred. Check the exact argument list again with the defect on and off.

```bash
rc=0
DEMO_BUG=1 python3 check.py --mode preview --format v1 -- sample sample || rc=$?
test "$rc" = 1
grep -F '"labels": ["sample", "sample"]' settings.json
echo
python3 check.py --mode preview --format v1 -- sample sample
printf '{"enabled":true}\n' | cmp - settings.json
cat settings.json
cd - >/dev/null
```

The first call should report `error: preview changed settings.json` and show the two labels in the file. The second should succeed and leave only `{"enabled":true}`. Inspect the logs in `$work` before discarding that directory.
