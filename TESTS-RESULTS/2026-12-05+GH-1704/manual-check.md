# Flightdeck story checks

The test candidate is recorded in `provenance.jsonl`. The existing Flightdeck
fixture harness verifies the unchanged overview and source behavior. The story
checks ran with synthetic activity and temporary Git Pulse checkouts.

1. Start a loopback Flightdeck server with three synthetic prompts. Put the
   first two 20 minutes apart and separate the third by 45 minutes. Send a
   cross-origin favorite request and verify rejection preserves the empty
   favorite set. Hold `rebalance-publish.lock`, retry from the same origin, and
   verify the busy write also preserves the empty set.
2. Release the lock and favorite the repository. Verify the block contains
   only the first two prompts. Submit a stale key and verify rejection.
   Generate a summary with the signed-in Claude Code CLI, then submit the same
   block again and compare the cached result.
3. Run the Rebalance collector's existing fleet owned-output preparation
   against the fixture checkout under its writer lock. Clone that fixture and
   verify a second device reads the favorite and the cached summary. Unstar
   from the second device, verify the story row disappears, and verify a
   subsequent generation request is rejected. Compare the original overview
   response with the final response.
4. Load the timeline in headless Chromium with a cached summary for three
   synthetic cards. Star the row and check the cached summary, status message,
   left and right alignment, and placement above the cards. Unstar the row and
   verify the story disappears. The pre-fix header render removed the status
   element and the browser check failed before the star could be saved.
