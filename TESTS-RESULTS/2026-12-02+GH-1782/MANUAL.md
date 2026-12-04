# GH-1782 verification

## Executed scaffold smoke and red control

`python3 temp/manual-controls.py` compares actual new-relay output on base and candidate.
Both outputs were asserted nonempty. The base lacks the six new instructions; candidate emits them,
preserves ordinary full sweep, and declares the restricted review's sweep exception. This verifies
instruction delivery, not LLM obedience or a mechanical ban on fifth reviews.

Replay from repository root (save the following as `temp/manual-controls.py`):

```python
from pathlib import Path
import subprocess,json,hashlib,datetime
out=Path('TESTS-RESULTS/2026-12-02+GH-1782');out.mkdir(parents=True,exist_ok=True)
base='8ddb448cc5290fa182db0d0243cd14c5bea53673'
old=subprocess.check_output(['git','show',base+':relay-automation/new-relay.sh'],text=True)
Path('temp/base-new-relay.sh').write_text(old)
args=['--title','GH-1782 smoke','--reviewer','codex','--producer','host','--print']
before=subprocess.check_output(['bash','temp/base-new-relay.sh']+args,text=True)
after=subprocess.check_output(['bash','relay-automation/new-relay.sh']+args,text=True)
assert before.strip() and after.strip()
checks=[('restricted-fourth', 'one restricted fourth review'),('consumed-packet','consumed'),('pinned-candidate','pinning the candidate'),('serious-defect','serious newly noticed defect'),('unresolved-stop','unresolved fourth sets Escalated and stops'),('no-reset','No fifth review or reset')]
rows=[]
for name,needle in checks:
    red=needle in before; green=needle in after
    assert not red and green,(name,red,green)
    rows.append(f'{name}: base MISSING (red control); candidate PRESENT (green)')
assert '**Review the whole file, not just the diff**' in after
rows.append('ordinary review still requires whole-file sweep, with explicit allowance exception: PRESENT')
assert 'swept file: no' in after
rows.append('closure scope emits swept file: no: PRESENT')
(out/'scaffold-controls.txt').write_text('\n'.join(rows)+'\n')
(out/'scaffold-output.md').write_text(after)
sha=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
with (out/'provenance.jsonl').open('a') as f:
    f.write(json.dumps({'timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat(),'commit':sha,'base':base,'command':'python3 temp/manual-controls.py','result':'pass','kind':'manual scaffold controls; textual instruction checks, not runtime semantic enforcement','controls':len(rows),'artifacts':['scaffold-controls.txt','scaffold-output.md']})+'\n')
print('\n'.join(rows))
```

## Host instruction walkthrough (manual; no model turn simulated)

Read from start-task Steps 6/8 → relay-xyz Dispatching → canonical relay Final verification allowance
→ emitted scaffold. Main path: three substantive FAIL reviews, last producer addresses findings F1
and F2, host records consumed (1/1), third-review block, outstanding findings and exact candidate
SHA with evidence. Dispatch the existing token via review-once. Reviewer verifies F1/F2 plus nearby
fix effects; evidence closes both, so PASS/Approved is allowed. Scope exception is explicit in scaffold.

Adjacent path: same packet but F2 fix is incomplete. It stays unresolved; fourth returns
FAIL/Escalated, host retains the allowance in handoff and stops. No fifth dispatch or repair loop.

| Scenario | Decision from instruction walkthrough |
|---|---|
| Correct fixes with evidence | Eligible for restricted fourth; approve only after reviewer verifies |
| Earlier unresolved finding omitted by producer | Must include it; cannot approve from producer's claim |
| Fix causes regression | Within fourth scope; unresolved prevents approval |
| Serious newly noticed defect | Report evidence; blocks approval despite restricted search |
| Unrelated improvement | Outside fourth scope; no fresh general audit |
| Accepted disposition, no materially new evidence | Remains settled |
| Fourth consumed, still unresolved | Escalate/park and stop; no fifth or consult fallback |
| Timeout/quota/empty review/containment failure | Not qualifying review; cannot replenish allowance |
| Factory four-round/consult workflow | Separate policy; no stacked allowance |
| Operator explicitly forbids extension | No allowance |

These are manual protocol decisions, not executed autonomous round-four reviews. No intervention-rate
or long-horizon robustness claim is made. Runtime review-once is unchanged; plan QA source inspection
confirmed its exit precedes convergence/consult branches.

## Existing checks

Disposable full clone at candidate a3c71a56d: `bash test/new-relay.sh` → 17 pass, 0 fail;
`bash test/relay-pkg-freshness.sh` → 3 pass, 0 fail;
`bash test/gh308-frozen-twin-guard.sh --check --staged` → no frozen/new Bash changes.
Identity brackets show unchanged HEAD, core.bare, remotes, and local user.email.
No new suite or registry entry. Required final full gate remains outstanding until qualification.

## Final QA F1 control — completed review versus failed dispatch

Observed red: pre-repair start-task Step 8 treats any nonzero driver exit as failure,
contradicting relay-xyz's review-handback exit 5 and preventing the third-review path.
Corrected instruction walkthrough: third review `VERDICT: FAIL`, `STATUS: Open`, nonempty
review block, receipt `review-handback`, exit 5 → completed changes-requested review; producer
may repair then consume the restricted fourth. Exit 5 with `provider-quota`/`turn-error`, or
missing verdict → failed dispatch, stop; fourth nonapproval → Escalated and stop.
This is a documented instruction contradiction and manual walkthrough, not a changed exit-code runtime.
