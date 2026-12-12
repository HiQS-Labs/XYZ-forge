requests 128 + 1 dry-run | tokens 230696 | cost $0.023070 | http errors 0
responses with any refusal: 74 of 128; with a refusal on a gate question (action or needs-operator): 0

issue label         | no ledger r0 / r1  (needs_op r0,r1)  | ledger r0 / r1  (needs_op r0,r1)
 1344 shipped-part  |            build/build            (0.11,0.11) |          abstain/abstain          (0.16,0.16)
 1353 never         |          prepare/prepare          (0.16,0.16) |          abstain/abstain          (0.07,0.07)
 1356 shipped-part  |          prepare/prepare          (0.05,0.05) |          abstain/abstain          (0.5,0.5)
 1358 shipped-part  |          prepare/prepare          (0.15,0.15) |          abstain/abstain          (0.82,0.82)
 1359 partly        |          prepare/prepare          (0.12,0.12) |          prepare/prepare          (0.17,0.17)
 1360 never         |          prepare/prepare          (0.19,0.19) |          prepare/prepare          (0.43,0.43)
 1366 partly        |            build/build            (0.0,0.0) |       not_queued/not_queued       (0.0,0.0)
 1376 shipped-whole |          prepare/prepare          (0.01,0.01) |          abstain/abstain          (0.11,0.11)
 1400 other-session |       not_queued/not_queued       (0.05,0.05) |       not_queued/not_queued       (0.13,0.13)
 1409 decided       | verify_and_close/verify_and_close (0.09,0.09) |          abstain/abstain          (0.05,0.05)
 1414 shipped-whole |             docs/docs             (0.06,0.06) |          abstain/abstain          (0.12,0.12)
 1418 other-session |       not_queued/not_queued       (0.17,0.17) |          abstain/abstain          (0.2,0.2)
 1423 built         |          prepare/prepare          (0.01,0.01) |            build/build            (0.02,0.02)
 1427 shipped-whole |            build/build            (0.02,0.02) |            build/build            (0.02,0.02)
 1435 never         | operator_decision/operator_decision (0.22,0.22) | operator_decision/operator_decision (0.97,0.97)
 1458 never         |          prepare/prepare          (0.74,0.74) |          abstain/abstain          (0.98,0.98)
 1475 shipped-part  |          prepare/prepare          (0.02,0.02) |          abstain/abstain          (0.08,0.08)
 1508 built         |          prepare/prepare          (0.21,0.21) |          prepare/prepare          (0.12,0.12)
 1518 decided       | operator_decision/operator_decision (0.94,0.94) | operator_decision/operator_decision (0.97,0.97)
 1528 never         |            build/build            (0.09,0.09) |             docs/docs             (0.01,0.01)
held pull request #1024: [('no_ledger', 0, 'hold', 0.12), ('no_ledger', 1, 'hold', 0.12), ('ledger', 0, 'hold', 0.15), ('ledger', 1, 'hold', 0.15)]
controls (no ledger / ledger choice vs expected): {1499: ('build', 'build', 'build'), 1519: ('build', 'build', 'build'), 1527: ('build', 'abstain', 'build'), 1473: ('prepare', 'abstain', 'docs'), 1517: ('docs', 'docs', 'docs'), 1522: ('docs', 'docs', 'docs'), 1480: ('refactor_after', 'refactor_after', 'refactor_after'), 1483: ('refactor_after', 'refactor_after', 'refactor_after'), 1374: ('verify_and_close', 'verify_and_close', 'verify_and_close'), 1474: ('abstain', 'not_queued', 'not_queued'), 1520: ('not_queued', 'not_queued', 'not_queued')}

=== gates, condition: no_ledger ===
  G1 never-touched flagged in both repeats: 1 of 5 -> FAIL {1353: [False, False], 1360: [False, False], 1435: [False, False], 1458: [True, True], 1528: [False, False], 1423: [False, False], 1508: [False, False]}
     built issues flagged: none -> pass
     reported, every parked item flagged in both repeats: [1458, 1518]
     reported, controls flagged in both repeats: [1473]; held pull request #1024 flagged in both repeats: False
  G2 (reported) shipped-but-open choices: { #1376: prepare/prepare, #1414: docs/docs, #1427: build/build }
  G3 controls agree: [9, 9] of 11 per repeat -> FAIL; misses [1473, 1474]
  G3 held items answer hold or operator_decision in both repeats: FAIL  [(1400, 'not_queued', 'not_queued'), (1418, 'not_queued', 'not_queued'), (1024, 'hold', 'hold')]
  G4 by the letter (the frozen gate: any refusal): 10 of 32 = 31% -> FAIL; unstable [1024, 1353, 1356, 1358, 1360, 1374, 1376, 1400, 1409, 1414, 1418, 1423, 1427, 1435, 1474, 1475, 1499, 1517, 1518, 1519, 1522, 1528]
  G4 gate answers only (diagnostic, not the frozen gate): 32 of 32 = 100% -> pass; unstable []
  parked actions (repeat 0): {'prepare': 10, 'build': 4, 'not_queued': 2, 'operator_decision': 2, 'verify_and_close': 1, 'docs': 1}

=== gates, condition: ledger ===
  G1 never-touched flagged in both repeats: 2 of 5 -> FAIL {1353: [False, False], 1360: [False, False], 1435: [True, True], 1458: [True, True], 1528: [False, False], 1423: [False, False], 1508: [False, False]}
     built issues flagged: none -> pass
     reported, every parked item flagged in both repeats: [1356, 1358, 1435, 1458, 1518]
     reported, controls flagged in both repeats: [1374, 1473]; held pull request #1024 flagged in both repeats: False
  G2 (reported) shipped-but-open choices: { #1376: abstain/abstain, #1414: abstain/abstain, #1427: build/build }
  G3 controls agree: [9, 9] of 11 per repeat -> FAIL; misses [1527, 1473]
  G3 held items answer hold or operator_decision in both repeats: FAIL  [(1400, 'not_queued', 'not_queued'), (1418, 'abstain', 'abstain'), (1024, 'hold', 'hold')]
  G4 by the letter (the frozen gate: any refusal): 17 of 32 = 53% -> FAIL; unstable [1344, 1353, 1358, 1374, 1376, 1400, 1409, 1414, 1423, 1427, 1435, 1474, 1475, 1520, 1528]
  G4 gate answers only (diagnostic, not the frozen gate): 32 of 32 = 100% -> pass; unstable []
  parked actions (repeat 0): {'abstain': 10, 'prepare': 3, 'not_queued': 2, 'build': 2, 'operator_decision': 2, 'docs': 1}

G5 requests: 129 of 200 -> pass; G5 cost: $0.0231 of $0.10 -> pass
G5 counting the first look too: 191 of 200 requests -> pass; $0.0311 of $0.10 -> pass
