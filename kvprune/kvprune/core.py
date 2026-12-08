"""kvprune — deterministic top-k KV cache pruning.

The retained set must be exactly the first ``keep`` indices under the
ordering ``(-score, index)`` (score descending, smaller index wins ties),
independent of any hash/random ordering.  A bounded min-heap gives that
result deterministically while touching every score exactly once.
"""

import heapq


class KvPrune:
    def __init__(self):
        self._cost = 0

    def run(self, arg):
        # Counter is per-run: number of accesses to score elements.
        self._cost = 0

        if not isinstance(arg, tuple) or len(arg) != 2:
            raise ValueError("arg must be a (scores, keep) tuple")
        scores, keep = arg
        if not isinstance(scores, (list, tuple)) or len(scores) == 0:
            raise ValueError("scores must be a non-empty sequence")
        if isinstance(keep, bool) or not isinstance(keep, int):
            raise ValueError("keep must be an int")
        n = len(scores)
        if keep < 0 or keep > n:
            raise ValueError("keep out of range")
        if keep == 0:
            return []

        # Min-heap holding the best `keep` entries.  An entry is
        # (score, -index), so tuple ordering is exactly (score desc,
        # index asc): the heap root is the worst retained item — lowest
        # score, and on equal scores the largest index.  A candidate
        # replaces the root only when it is strictly better, which makes
        # the selection deterministic and tie-stable.
        heap = []
        for i in range(n):
            score = scores[i]
            self._cost += 1  # exactly one element access per item
            entry = (score, -i)
            if len(heap) < keep:
                heapq.heappush(heap, entry)
            elif entry > heap[0]:
                heapq.heapreplace(heap, entry)

        return [float(index) for index in sorted(-neg_index for _, neg_index in heap)]

    def cost(self):
        return self._cost
