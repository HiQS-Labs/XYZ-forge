cutoff 2026-11-20T00:12:26+00:00 | truncated timelines (over 100 items): none

 issue label         created     [ ]  [x] cmts  prs  mergedPR commit quiet  A  B   label(now)
  1344 shipped-part  2026-11-05    6    0    3    2         2     17     6  -  -
  1353 never-touched 2026-11-07    4    0    0    2         2      0    12  -  B
  1356 shipped-part  2026-11-07    8    0   23    3         3      9    11  -  B
  1358 shipped-part  2026-11-07   17    0    7    8         8     10     4  -  -
  1359 partly-built  2026-11-07    8    0    1    2         2      1     2  -  -
  1360 never-touched 2026-11-07   10    0    0    0         0      1    12  -  B
  1366 partly-built  2026-11-08    0    0    2    1         1      7    11  A  B
  1376 shipped-whole 2026-11-08    9    0    3    2         2     28    10  -  B
  1400 other-session 2026-11-10   13   10   15    7         5     26     0  -  -
  1409 decided       2026-11-10    0    0    2    2         2     19     3  A  -
  1414 shipped-whole 2026-11-11    0    9    1    4         4      6     4  A  -
  1418 other-session 2026-11-11   17    0    3    2         2      0     4  -  -
  1423 built         2026-11-11    3    0    1    1         1      2     7  -  -
  1427 shipped-whole 2026-11-12    5    0    1    3         3     14     7  -  -
  1435 never-touched 2026-11-12    6    0    0    0         0      0     7  -  -
  1458 never-touched 2026-11-13    4    0    0    0         0      0     6  -  -
  1475 shipped-part  2026-11-15   22    0    3    2         2     30     4  -  -
  1508 built         2026-11-17    0    0    0    0         0      0     2  -  -
  1518 decided       2026-11-17    0    0    0    2         1      3     0  A  -
  1528 never-touched 2026-11-19    5    0    0    0         0      0     0  -  -

controls:
  1374 router=verify_and_close created=2026-11-08 [ ]=5 [x]=8 cmts=1 mergedPR=2 quiet=4d  A=- B=-
  1473 router=docs            created=2026-11-15 [ ]=5 [x]=0 cmts=1 mergedPR=0 quiet=4d  A=- B=-
  1474 router=not_queued      created=2026-11-15 [ ]=11 [x]=0 cmts=14 mergedPR=3 quiet=0d  A=- B=-
  1480 router=refactor_after  created=2026-11-15 [ ]=0 [x]=0 cmts=0 mergedPR=1 quiet=3d  A=A B=-
  1483 router=refactor_after  created=2026-11-15 [ ]=0 [x]=0 cmts=0 mergedPR=1 quiet=3d  A=A B=-
  1499 router=build           created=2026-11-16 [ ]=0 [x]=0 cmts=0 mergedPR=0 quiet=3d  A=- B=-
  1517 router=docs            created=2026-11-17 [ ]=2 [x]=0 cmts=2 mergedPR=1 quiet=0d  A=- B=-
  1519 router=build           created=2026-11-17 [ ]=2 [x]=0 cmts=0 mergedPR=0 quiet=0d  A=- B=-
  1520 router=not_queued      created=2026-11-17 [ ]=0 [x]=0 cmts=1 mergedPR=1 quiet=0d  A=A B=-
  1522 router=docs            created=2026-11-18 [ ]=4 [x]=0 cmts=0 mergedPR=0 quiet=1d  A=- B=-
  1527 router=build           created=2026-11-19 [ ]=0 [x]=0 cmts=1 mergedPR=0 quiet=0d  A=- B=-

=== Rule A (verify-and-close) ===
  flagged (parked): [1366, 1409, 1414, 1518] {1366: 'partly-built', 1409: 'decided', 1414: 'shipped-whole', 1518: 'decided'}
  precision against labels (flagged and truly shipped or resolved): 3/4 = 75%
  recall on shipped-whole: 1/3 = 33% missed: [1376, 1427] {1376: '9 unchecked', 1427: '5 unchecked'}
  false-positive watch (shipped-part flagged): none
  on #1374: does NOT flag (router says verify_and_close)
  on held issues: {1400: False, 1418: False} (must be False: a verify-and-close on another session's issue would start work)

=== Rule B (decide-or-defer) ===
  flagged (parked): [1353, 1356, 1360, 1366, 1376] {1353: 'never-touched', 1356: 'shipped-part', 1360: 'never-touched', 1366: 'partly-built', 1376: 'shipped-whole'}
  precision against labels (flagged and the label has an operator question): 5/5 = 100%
  flagged although the label says no operator needed: none
  recall on all items with an operator question: 5/15 = 33%
  recall on the five never-touched: 2/5 = 40% missed: [1435, 1458, 1528] {1435: '7d quiet', 1458: '6d quiet', 1528: '0d quiet'}

=== sensitivity, reported and not gated (any change to a rule after seeing labels is calibration) ===
  Rule A needing at least one checked box flags: [1414] {1414: 'shipped-whole'} | it stops flagging #1366 and also #1409
  Rule B at 5 quiet days flags: [1344, 1353, 1356, 1360, 1366, 1376, 1423, 1427, 1435, 1458] | never-touched hit: 4 of 5; built hit: 1
  Rule B at 7 quiet days flags: [1353, 1356, 1360, 1366, 1376, 1423, 1427, 1435] | never-touched hit: 3 of 5; built hit: 1

=== gates, applied to the rules (the rules' 'needs operator' signal is Rule B) ===
  G1: Rule B flags >= 4 of 5 never-touched: 2 of 5 -> FAIL; neither built issue (#1423, #1508) flagged by either rule: pass
  G3: no verify-and-close on the two held issues: pass (Rule B there is an operator decision, allowed)
  G4 stability: rules are deterministic -> pass by construction. G5 cost: 0 requests -> pass.

=== red controls ===
  PASS  RC-A1 #1414 (9 of 9 checked, merged PR) is flagged
  PASS  RC-A2 #1376 (merged PR, 0 of 9 checked) is NOT flagged
  PASS  RC-B1 cutoff +10d flips the three never-touched that were quiet for under 10 days at the real cutoff
  PASS  RC-B2 no issue younger than 10 days is flagged at the real cutoff
  PASS  RC-B3 forcing a rule onto built issue #1423 turns the built clause red
  mutated cutoff (+10d) Rule B flags among parked: [1358, 1414, 1427, 1435, 1458, 1528]

wrote TESTS-RESULTS/2026-11-28+GH-1700
