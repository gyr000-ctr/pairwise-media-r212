import math
import os
import random
import sys
import tracemalloc

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from kvprune import KvPrune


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
    scores, keep = arg
    idx = sorted(range(len(scores)), key=lambda i: (-scores[i], i))[:keep]
    return [float(i) for i in sorted(idx)]


CASES = [
    ("shape", lambda: isinstance(KvPrune().run(([0.5, 0.9, 0.1, 0.9], 2)), list)),
    ("small_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(KvPrune().run(([0.5, 0.9, 0.1, 0.9], 2)), _ref(([0.5, 0.9, 0.1, 0.9], 2))))),
    ("med_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(KvPrune().run(([float((i * 7) % 11) for i in range(48)], 8)), _ref(([float((i * 7) % 11) for i in range(48)], 8))))),
    ("invariant", lambda: KvPrune().run(([0.5, 0.5, 0.5, 0.5], 2)) == [0.0, 1.0]),
    ("single", lambda: all(abs(a - b) < 1e-12 for a, b in zip(KvPrune().run(([1.0, 2.0], 1)), _ref(([1.0, 2.0], 1))))),
    ("empty_raises", lambda: _raises(lambda: KvPrune().run(([], 1)), ValueError)),
    ("type_raises", lambda: _raises(lambda: KvPrune().run('bad'), ValueError)),
    ("cost_small", lambda: (KvPrune().run(([0.5, 0.9, 0.1, 0.9], 2)), KvPrune().cost())[1] <= 12),
    ("cost_med", lambda: (KvPrune().run(([float((i * 7) % 11) for i in range(48)], 8)), KvPrune().cost())[1] <= 12000),
    ("mem_small", lambda: _peak(lambda: KvPrune().run(([0.5, 0.9, 0.1, 0.9], 2))) <= 512 * 1024),
    ("mem_med", lambda: _peak(lambda: KvPrune().run(([float((i * 7) % 11) for i in range(48)], 8))) <= 1024 * 1024),
    ("deterministic", lambda: KvPrune().run(([0.5, 0.9, 0.1, 0.9], 2)) == KvPrune().run(([0.5, 0.9, 0.1, 0.9], 2))),
    ("big", lambda: (lambda o: all(abs(a - b) < 1e-9 for a, b in zip(o.run(([float((i * 13) % 97) for i in range(4000)], 64)), _ref(([float((i * 13) % 97) for i in range(4000)], 64)))))(KvPrune())),
    ("fuzz", lambda: (lambda o: all(abs(a - b) < 1e-12 for a, b in zip(o.run(([float((i * 7) % 11) for i in range(48)], 8)), _ref(([float((i * 7) % 11) for i in range(48)], 8)))))(KvPrune())),
    ("tradeoff", lambda: (lambda o: (o.run(([float((i * 7) % 11) for i in range(48)], 8)), o.cost())[1] <= 12000 and all(abs(a - b) < 1e-12 for a, b in zip(o.run(([float((i * 7) % 11) for i in range(48)], 8)), _ref(([float((i * 7) % 11) for i in range(48)], 8)))))(KvPrune())),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
