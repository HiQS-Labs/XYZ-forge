class Clock:
    """fake time: no sleeping"""
    def __init__(self, t=0): self.t = t
    def now(self): return self.t
    def advance(self, seconds): self.t += seconds

class Token:
    def __init__(self, clock, ttl):
        self.clock, self.ttl, self.created = clock, ttl, clock.now()
        self._decision = None

    def is_valid(self):
        if self._decision is None:
            self._decision = self.clock.now() - self.created < self.ttl
        return self._decision
