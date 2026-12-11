

import argparse
import os
import time
from collections import defaultdict

from problem2_line_join import load_relation

EMPTY = frozenset()


def index_first(rel):
    """x -> set of y with (x, y) in rel."""
    h = defaultdict(set)
    for (x, y) in rel:
        h[x].add(y)
    return h


def intersect(*sets):
    """Intersection that iterates over the smallest set and probes the rest."""
    smallest = min(sets, key=len)
    others = [s for s in sets if s is not smallest]
    return [v for v in smallest if all(v in s for s in others)]


def generic_join(rels, stats=None):
    """Yield every answer (a1, ..., a10) of q. `rels` = [R1, ..., R10]."""
    idx = [index_first(r) for r in rels]               # idx[i] = index of R_{i+1} on its first column
    first = [set(h) for h in idx]                      # pi_first R_{i+1}
    nodes = [0] * 11                                   # partial tuples visited at each depth

    # A1: R1(A1,.) and R3(A1,.)
    for a1 in intersect(first[0], first[2]):
        nodes[1] += 1
        # A2: R1(a1, A2) and R2(A2, .)
        for a2 in intersect(idx[0].get(a1, EMPTY), first[1]):
            nodes[2] += 1
            # A3: R2(a2, A3), R3(a1, A3) and R4(A3, .)
            for a3 in intersect(idx[1].get(a2, EMPTY), idx[2].get(a1, EMPTY), first[3]):
                nodes[3] += 1
                yield from _tail(idx, first, [a1, a2, a3], nodes)

    if stats is not None:
        stats["partial tuples visited"] = sum(nodes)


def _tail(idx, first, prefix, nodes):
    """Extend (a1, ..., a_k) through A_{k+1}, ..., A10 (the R4..R10 path)."""
    k = len(prefix)                                    # next attribute is A_{k+1}
    rel = k                                            # R_{k+1} is rels[k]: (A_k, A_{k+1})
    candidates = idx[rel].get(prefix[-1], EMPTY)
    if k == 9:                                         # A10: only R10 contains it
        for a in candidates:
            nodes[10] += 1
            yield tuple(prefix) + (a,)
        return
    for a in intersect(candidates, first[rel + 1]):    # also must start a tuple of R_{k+2}
        nodes[k + 1] += 1
        prefix.append(a)
        yield from _tail(idx, first, prefix, nodes)
        prefix.pop()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("data_dir", nargs="?", default=os.path.join(here, "data", "problem7_triangle_tail"))
    p.add_argument("--out", default="problem7_generic_join_output.txt")
    p.add_argument("--count-only", action="store_true")
    args = p.parse_args()

    rels = [load_relation(os.path.join(args.data_dir, f"R{i}.txt")) for i in range(1, 11)]
    print("relation sizes:", [len(r) for r in rels])

    stats = {}
    t0 = time.perf_counter()
    rows = list(generic_join(rels, stats))
    elapsed = time.perf_counter() - t0
    print(f"  partial tuples visited: {stats['partial tuples visited']}")
    print(f"OUT = {len(rows)} tuples, total time {elapsed:.4f}s")
    if not args.count_only:
        with open(args.out, "w") as f:
            for row in rows:
                f.write(" ".join(map(str, row)) + "\n")
        print(f"written to {args.out}")


if __name__ == "__main__":
    main()
