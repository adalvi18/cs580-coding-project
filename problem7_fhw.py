

import argparse
import os
import time

from problem2_line_join import line_join, load_relation
from problem7_generic_join import EMPTY, index_first, intersect


def triangles_wcoj(r1, r2, r3, stats=None):
    """T(A1,A2,A3) = R1 ⋈ R2 ⋈ R3 by GenericJoin with order A1, A2, A3. O(N^1.5)."""
    i1, i2, i3 = index_first(r1), index_first(r2), index_first(r3)
    first2 = set(i2)
    t = []
    for a1 in intersect(set(i1), set(i3)):                        # A1 in R1 and R3
        for a2 in intersect(i1[a1], first2):                      # R1(a1, A2), R2(A2, .)
            for a3 in intersect(i2[a2], i3.get(a1, EMPTY)):       # R2(a2, A3), R3(a1, A3)
                t.append((a1, a2, a3))
    if stats is not None:
        stats["|T| (triangles)"] = len(t)
    return t


def fhw_join(rels, stats=None):
    """Yield every answer (a1, ..., a10) of q. `rels` = [R1, ..., R10]."""
    r1, r2, r3, *tail = rels
    t0 = time.perf_counter()
    T = triangles_wcoj(r1, r2, r3, stats)
    if stats is not None:
        stats["bag time (s)"] = time.perf_counter() - t0

    T_binary = [((a1, a2), a3) for (a1, a2, a3) in T]
    for row in line_join([T_binary] + tail):
        (a1, a2), *rest = row
        yield (a1, a2, *rest)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("data_dir", nargs="?", default=os.path.join(here, "data", "problem7_triangle_tail"))
    p.add_argument("--out", default="problem7_fhw_output.txt")
    p.add_argument("--count-only", action="store_true")
    args = p.parse_args()

    rels = [load_relation(os.path.join(args.data_dir, f"R{i}.txt")) for i in range(1, 11)]
    print("relation sizes:", [len(r) for r in rels])

    stats = {}
    t0 = time.perf_counter()
    rows = list(fhw_join(rels, stats))
    elapsed = time.perf_counter() - t0
    for k, v in stats.items():
        print(f"  {k}: {v:.4f}" if isinstance(v, float) else f"  {k}: {v}")
    print(f"OUT = {len(rows)} tuples, total time {elapsed:.4f}s")
    if not args.count_only:
        with open(args.out, "w") as f:
            for row in rows:
                f.write(" ".join(map(str, row)) + "\n")
        print(f"written to {args.out}")


if __name__ == "__main__":
    main()
