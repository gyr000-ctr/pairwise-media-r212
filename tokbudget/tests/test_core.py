import math
import os
import random
import sys
import tracemalloc

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tokbudget import TokBudget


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
    lengths, budget = arg
    idx = sorted(range(len(lengths)), key=lambda i: (lengths[i], i))
    out = []
    used = 0
    for i in idx:
        if used + lengths[i] <= budget:
            used += lengths[i]
            out.append(i)
    return sorted(float(i) for i in out)


CASES = [
    ("shape", lambda: isinstance(TokBudget().run(([5, 1, 2, 3], 6)), list)),
    ("small_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(TokBudget().run(([5, 1, 2, 3], 6)), _ref(([5, 1, 2, 3], 6))))),
    ("med_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(TokBudget().run(([1 + (i % 5) for i in range(48)], 20)), _ref(([1 + (i % 5) for i in range(48)], 20))))),
    ("invariant", lambda: (lambda o: sum([5, 1, 2, 3][int(i)] for i in o.run(([5, 1, 2, 3], 6))) <= 6)(TokBudget())),
    ("single", lambda: all(abs(a - b) < 1e-12 for a, b in zip(TokBudget().run(([1], 1)), _ref(([1], 1))))),
    ("empty_raises", lambda: _raises(lambda: TokBudget().run(([], 4)), ValueError)),
    ("type_raises", lambda: _raises(lambda: TokBudget().run('bad'), ValueError)),
    ("cost_small", lambda: (TokBudget().run(([5, 1, 2, 3], 6)), TokBudget().cost())[1] <= 12),
    ("cost_med", lambda: (TokBudget().run(([1 + (i % 5) for i in range(48)], 20)), TokBudget().cost())[1] <= 16000),
    ("mem_small", lambda: _peak(lambda: TokBudget().run(([5, 1, 2, 3], 6))) <= 512 * 1024),
    ("mem_med", lambda: _peak(lambda: TokBudget().run(([1 + (i % 5) for i in range(48)], 20))) <= 1024 * 1024),
    ("deterministic", lambda: TokBudget().run(([5, 1, 2, 3], 6)) == TokBudget().run(([5, 1, 2, 3], 6))),
    ("big", lambda: (lambda o: all(abs(a - b) < 1e-9 for a, b in zip(o.run(([1 + (i % 9) for i in range(4000)], 500)), _ref(([1 + (i % 9) for i in range(4000)], 500)))))(TokBudget())),
    ("fuzz", lambda: (lambda o: all(abs(a - b) < 1e-12 for a, b in zip(o.run(([1 + (i % 5) for i in range(48)], 20)), _ref(([1 + (i % 5) for i in range(48)], 20)))))(TokBudget())),
    ("tradeoff", lambda: (lambda o: (o.run(([1 + (i % 5) for i in range(48)], 20)), o.cost())[1] <= 16000 and all(abs(a - b) < 1e-12 for a, b in zip(o.run(([1 + (i % 5) for i in range(48)], 20)), _ref(([1 + (i % 5) for i in range(48)], 20)))))(TokBudget())),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
