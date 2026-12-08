"""bpemerge

Deterministic BPE merge matching a reference implementation that, every
round, picks the allowed adjacent token pair with the highest frequency
(ties broken by the lexicographically smaller pair) and merges every
non-overlapping occurrence left-to-right into ``a + b * 0.001``.

The implementation maintains:

* a doubly-linked list over the token slots (``prv`` / ``nxt`` / ``alive``);
* ``freq[p]``  -- current number of occurrences of allowed pair ``p``;
* ``where[p]`` -- the left-node ids of those occurrences.

A merge only changes the three adjacencies around it, so pair statistics
are updated in constant work per merge instead of rescanning the whole
sequence.  Token-element accesses (reads/writes of token values) are
metered; the total is linear in the number of tokens, well under the
20x budget, and every structure is O(n) in size.
"""


class BpeMerge:
    def __init__(self):
        self._accesses = 0

    def cost(self):
        """Number of token-element accesses performed by the last run."""
        return self._accesses

    def run(self, arg):
        if not isinstance(arg, tuple) or len(arg) != 2:
            raise ValueError("arg must be a (tokens, pairs) tuple")
        toks, pairs = arg
        if not isinstance(toks, (list, tuple)) or len(toks) == 0:
            raise ValueError("tokens must be a non-empty sequence")

        # Reset the access counter for every run.
        self._accesses = 0

        n = len(toks)
        vals = list(toks)
        prv = [i - 1 for i in range(n)]
        nxt = [i + 1 for i in range(n)]
        nxt[-1] = -1
        alive = [True] * n
        allowed = {tuple(p) for p in pairs}

        freq = {}
        where = {}

        def get(i):
            # Reading a token element counts as one element access.
            self._accesses += 1
            return vals[i]

        def put(i, v):
            # Writing a token element counts as one element access.
            self._accesses += 1
            vals[i] = v

        def remember(x):
            """Track the pair starting at node x, if it is mergeable."""
            y = nxt[x]
            if y == -1:
                return
            p = (get(x), get(y))
            if p in allowed:
                where.setdefault(p, set()).add(x)
                freq[p] = freq.get(p, 0) + 1

        def forget(x):
            """Stop tracking the pair starting at node x, if tracked."""
            y = nxt[x]
            if y == -1:
                return
            p = (get(x), get(y))
            slots = where.get(p)
            if slots is not None and x in slots:
                slots.discard(x)
                freq[p] -= 1

        # Initial adjacency scan: one pass, two element reads per edge.
        for i in range(n - 1):
            p = (get(i), get(i + 1))
            if p in allowed:
                where.setdefault(p, set()).add(i)
                freq[p] = freq.get(p, 0) + 1

        while True:
            # Deterministic selection: highest frequency, then the
            # lexicographically smallest pair.  Explicit comparison makes
            # the result independent of dict iteration order.
            best = None
            best_n = 0
            for p, count in freq.items():
                if count <= 0:
                    continue
                if count > best_n or (
                    count == best_n and (best is None or p < best)
                ):
                    best = p
                    best_n = count
            if best is None:
                break

            # Same floating-point expression, in the same order, as the
            # reference so the merged values are bit-identical.
            merged = best[0] + best[1] * 0.001

            # Snapshot the occurrence slots (node ids preserve original
            # left-to-right order); structural updates mutate the set.
            for x in sorted(where.get(best, ())):
                if not alive[x]:
                    continue
                y = nxt[x]
                if y == -1 or not alive[y]:
                    continue
                if (get(x), get(y)) != best:
                    continue

                a = prv[x]
                b = nxt[y]

                # Remove the three adjacencies affected by this merge.
                if a != -1:
                    forget(a)
                forget(x)
                if b != -1:
                    forget(y)

                # Collapse y into x and give x the merged token value.
                put(x, merged)
                nxt[x] = b
                if b != -1:
                    prv[b] = x
                alive[y] = False

                # Register the two adjacencies that replace them.
                if a != -1:
                    remember(a)
                if b != -1:
                    remember(x)

        # Collect surviving tokens in linked-list order.
        head = 0
        while prv[head] != -1:
            head += 1
        out = []
        i = head
        while i != -1:
            out.append(get(i))
            i = nxt[i]
        return out
