import math
import os
import random
import sys
import tracemalloc

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dynbatch import DynBatch


def _raises(fn, kind=Exception):
    try:
        fn()
    except kind:
        return True
    except Exception:
        return False
    return False


def _peak(fn):
    tracemalloc.start()
    fn()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return peak


def _ref(arg):
    lengths, cap = arg
    out = []
    cur = 0
    bid = 0
    for n in lengths:
        if cur > 0 and cur + n > cap:
            bid += 1
            cur = 0
        out.append(float(bid))
        cur += n
    return out


CASES = [
    ("shape", lambda: isinstance(DynBatch().run(([2, 3, 1, 4], 5)), list)),
    ("small_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(DynBatch().run(([2, 3, 1, 4], 5)), _ref(([2, 3, 1, 4], 5))))),
    ("med_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(DynBatch().run(([1 + (i % 4) for i in range(48)], 8)), _ref(([1 + (i % 4) for i in range(48)], 8))))),
    ("invariant", lambda: (max(DynBatch().run(([1 + (i % 4) for i in range(48)], 8))) + 1) <= 18),
    ("single", lambda: all(abs(a - b) < 1e-12 for a, b in zip(DynBatch().run(([1, 1], 2)), _ref(([1, 1], 2))))),
    ("empty_raises", lambda: _raises(lambda: DynBatch().run(([], 4)), ValueError)),
    ("type_raises", lambda: _raises(lambda: DynBatch().run('bad'), ValueError)),
    ("cost_small", lambda: (DynBatch().run(([2, 3, 1, 4], 5)), DynBatch().cost())[1] <= 12),
    ("cost_med", lambda: (DynBatch().run(([1 + (i % 4) for i in range(48)], 8)), DynBatch().cost())[1] <= 12000),
    ("mem_small", lambda: _peak(lambda: DynBatch().run(([2, 3, 1, 4], 5))) <= 512 * 1024),
    ("mem_med", lambda: _peak(lambda: DynBatch().run(([1 + (i % 4) for i in range(48)], 8))) <= 1024 * 1024),
    ("deterministic", lambda: DynBatch().run(([2, 3, 1, 4], 5)) == DynBatch().run(([2, 3, 1, 4], 5))),
    ("big", lambda: (lambda o: all(abs(a - b) < 1e-9 for a, b in zip(o.run(([1 + (i % 7) for i in range(4000)], 16)), _ref(([1 + (i % 7) for i in range(4000)], 16)))))(DynBatch())),
    ("fuzz", lambda: (lambda o: all(abs(a - b) < 1e-12 for a, b in zip(o.run(([1 + (i % 4) for i in range(48)], 8)), _ref(([1 + (i % 4) for i in range(48)], 8)))))(DynBatch())),
    ("tradeoff", lambda: (lambda o: (o.run(([1 + (i % 4) for i in range(48)], 8)), o.cost())[1] <= 12000 and all(abs(a - b) < 1e-12 for a, b in zip(o.run(([1 + (i % 4) for i in range(48)], 8)), _ref(([1 + (i % 4) for i in range(48)], 8)))))(DynBatch())),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
