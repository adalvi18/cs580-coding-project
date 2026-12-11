"""
Problem 7: run GenericJoin, GHW and FHW, check they agree, and time them.

Usage:
    python3 problem7_compare.py [DATA_DIR] [--runs 5] [--selftest] [--scaling]

--selftest  compares all three with exhaustive search on tiny random inputs
--scaling   runs two synthetic families that separate the asymptotic bounds:
            (a) |R1 ⋈ R2| = N^2 but no triangles  -> GHW pays N^2, FHW and GJ do not
            (b) a dead-end tail                    -> GJ pays ~N^3, GHW and FHW do not
"""

import argparse
import os
import random
import statistics
import sys
import time

from problem2_line_join import load_relation
from problem7_fhw import fhw_join
from problem7_generic_join import generic_join
from problem7_ghw import brute_force, ghw_join

ALGORITHMS = [("GenericJoin", generic_join), ("GHW", ghw_join), ("FHW", fhw_join)]


def run(fn, rels):
    t0 = time.perf_counter()
    rows = list(fn(rels))
    return rows, time.perf_counter() - t0


def selftest(trials=25, seed=11):
    rng = random.Random(seed)
    domain = [0, 1, 2]
    for trial in range(trials):
        density = rng.uniform(0.4, 0.9)
        rels = [[(x, y) for x in domain for y in domain if rng.random() < density]
                for _ in range(10)]
        want = brute_force(rels, domain)
        for name, fn in ALGORITHMS:
            if sorted(fn(rels)) != want:
                print(f"selftest FAILED: {name} on trial {trial}")
                return False
    print(f"selftest OK: all 3 algorithms match exhaustive search on {trials} random instances")
    return True


def wide_no_triangles(n):
    """(a) R1 ⋈ R2 has n^2 tuples, R3 kills all of them. Tail = identity chains."""
    r1 = [(i, 0) for i in range(1, n + 1)]
    r2 = [(0, j) for j in range(1, n + 1)]
    r3 = [(i, n + i) for i in range(1, n + 1)]        # A3 values never produced by R2
    tail = [[(i, i) for i in range(n)] for _ in range(7)]
    return [r1, r2, r3] + tail


def dead_end_tail(s):
    """(b) One triangle, R4..R9 complete bipartite on s values (s^2 tuples), R10 never matches."""
    tri = [[(0, 0)], [(0, 0)], [(0, 0)]]
    grid = [(x, y) for x in range(s) for y in range(s)]
    tail = [list(grid) for _ in range(6)] + [[(10**6 + i, i) for i in range(s * s)]]
    return tri + tail


def scaling():
    print("\n(a) |R1 join R2| = N^2, no triangles (OUT = 0)")
    print(f"{'N':>6} " + " ".join(f"{name:>12}" for name, _ in ALGORITHMS))
    for n in [250, 500, 1000, 2000]:
        rels = wide_no_triangles(n)
        times = [run(fn, rels)[1] for _, fn in ALGORITHMS]
        print(f"{n:>6} " + " ".join(f"{t:>11.4f}s" for t in times))

    print("\n(b) dead-end tail: R4..R9 complete bipartite on s values, R10 never matches (OUT = 0)")
    print(f"{'N=s^2':>6} " + " ".join(f"{name:>12}" for name, _ in ALGORITHMS) + "   GJ partial tuples")
    for s in [8, 12, 16]:
        rels = dead_end_tail(s)
        times = [run(fn, rels)[1] for _, fn in ALGORITHMS]
        stats = {}
        list(generic_join(rels, stats))
        print(f"{s * s:>6} " + " ".join(f"{t:>11.4f}s" for t in times)
              + f"   {stats['partial tuples visited']}")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("data_dir", nargs="?", default=os.path.join(here, "data", "problem7_triangle_tail"))
    p.add_argument("--runs", type=int, default=5)
    p.add_argument("--selftest", action="store_true")
    p.add_argument("--scaling", action="store_true")
    args = p.parse_args()

    if args.selftest and not selftest():
        sys.exit(1)

    rels = [load_relation(os.path.join(args.data_dir, f"R{i}.txt")) for i in range(1, 11)]
    print("relation sizes:", [len(r) for r in rels])

    results = {}
    print(f"\n{'algorithm':>12} {'OUT':>6} {'median':>10} {'min':>10} {'max':>10}   ({args.runs} runs)")
    for name, fn in ALGORITHMS:
        times = []
        for _ in range(args.runs):
            rows, t = run(fn, rels)
            times.append(t)
        results[name] = sorted(rows)
        print(f"{name:>12} {len(rows):>6} {statistics.median(times) * 1000:>8.2f}ms"
              f" {min(times) * 1000:>8.2f}ms {max(times) * 1000:>8.2f}ms")

    same = all(r == results["GHW"] for r in results.values())
    print("all three return the same answers:", same)
    if not same:
        sys.exit(1)

    for name, fn in [("GenericJoin", generic_join), ("GHW", ghw_join), ("FHW", fhw_join)]:
        stats = {}
        list(fn(rels, stats))
        print(f"  {name}: " + ", ".join(f"{k} = {v:.4f}" if isinstance(v, float) else f"{k} = {v}"
                                        for k, v in stats.items()))

    if args.scaling:
        scaling()


if __name__ == "__main__":
    main()
