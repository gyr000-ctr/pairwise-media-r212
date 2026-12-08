"""embquant

Per-group (4 elements) affine quantization with compact bit packing.

Each group gets its own scale, so a long-tail magnitude in one group does
not inflate the quantization error of the other groups.  Codes are clamped
to the symmetric range [-levels, levels], which keeps the dequantization
error within half a step (group range / levels / 2), and are packed
back-to-back by bit width into a single integer per group.
"""


class EmbQuantPack:
    GROUP = 4

    def __init__(self):
        # Per-instance element-access counter; reset on every run().
        self._cost = 0

    def run(self, arg):
        if not isinstance(arg, (tuple, list)) or len(arg) != 2:
            raise ValueError("arg must be (vecs, bits)")
        vecs, bits = arg
        if not isinstance(vecs, list) or len(vecs) == 0:
            raise ValueError("vecs must be a non-empty list of vectors")

        levels = (1 << (bits - 1)) - 1
        mask = (1 << bits) - 1

        out = []
        accesses = 0

        for vec in vecs:
            n = len(vec)
            g = 0
            while g < n:
                end = g + self.GROUP
                if end > n:
                    end = n

                # Pass 1: group scale from the local absolute maximum.
                amax = 0.0
                for i in range(g, end):
                    a = abs(vec[i])
                    if a > amax:
                        amax = a
                    accesses += 1
                scale = amax / levels if amax else 1.0

                # Pass 2: quantize and compactly pack the codes.
                packed = 0
                shift = 0
                for i in range(g, end):
                    q = int(round(vec[i] / scale))
                    if q > levels:
                        q = levels
                    elif q < -levels:
                        q = -levels
                    packed |= (q & mask) << shift
                    shift += bits
                    accesses += 1

                out.append(float(packed))
                g = end

        self._cost = accesses
        return out

    def cost(self):
        return self._cost
