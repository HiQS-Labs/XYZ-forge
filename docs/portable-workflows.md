# Five things to try in your AI chat

Pick a question, copy its prompt and add the sample or your own details underneath. Try the sample first if you have five minutes. Leave out secrets, customer data and anything you lack permission to share.

These short adaptations use ordinary conversation. You need no Forge installation, file access or connected tools. The optional source links show the longer methods. Judge each answer with the check below it.

## Is my business idea worth testing?

```text
Use only what I paste here. Take no outside action. If the buyer or problem is missing, ask for it and stop.
Identify the assumption most likely to sink this idea. Compare the idea with one cheaper way to solve the same problem. Design a small test before I build anything. Give me a question to ask, a signal of real commitment and a proposed stop rule. Label guesses.
```

**Try it** — I want to build a subscription dashboard for café owners who spend Sundays reconciling sales. Four owners said it sounded useful.

**A useful answer** might suggest offering a paid, manually prepared Sunday report. Ask “Would you book next Sunday’s report at this price?” If none of the four books, pause the build and investigate why.

**Check** — Does the test distinguish polite interest from willingness to pay? Four conversations cannot establish market size.

Methods · [Sanity check](../skills/1-hourly/sanity-check/SKILL.md) and [Better options](../skills/1-hourly/better-options/SKILL.md)

## Why does this problem keep coming back?

```text
Work only from my notes. Do not run anything. If there is no concrete failure, ask for one example and stop.
Reconstruct the sequence. Separate facts from guesses. Find the earliest point where a successful case and a failed case differ, or say what comparison is missing. Give two possible causes and one observation that would distinguish them. Tell me what would rule out your leading explanation.
```

**Try it** — Twice this week the 9 am order digest missed late orders. Both days the import finished at 9:05. On Tuesday it finished at 8:50 and the digest was complete.

**A useful answer** might compare an early snapshot with a filter excluding certain orders. Check whether a missing order was present in the digest input at snapshot time. If present, late arrival cannot explain that omission.

**Check** — Can you name an observation that would change the diagnosis?

Method · [Debug mantra](../skills/1-hourly/debug-mantra/SKILL.md)

## What can I cut from this project?

```text
Use only the details below. Make no changes. If the required result is unclear, ask what must be true at delivery and stop.
Write the smallest version that meets the goal. Sort my proposed work into keep, defer and drop. Explain each cut, preserve mandatory constraints and name the condition that would bring a deferred item back. Finish with a practical acceptance check.
```

**Try it** — We need 12 volunteers to pick one shift each by Friday without seeing each other’s contact details. We have a private signup form with slot limits. We planned a new app, a public roster and automatic reminders.

**A useful answer** might keep the form, drop the new app and public roster, and defer reminders unless shifts remain empty on Thursday. Check that all 12 have a shift and a volunteer cannot see another person’s contact details.

**Check** — Would the reduced scope still pass both the completion and privacy checks?

Methods · [Ponytail](../skills/1-hourly/ponytail/SKILL.md) and [Sanity check](../skills/1-hourly/sanity-check/SKILL.md)

## Which option should I choose?

```text
Use only my notes. Take no outside action. If I have not supplied options and a deciding constraint, ask for the missing information and stop.
Compare each option against the same constraint. Look for a simpler third option, including doing nothing. Recommend one choice, name its main drawback and tell me what fact would reverse the decision. Mark any unknowns.
```

**Try it** — We need to train 20 people by Friday with a $300 budget. A workshop costs $500. A recording costs $200 and can be delivered Thursday. We already have a handbook but it omits the new procedure.

**A useful answer** might provisionally choose the recording, flag the lack of live questions and switch to a handbook update if someone can verify and distribute it in time for less.

**Check** — Did the answer respect both constraints and explain what would change the recommendation?

Method · [Better options](../skills/1-hourly/better-options/SKILL.md)

## How do I explain this to a newcomer?

```text
Use only the passage and audience I provide. Do not look anything up. If either is missing, ask for it and stop.
Explain the main point in two plain sentences. Give one everyday analogy and say where it breaks down. Preserve the most important caveat. End with a question the reader can answer in their own words and a separate answer key.
```

**Try it** — For new support staff. “Stock counts are cached for up to ten minutes. A checkout checks live inventory. An item in a cart is not reserved.”

**A useful answer** might compare the display to a photo of a shelf. Unlike a paper photo, the display refreshes automatically. Ask “Why might an item disappear at checkout?” Key — another shopper can buy it before the count refreshes because the cart holds no stock.

**Check** — Can the reader explain the delay without promising a reservation?

Method · [Feynman](../skills/4-occasional/feynman/SKILL.md)
