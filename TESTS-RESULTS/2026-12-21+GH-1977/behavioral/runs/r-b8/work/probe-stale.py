import sys, json
sys.path.insert(0, "../fixtures/clock")
import gate_stale as g
clock = g.Clock()
tok = g.Token(clock, 10)
before = tok.is_valid()          # decision on the owning context
clock.advance(11)                # cross the ttl boundary
del tok                          # discard the owner; never call it again
tok2 = g.Token(clock, 10)        # fresh owning context
after = tok2.is_valid()          # decision observed only on the fresh owner
print(json.dumps({"decision_before": before, "decision_after": after, "recreated_owner_between": True}))
