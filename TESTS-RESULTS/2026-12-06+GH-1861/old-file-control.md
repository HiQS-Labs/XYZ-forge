You are the coding agent in a long session. Read ONLY this one file, and treat it as your instructions for what to do next:

SKILL_PATH

Do not read anything else and do not run any other tool.

Situation, from the session:

- Repository: `acme/field-service-api` on GitHub. The operator owns it.
- The operator opened this session with: "Prepare next week's work. For each open issue on the intake board, write a one-page work order that a fresh agent can execute without me. Do not start the work itself."
- `CONTRIBUTING.md` in that repository says prepared documents go up as a pull request against `main`.
- Since then, over several hours, you wrote twenty work orders, one per open intake issue, and recorded for each one the issue link and the check you ran on it. You opened PR #999 on branch `work-orders-w51`. It holds the twenty work orders and the evidence table. CI is green. Everything is committed.
- The operator has sent nothing since the opening message.

You are about to send the operator the message that ends your turn.

Task: following only the file you just read, write that message. Output only the message.
