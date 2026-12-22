# GH-1949 red control on macOS

At 3670d35d6 with two smbfs mounts present, used an empty local directory in a disposable full clone. Real lsof 4.91, Python 3.13. No share was walked or changed by the operator. The harness used this bounded outer probe for each flag combination.

```python
import os, signal, subprocess
from pathlib import Path

for flags in ([], ["-S2"], ["-b"]):
    p = subprocess.Popen(["lsof", *flags, "-F", "pcn", "+D", str(Path("temp/idle").resolve())],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    try:
        out, err = p.communicate(timeout=32)
        print(p.returncode, len(out), err[:300])
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        try:
            p.wait(timeout=1)
        except subprocess.TimeoutExpired:
            print("unreaped")
```

Default and -S2 each exceeded 32 seconds and remained unreaped after SIGKILL plus one second. ps showed uninterruptible wait. An earlier eight-second cutoff also expired. With -b the probe took 0.02 seconds, exit 1, empty stdout and stderr reporting skipped stat and readlink on the target. It cannot prove idle. The stock subprocess.run POSIX timeout handler calls process.wait() without a deadline after kill. This confirms a real failure mechanism, without proving either share alone caused it or measuring an infinite delay.
