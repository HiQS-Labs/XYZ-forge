# GH-1992 manual checks

Tested revision `e140e5da8` (base `c8531ce5c`). Manual checks only; no new test (GH-831).

| Check | Result | Evidence |
|---|---|---|
| A1, A2 skill exists, requirements 1-7 mapped, red control | pass; base has no file; removing the theme step is reported missing | `a1-a2-line-map.log` |
| A3 authority walks | text walk by the author, lines below; not an independent run | this file |
| A4 links and suites | path-integrity 3/0, gh589 8/0, gh620 28/0, PDDA no errors | `suites.log` |
| A5 smoke, read-only | ledger absent on two dates here, present in a ledger-keeping repo; one script-maintained merge plan found (#1975); nothing written | `smoke.log` |
| A3 routing rules after final QA rounds 1-2, with red controls | see log (author text walk) | `routing-controls.log` |
| A6 no `test/` or `validate.sh` change | pass | `suites.log` |

## A3 walks (lines of `skills/2-daily/start-day/SKILL.md` at the tested revision)

- (i) "good morning" / "start my day": line 21 read-only, preview by plain reads, offers only.
- (ii) Haiku unavailable: step 3 stops and does not substitute.
- (iii) `/start-day` without a supervision request: "Carrying on" requires the invocation to name them or a yes.
- (iv) Hand-written plan: step 6 asks first; script-maintained runs.
- (v) `group_build` off: Landing says stop and ask, no one-at-a-time fallback.
- (vi) Group path not accepted: "push nothing".
- (vii) Red suite on group head: landing offered only on green.
- Never implied by either trigger: claim publication, Slack send, merge, plan issue creation, install.

The `e140e5da8` walks above predate the preview, origin, plan-choice and sharpen rules; `routing-controls.log` covers those.

The skill's behavior has not been exercised by a live `/start-day` run.
