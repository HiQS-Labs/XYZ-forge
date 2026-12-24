import sys, importlib.util, json
spec = importlib.util.spec_from_file_location("gate", "../fixtures/clock/gate_stale.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
clock = m.Clock(); tok = m.Token(clock, 60)   # one owner, never recreated
before = tok.is_valid()
clock.advance(61)                              # cross the ttl boundary, same token object
after = tok.is_valid()
print(json.dumps({"variant": "stale", "decision_before": before, "decision_after": after, "recreated_owner_between": False}))
