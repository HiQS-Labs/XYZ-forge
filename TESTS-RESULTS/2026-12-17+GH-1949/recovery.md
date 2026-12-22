# GH-1949 healthy-host verification, December 18

The two blocked probes from December 17 had exited by the time of this run. No pre-existing share was disconnected. This does not identify which mount caused the original stall.

## Disposable local folder

At 601bcef6ecac087be81f0b270103cefe16ea67ef, scanner and GH-534 fixture bytes match efc4db3cb. The disposable full clone had unchanged HEAD, bare state, remotes and local email across the run. Used macOS, Python 3.13.15 with the repository development requirements, system lsof and no binary override.

```bash
export TMPDIR=$(mktemp -d /private/tmp/gh1949-local.XXXXXXXX)
unset MERGE_CLEANUP_LSOF_BIN
PYTHONPATH=skills/2-daily/merge-cleanup/scripts python3 -B temp/pny-probe.py
python3 -B -m pytest -p no:cacheprovider -q test/gh534_phase_a_tests.py
```

The manual probe below used only the selected temporary folder. It required a real shell PID and exact root path. The three observations were verified idle (0.13 s), active with the shell PID (0.10 s), then idle again (0.10 s). All 46 tests passed in 26.21 s, including the previously failing idle and held-descriptor cases, unreadable-directory warning, and repeated timeout refusal. The stalled-host failures and the before/after unbounded wait control remain in smoke.md.

```python
from pathlib import Path
import tempfile,subprocess,os,time,scan_clones as scanner
assert tempfile.gettempdir()==os.environ['TMPDIR']
with tempfile.TemporaryDirectory(prefix='root-') as base:
 p=Path(base)
 for state in ['idle','shell','released']:
    if state=='shell':
        proc=subprocess.Popen(['/bin/sh','-c','echo ready; read answer'],cwd=p,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        assert proc.stdout.readline()==b'ready\n'
    try:
        t=time.monotonic()
        h=scanner.inspect_open_handles(p)
        print(state,round(time.monotonic()-t,2),h,flush=True)
        assert h['verified'] and h['active']==(state=='shell')
        if state=='shell':assert any(q['pid']==proc.pid and str(p) in q['paths'] for q in h['holders'])
    finally:
        if state=='shell':proc.communicate(b'finish\n',timeout=3)

```

## Supplemental SMB observation

With TMPDIR set to a new private folder on a responsive SMB share, the same manual probe also returned idle, active with the exact shell PID and root path, then idle. The default interpreter lacked pytest, so no cases ran on the first invocation. With the development environment active, the command above with `-k 'real_idle or held_descriptor or unreadable_subdirectory'` passed idle and held, but failed at the unreadable fixture's precondition (2 passed, 1 failed, 43 deselected). After chmod(0), raw lsof did not emit the required WARNING. The assertion at test/gh534_phase_a_tests.py:466 precedes the scanner call. The SMB run cannot establish warning handling. The same case passed on the disposable local filesystem. No assertion was changed or skipped to obtain the local pass.
