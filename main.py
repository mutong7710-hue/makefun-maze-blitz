"""64-Maze Blitz solver.

Reads a batch of mazes from the single file in /input and writes one answer
per maze to the matching file in /output: the fewest 4-directional steps
from S to E, or -1 when E is unreachable.

Method: bidirectional breadth-first search where each frontier is a Python
big integer used as a bitset over the wall-padded grid. Expanding a whole
frontier is four shifts and a mask, all in C, so a layer costs microseconds
even on a 120x120 grid. The smaller frontier expands next, which keeps the
layer count near half the answer on corridor mazes.
"""

import os
import sys

# '#' -> '0' (wall), '.', 'S', 'E' -> '1' (open), for int(..., 2) bit packing.
_TRANS = bytes.maketrans(b"#.SE", b"0111")


def solve(data):
    toks = data.split()
    if not toks:
        return ""
    t = int(toks[0])
    pos = 1
    out = []
    for _ in range(t):
        r = int(toks[pos])
        c = int(toks[pos + 1])
        pos += 2
        w = c + 2  # padded width: one wall column on each side
        open_bits = 0
        start = target = -1
        for i in range(r):
            row = toks[pos]
            pos += 1
            base = (i + 1) * w + 1
            # Reversed so column j lands on bit base + j.
            open_bits |= int(row.translate(_TRANS)[::-1], 2) << base
            s = row.find(83)  # 'S'
            if s >= 0:
                start = base + s
            e = row.find(69)  # 'E'
            if e >= 0:
                target = base + e

        fa = 1 << start
        fb = 1 << target
        va = fa
        vb = fb
        na = nb = 1  # frontier sizes, cached to pick the smaller side
        da = db = 0
        ans = -1
        while fa and fb:
            if na <= nb:
                da += 1
                fa = ((fa << 1) | (fa >> 1) | (fa << w) | (fa >> w)) & open_bits & ~va
                if fa & vb:
                    ans = da + db
                    break
                va |= fa
                na = fa.bit_count()
            else:
                db += 1
                fb = ((fb << 1) | (fb >> 1) | (fb << w) | (fb >> w)) & open_bits & ~vb
                if fb & va:
                    ans = da + db
                    break
                vb |= fb
                nb = fb.bit_count()
        out.append(str(ans))
    return "\n".join(out) + "\n"


def main():
    inputs = []
    if os.path.isdir("/input"):
        inputs = [n for n in os.listdir("/input") if n.endswith(".in")]
    if inputs:
        name = inputs[0]
        with open(os.path.join("/input", name), "rb") as f:
            data = f.read()
        os.makedirs("/output", exist_ok=True)
        out_name = name[:-3] + ".out"
        with open(os.path.join("/output", out_name), "w") as f:
            f.write(solve(data))
    else:
        # Local sample check only; grading always mounts /input.
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
