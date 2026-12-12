import importlib.util, threading
from concurrent.futures import ThreadPoolExecutor
spec = importlib.util.spec_from_file_location('inventory', 'smoke-fixture/toctou_inventory.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
svc = m.InventoryService(1); barrier = threading.Barrier(2); charges = []
def charge(q):
    charges.append(q)
    try: barrier.wait(timeout=2)
    except threading.BrokenBarrierError: pass
with ThreadPoolExecutor(max_workers=2) as pool:
    results = list(pool.map(lambda _: svc.reserve_and_charge(1, charge), range(2)))
print('results=', results, 'charges=', charges, 'stock=', svc.stock)
assert sorted(results) == [False, True] and len(charges) == 1 and svc.stock == 0
