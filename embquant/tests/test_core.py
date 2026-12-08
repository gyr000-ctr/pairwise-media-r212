import math
import os
import sys
import tracemalloc

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from embquant import EmbQuantPack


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
    vecs, bits = arg
    levels = 2 ** (bits - 1) - 1
    mask = (1 << bits) - 1
    out = []
    for vec in vecs:
        for g in range(0, len(vec), 4):
            part = vec[g:g + 4]
            amax = max(abs(v) for v in part)
            scale = amax / levels if amax else 1.0
            packed = 0
            shift = 0
            for v in part:
                q = int(round(v / scale))
                if q > levels:
                    q = levels
                if q < -levels:
                    q = -levels
                packed |= (q & mask) << shift
                shift += bits
            out.append(float(packed))
    return out


CASES = [
    ("shape", lambda: isinstance(EmbQuantPack().run(([[0.0, 1.0, -1.0, 0.5]], 4)), list)),
    ("small_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(EmbQuantPack().run(([[0.0, 1.0, -1.0, 0.5]], 4)), _ref(([[0.0, 1.0, -1.0, 0.5]], 4))))),
    ("med_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(EmbQuantPack().run(([[float((i * 3) % 7) - 3.0 for i in range(8)]] * 4, 8)), _ref(([[float((i * 3) % 7) - 3.0 for i in range(8)]] * 4, 8))))),
    ("prefix4", lambda: all(abs(a - b) < 1e-12 for a, b in zip(EmbQuantPack().run(([[float((i * 3) % 7) - 3.0 for i in range(8)]] * 4, 8))[:4], _ref(([[float((i * 3) % 7) - 3.0 for i in range(8)]] * 4, 8))[:4]))),
    ("single", lambda: all(abs(a - b) < 1e-12 for a, b in zip(EmbQuantPack().run(([[2.0, -2.0]], 4)), _ref(([[2.0, -2.0]], 4))))),
    ("empty_raises", lambda: _raises(lambda: EmbQuantPack().run(([], 8)), ValueError)),
    ("type_raises", lambda: _raises(lambda: EmbQuantPack().run('bad'), ValueError)),
    ("cost_small", lambda: (EmbQuantPack().run(([[0.0, 1.0, -1.0, 0.5]], 4)), EmbQuantPack().cost())[1] <= 20),
    ("cost_med", lambda: (EmbQuantPack().run(([[float((i * 3) % 7) - 3.0 for i in range(8)]] * 4, 8)), EmbQuantPack().cost())[1] <= 20000),
    ("mem_small", lambda: _peak(lambda: EmbQuantPack().run(([[0.0, 1.0, -1.0, 0.5]], 4))) <= 524288),
    ("mem_med", lambda: _peak(lambda: EmbQuantPack().run(([[float((i * 3) % 7) - 3.0 for i in range(8)]] * 4, 8))) <= 524288),
    ("deterministic", lambda: EmbQuantPack().run(([[0.0, 1.0, -1.0, 0.5]], 4)) == EmbQuantPack().run(([[0.0, 1.0, -1.0, 0.5]], 4))),
    ("big", lambda: (lambda o: all(abs(a - b) < 1e-9 for a, b in zip(o.run(([[float((i * 5) % 31) - 15.0 for i in range(16)] for _ in range(200)], 8)), _ref(([[float((i * 5) % 31) - 15.0 for i in range(16)] for _ in range(200)], 8)))))(EmbQuantPack())),
    ("fuzz", lambda: (lambda o: all(abs(a - b) < 1e-12 for a, b in zip(o.run(([[float((i * 3) % 7) - 3.0 for i in range(8)]] * 4, 8)), _ref(([[float((i * 3) % 7) - 3.0 for i in range(8)]] * 4, 8)))))(EmbQuantPack())),
    ("invariant", lambda: (lambda o: (o.run(([[float((i * 3) % 7) - 3.0 for i in range(8)]] * 4, 8)), o.cost())[1] <= 20000 and all(abs(a - b) < 1e-12 for a, b in zip(o.run(([[float((i * 3) % 7) - 3.0 for i in range(8)]] * 4, 8)), _ref(([[float((i * 3) % 7) - 3.0 for i in range(8)]] * 4, 8)))))(EmbQuantPack())),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
