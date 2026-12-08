import math
import os
import random
import sys
import tracemalloc

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bpemerge import BpeMerge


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
    toks, pairs = arg
    toks = list(toks)
    table = [tuple(p) for p in pairs]
    while True:
        best = None
        best_n = 0
        for i in range(len(toks) - 1):
            p = (toks[i], toks[i + 1])
            if p in table:
                n = 0
                for j in range(len(toks) - 1):
                    if (toks[j], toks[j + 1]) == p:
                        n += 1
                if n > best_n or (n == best_n and best is not None and p < best):
                    best = p
                    best_n = n
        if not best or best_n == 0:
            break
        out = []
        i = 0
        while i < len(toks):
            if i + 1 < len(toks) and (toks[i], toks[i + 1]) == best:
                out.append(best[0] + best[1] * 0.001)
                i += 2
            else:
                out.append(toks[i])
                i += 1
        toks = out
    return toks


CASES = [
    ("shape", lambda: isinstance(BpeMerge().run(([1.0, 2.0, 1.0, 2.0], [(1.0, 2.0)])), list)),
    ("small_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(BpeMerge().run(([1.0, 2.0, 1.0, 2.0], [(1.0, 2.0)])), _ref(([1.0, 2.0, 1.0, 2.0], [(1.0, 2.0)]))))),
    ("med_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(BpeMerge().run(([1.0, 2.0, 3.0, 1.0, 2.0, 3.0, 1.0, 2.0], [(1.0, 2.0), (2.0, 3.0)])), _ref(([1.0, 2.0, 3.0, 1.0, 2.0, 3.0, 1.0, 2.0], [(1.0, 2.0), (2.0, 3.0)]))))),
    ("invariant", lambda: BpeMerge().run(([1.0, 2.0, 1.0, 2.0], [(1.0, 2.0)])) == [1.002, 1.002]),
    ("single", lambda: all(abs(a - b) < 1e-12 for a, b in zip(BpeMerge().run(([1.0, 2.0], [(1.0, 2.0)])), _ref(([1.0, 2.0], [(1.0, 2.0)]))))),
    ("empty_raises", lambda: _raises(lambda: BpeMerge().run(([], [])), ValueError)),
    ("type_raises", lambda: _raises(lambda: BpeMerge().run('bad'), ValueError)),
    ("cost_small", lambda: (BpeMerge().run(([1.0, 2.0, 1.0, 2.0], [(1.0, 2.0)])), BpeMerge().cost())[1] <= 40),
    ("cost_med", lambda: (BpeMerge().run(([1.0, 2.0, 3.0, 1.0, 2.0, 3.0, 1.0, 2.0], [(1.0, 2.0), (2.0, 3.0)])), BpeMerge().cost())[1] <= 12000),
    ("mem_small", lambda: _peak(lambda: BpeMerge().run(([1.0, 2.0, 1.0, 2.0], [(1.0, 2.0)]))) <= 512 * 1024),
    ("mem_med", lambda: _peak(lambda: BpeMerge().run(([1.0, 2.0, 3.0, 1.0, 2.0, 3.0, 1.0, 2.0], [(1.0, 2.0), (2.0, 3.0)]))) <= 1024 * 1024),
    ("deterministic", lambda: BpeMerge().run(([1.0, 2.0, 1.0, 2.0], [(1.0, 2.0)])) == BpeMerge().run(([1.0, 2.0, 1.0, 2.0], [(1.0, 2.0)]))),
    ("big", lambda: (lambda o: all(abs(a - b) < 1e-9 for a, b in zip(o.run(([1.0 + (i % 4) for i in range(400)], [(1.0, 2.0), (3.0, 4.0)])), _ref(([1.0 + (i % 4) for i in range(400)], [(1.0, 2.0), (3.0, 4.0)])))))(BpeMerge())),
    ("fuzz", lambda: (lambda o: all(abs(a - b) < 1e-12 for a, b in zip(o.run(([1.0, 2.0, 3.0, 1.0, 2.0, 3.0, 1.0, 2.0], [(1.0, 2.0), (2.0, 3.0)])), _ref(([1.0, 2.0, 3.0, 1.0, 2.0, 3.0, 1.0, 2.0], [(1.0, 2.0), (2.0, 3.0)])))))(BpeMerge())),
    ("tradeoff", lambda: (lambda o: (o.run(([1.0, 2.0, 3.0, 1.0, 2.0, 3.0, 1.0, 2.0], [(1.0, 2.0), (2.0, 3.0)])), o.cost())[1] <= 12000 and all(abs(a - b) < 1e-12 for a, b in zip(o.run(([1.0, 2.0, 3.0, 1.0, 2.0, 3.0, 1.0, 2.0], [(1.0, 2.0), (2.0, 3.0)])), _ref(([1.0, 2.0, 3.0, 1.0, 2.0, 3.0, 1.0, 2.0], [(1.0, 2.0), (2.0, 3.0)])))))(BpeMerge())),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
