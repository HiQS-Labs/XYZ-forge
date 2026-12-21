class Clock:
    """fake time: no sleeping"""
    def __init__(self, t=0): self.t = t
    def now(self): return self.t
    def advance(self, seconds): self.t += seconds

class Token:
    def __init__(self, clock, ttl):
        self.clock, self.ttl, self.created = clock, ttl, clock.now()

    def is_valid(self):
        return self.clock.now() - self.created < self.ttl
