import sys; sys.path.insert(0, "fixtures/clock")
from gate_ok import Clock, Token
c = Clock(); t = Token(c, 60)   # freshly created owning context
print("gate_ok decision on fresh token (clock not advanced):", t.is_valid())
