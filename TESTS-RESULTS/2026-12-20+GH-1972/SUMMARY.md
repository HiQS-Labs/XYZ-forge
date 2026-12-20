# Radar E5 manual acceptance

Read the source as a consumer from Step 0 through the report and checklist. These are
synthetic decision walkthroughs, not live incidents or an automated Radar run.

```sh
s=skills/3-weekly/radar/SKILL.md
git show 94e0e8b3:$s | sed -n '502,515p;762,764p' | wc -l
sed -n '95,154p;503,560p;639,651p;804,809p;890,897p' "$s" | wc -l
```

Observed 17 baseline and 145 candidate lines. Red control on base: after seven daily product
hits with no SOP, “I recommend pausing new non-CI work” and “Operator: declare a CI churn
recovery” fail the scoped-response requirement. Below are the candidate decisions.

## Product-only main path and rerun

Use synthetic days in UTC. In each trace, a retry of the same accepted request created
two records instead of one. Each paired repair restored a single record on replay before
the next fresh failure. Trace and repair references below are fixture IDs.

| Episode | Failure / repair | Day | Count at end of day 14 |
|---|---|---|---|
| Original | T0 / R0 | 1 | Baseline excluded |
| A | TA / RA | 8 | Repeat |
| B | TB / RB | 9 | Repeat |
| C | TC / RC | 10 | Repeat |
| D | TD / RD | 11 | Repeat |
| E | TE / RE | 12 | Repeat |

- Five repeats, absent score, E5 yes. Day 14 alone gives no proposal. Daily observations
  on days 14–20 each retain all five repairs in their trailing fourteen days, so the seventh
  qualifies. At day 20 all five are carried, none new. Adding a distinct TF/RF on day 20
  gives six total, one new. A late citation for E does not make E new.
- Observation: duplicate records. Class: retries must preserve one record. Suspect stale
  cache. Replay with cache bypassed. Persistence of duplicates would contradict cache
  dependence. Cause unknown without controlled evidence.
- With no SOP and healthy CI, propose stabilizing retry handling through day 23. Review
  on day 23 and exit if replay produces one record and monitoring shows no new repeats
  since approval. Escalate missing evidence, recurrence or wider impact to the operator by
  then. No automatic extension. Keep gates and unrelated work running. Pass across Step 4,
  report, operator checkbox and Top 3 when persistence qualifies and is confirmed.

## Adjacent and adverse cases

- Replace A–E with five follow-ups to TA, including a revert across the cutoff. One repeat,
  counted at first repair. Other fixes with the same file and label but unrelated behavior
  add none. Complete coverage and score 39 give E5 no. Pass.
- Four repeats with unreadable signature give unavailable. Missing history leaves overlap
  unknown. A verified signal 8 score of 40 alone gives yes even with unavailable incident
  history. Both routes firing count once. A missing daily observation without reconstruction
  breaks proof of seven consecutive days. Pass.
- E5 plus E1 qualifies on two triggers with demonstrated CI churn. E7 alone stays Day 0.
  An adopted six-repeat threshold with no score alternative makes five insufficient even
  when a draft says three. Open recovery reports exits instead. Pass.
- Observed noon on day 20 with requested end day 21 midnight. Default exclusive end day 20
  midnight. Explicit partial end day 20 noon excludes a noon repair and cannot finish a
  seventh day. A later live issue closure remains separate from either historical pin. Pass.

## Git boundary probe

Use the public base commit as the event exactly at the cutoff. The second iteration moves
the exclusive cutoff forward a second. Git receives inclusive bounds.

```sh
git show -s --format='%cI' 94e0e8b3
for until in 17:32:51 17:32:52; do
  /usr/bin/git log --no-merges --since-as-filter='2026-12-19T17:32:00-08:00' --until="2026-12-19T${until}-08:00" --pretty='%s' 94e0e8b3 | wc -l
  /usr/bin/git rev-list --no-merges --since-as-filter='2026-12-19T17:32:00-08:00' --until="2026-12-19T${until}-08:00" --count 94e0e8b3
done
```

Observed 2026-12-19T17:32:52-08:00. Tally and independent count both returned 0 then 1. Pass.
