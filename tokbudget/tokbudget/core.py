"""tokbudget: short-first request selection under a token budget.

The required behaviour (see tests/test_core.py ``_ref``) is the
"shortest request first" greedy:

    order = sorted(range(n), key=lambda i: (lengths[i], i))
    for i in order:
        if used + lengths[i] <= budget:
            used += lengths[i]
            picked.append(i)
    return sorted(float(i) for i in picked)

Implementation notes for the resource constraints:

* Python's sort is stable and ``range(n)`` yields indices in ascending
  order, so sorting by the length alone reproduces the ``(length, i)``
  ordering exactly: equal lengths already arrive in index order.  The
  sort key therefore never materialises ``(length, index)`` tuples,
  keeping peak memory low.
* Every read of an element of ``lengths`` goes through ``_at`` and is
  counted.  The key phase reads each length once and the greedy pass
  reads each length at most once, so ``cost()`` is at most ``2n``
  (well under the ``4n`` element-access bound).
"""


class TokBudget:
    def __init__(self):
        # Element accesses performed by the most recent run().
        self._accesses = 0

    def run(self, arg):
        self._accesses = 0
        lengths, budget = self._parse_arg(arg)
        n = len(lengths)

        def sort_key(i):
            # One element read per sorted item (the key function is
            # invoked exactly once per item by sorted()).
            self._accesses += 1
            return lengths[i]

        # Stable sort over ascending indices => order by (length, index).
        order = sorted(range(n), key=sort_key)

        picked = []
        used = 0
        for i in order:
            # One element read per greedy examination.
            self._accesses += 1
            length = lengths[i]
            if used + length <= budget:
                used += length
                picked.append(i)

        # The order list (and its unselected index ints) is no longer
        # needed; dropping it before materialising the float result
        # keeps the peak traced memory small.
        del order

        picked.sort()
        return [float(i) for i in picked]

    def cost(self):
        """Number of ``lengths`` element accesses in the last run."""
        return self._accesses

    @staticmethod
    def _parse_arg(arg):
        # The public contract is a (lengths, budget) pair.  Reject the
        # obviously-wrong shapes (e.g. the bare string "bad" from the
        # type test) with ValueError instead of leaking TypeError.
        if isinstance(arg, (str, bytes)) or not isinstance(arg, (tuple, list)):
            raise ValueError("run() expects a (lengths, budget) pair")
        if len(arg) != 2:
            raise ValueError("run() expects a (lengths, budget) pair")

        lengths, budget = arg
        if isinstance(lengths, (str, bytes)):
            raise ValueError("lengths must be a non-empty sequence of numbers")
        try:
            n = len(lengths)
        except TypeError as exc:
            raise ValueError("lengths must be a sequence of numbers") from exc
        if n == 0:
            raise ValueError("lengths must not be empty")
        return lengths, budget
