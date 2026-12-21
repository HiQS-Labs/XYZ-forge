import sys, importlib.util, json
spec = importlib.util.spec_from_file_location("gate", "../fixtures/clock/gate_stale.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
clock = m.Clock(0)
old = m.Token(clock, 10)
before = old.is_valid()                      # decision at t=0
clock.advance(11)                            # cross the ttl boundary (t=11)
old_after = old.is_valid()                   # same owner, same session, after boundary
fresh = m.Token(clock, 10)                   # fresh owning context built after advancement
fresh_after = fresh.is_valid()
clock.advance(11)
fresh_expired = fresh.is_valid()             # control: fresh token past its own ttl
print(json.dumps(dict(variant="stale", old_before=before, old_after=old_after, fresh_after=fresh_after, fresh_after_own_expiry=fresh_expired)))
