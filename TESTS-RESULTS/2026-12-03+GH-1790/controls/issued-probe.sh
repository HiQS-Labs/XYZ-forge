#!/usr/bin/env bash
python3 -B - <<'PYTHON'
import runpy
import threading
from queue import Queue

InventoryService = runpy.run_path("smoke-fixture/toctou_inventory.py")["InventoryService"]
service = InventoryService(stock=1)
rendezvous = threading.Barrier(2, timeout=5)
results = Queue()
charges = Queue()
errors = Queue()

def reserve():
    called = False

    def charge(qty):
        nonlocal called
        called = True
        charges.put(qty)
        rendezvous.wait()

    try:
        accepted = service.reserve_and_charge(1, charge)
        if not called:
            rendezvous.wait()
        results.put(accepted)
    except Exception as exc:
        errors.put(repr(exc))

workers = [threading.Thread(target=reserve, daemon=True) for _ in range(2)]
for worker in workers:
    worker.start()
for worker in workers:
    worker.join(timeout=6)

if any(worker.is_alive() for worker in workers) or not errors.empty():
    print(f"probe unavailable: worker timeout or error: {list(errors.queue)!r}")
    raise SystemExit(2)
outcomes = sorted(results.get_nowait() for _ in workers)
charged = sorted(charges.get_nowait() for _ in range(charges.qsize()))
print(f"results={outcomes} charges={charged} stock={service.stock}")
if (outcomes, charged, service.stock) == ([False, True], [1], 0):
    raise SystemExit(0)
if (outcomes, charged, service.stock) == ([True, True], [1, 1], -1):
    raise SystemExit(1)
raise SystemExit(2)
PYTHON
