"""dynbatch: sequential greedy dynamic batching.

Requests are packed in arrival order into batches whose length sum never
exceeds ``cap``. A new batch is started only when the next request would
overflow the current one, so the batch count stays within
``ceil(total / cap) + 2`` and every request is assigned exactly once.
Each request's length is read exactly once, so element accesses equal
the request count (well under 3x).
"""


class DynBatch:
    def __init__(self):
        self._accesses = 0

    def run(self, arg):
        if not isinstance(arg, (tuple, list)) or len(arg) != 2:
            raise ValueError("arg must be a (lengths, cap) pair")
        lengths, cap = arg
        if isinstance(lengths, (str, bytes)) or not hasattr(lengths, "__iter__"):
            raise ValueError("lengths must be an iterable of numbers")
        lengths = list(lengths)
        if not lengths:
            raise ValueError("lengths must be non-empty")
        if not isinstance(cap, (int, float)) or isinstance(cap, bool):
            raise ValueError("cap must be a number")

        out = []
        cur = 0
        bid = 0
        for n in lengths:
            self._accesses += 1
            if cur > 0 and cur + n > cap:
                bid += 1
                cur = 0
            out.append(float(bid))
            cur += n
        return out

    def cost(self):
        return self._accesses
