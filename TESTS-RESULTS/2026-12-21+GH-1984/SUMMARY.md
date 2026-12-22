# GH-1984 manual smoke: handsfree explicit timer as a backup

Manual check; adds no suite or test (GH-831). Candidate `946d6cbd4c909d9ed0d13b14f0ffd0e0a0a96441`, base `6f2e550ed`. Reads come from the file at each revision.

## Red control: the unchanged base is rejected
```sh
git show 6f2e550ed:skills/1-hourly/handsfree/SKILL.md | tr -s '[:space:]' ' ' | grep -c 'do not create a heartbeat exemption'
git show 6f2e550ed:skills/1-hourly/handsfree/SKILL.md | tr -s '[:space:]' ' ' | grep -c 'arm it as a backup alongside the event'
```
```text
1
0
```
Base: old prohibition present (1), backup rule absent (0), so the unchanged file fails the acceptance.

## Candidate: acceptance reads
```sh
tr -s '[:space:]' ' ' < skills/1-hourly/handsfree/SKILL.md | grep -c 'heartbeat exemption'                          # expect 0
tr -s '[:space:]' ' ' < skills/1-hourly/handsfree/SKILL.md | grep -c 'arm it as a backup alongside the event'       # expect 1
git diff --stat 6f2e550ed 946d6cbd4c909d9ed0d13b14f0ffd0e0a0a96441 -- skills/                                        # expect handsfree only
```
```text
0
1
 skills/1-hourly/handsfree/SKILL.md | 13 +++++++++----
 1 file changed, 9 insertions(+), 4 deletions(-)
```

## Main path: explicit `/8-minutes` on an event-covered wait
Consumer entry: handsfree Start step 3 (lines 50-61). Read as an agent that holds a native completion event for a
pending PR review and has just been invoked as `/8-minutes`. Rule applied: an explicit timer request arms one
recurring job alongside the event, and the creation, readback and cancel checks in lines 50-53 still gate arming.
Each wake reads live state and whether the event already handled the work; if so, only the completion steps in the
default prompt apply (mark terminal, cancel, verify inactive). Verdict: backup armed, event kept, no second writer.

## Adjacent paths
1. **No explicit request** (an agent merely waiting on the same event): the first sentence of step 3 still says not to
   arm a timer for an event-covered wait. Verdict: default unchanged, no timer.
2. **Explicit request, stricter owner rule** (the wait sits inside a skill whose own rule forbids a duplicate timer):
   step 3 says stricter host, platform or owner rules take precedence, and if one blocks the timer the agent says so
   and names the rule. Verdict: the agent reports the blocking rule and arms nothing.
3. **Authority**: the last sentence of step 3 says a timer grants no new authority to write, merge or deploy.

## Contradiction sweep
```sh
grep -nEi 'exempt|heartbeat|do not arm|already covers|duplicate' skills/1-hourly/handsfree/SKILL.md | cut -c1-110
```
```text
48:     All scheduler capability, readback, no-duplicate, and cancellation checks
55:   event for an awaited result, and do not arm a timer for a wait a suitable event
56:   continuation already covers. When the operator explicitly asks for a timer,
```
Remaining hits: line 48 (no-duplicate checks stay mandatory) and the intended rule at lines 55-56. The single-job rule
at lines 168-169 ("create another job for the same note") is unaffected: the event continuation is not a second job.
