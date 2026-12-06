import argparse
import os
import random
import sys
import time
from itertools import product

from problem1_hash_join import hash_join
from problem2_line_join import line_join, load_relation

ATOMS = [  # (relation index, attribute positions) using 0-based A1..A10 -> 0..9
    (0, (0, 1)), (1, (1, 2)), (2, (0, 2)),
    (3, (2, 3)), (4, (3, 4)), (5, (4, 5)), (6, (5, 6)),
    (7, (6, 7)), (8, (7, 8)), (9, (8, 9)),
]


def triangle_bag(r1, r2, r3, stats=None):
    #B0's relation T(A1,A2,A3) = (R1 ⋈ R2) ⋉ R3, using Problem 1's hash join.
    r12 = hash_join(r1, r2)                  # (a1, a2, a3) with (a1,a2) in R1, (a2,a3) in R2
    r3_set = set(r3)
    t = [(a1, a2, a3) for (a1, a2, a3) in r12 if (a1, a3) in r3_set]
    if stats is not None:
        stats["|R1 join R2|"] = len(r12)
        stats["|T| (triangles)"] = len(t)
    return t


def ghw_join(rels, stats=None):
   # Yield every answer (a1, ..., a10) of q. `rels` = [R1, ..., R10]
    r1, r2, r3, *tail = rels
    t0 = time.perf_counter()
    T = triangle_bag(r1, r2, r3, stats)
    if stats is not None:
        stats["bag time (s)"] = time.perf_counter() - t0

    # Bag path T - R4 - ... - R10, with T seen as binary ((a1, a2), a3).
    T_binary = [((a1, a2), a3) for (a1, a2, a3) in T]
    for row in line_join([T_binary] + tail):
        (a1, a2), *rest = row
        yield (a1, a2, *rest)


def reference_join(rels):
    #Independent check: left-to-right hash joins with no semijoin reduction.
    r1, r2, r3, *tail = rels
    current = triangle_bag(r1, r2, r3)
    for r in tail:
        current = hash_join(current, r)
    return current


def brute_force(rels, domain):
    #Try every assignment of A1..A10 over `domain` and keep those satisfying all atoms.
    sets = [set(r) for r in rels]
    return [a for a in product(domain, repeat=10)
            if all((a[i], a[j]) in sets[k] for k, (i, j) in ATOMS)]


def selftest(trials=25, seed=7):
    rng = random.Random(seed)
    domain = [0, 1, 2]
    for trial in range(trials):
        density = rng.uniform(0.4, 0.9)
        rels = [[(x, y) for x in domain for y in domain if rng.random() < density]
                for _ in range(10)]
        got = sorted(ghw_join(rels))
        want = brute_force(rels, domain)
        if got != want:
            print(f"selftest FAILED on trial {trial}")
            return False
    print(f"selftest OK: {trials} random instances match exhaustive search over {{0,1,2}}^10")
    return True


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("data_dir", nargs="?", default=os.path.join(here, "data", "problem7_triangle_tail"))
    p.add_argument("--out", default="problem7_ghw_output.txt")
    p.add_argument("--count-only", action="store_true")
    p.add_argument("--verify", action="store_true", help="compare with plain left-to-right hash joins")
    p.add_argument("--selftest", action="store_true", help="compare with exhaustive search on tiny inputs")
    args = p.parse_args()

    if args.selftest:
        sys.exit(0 if selftest() else 1)

    rels = [load_relation(os.path.join(args.data_dir, f"R{i}.txt")) for i in range(1, 11)]
    print("relation sizes:", [len(r) for r in rels])

    stats = {}
    t0 = time.perf_counter()
    count = 0
    if args.count_only:
        for _ in ghw_join(rels, stats):
            count += 1
    else:
        with open(args.out, "w") as f:
            for row in ghw_join(rels, stats):
                f.write(" ".join(map(str, row)) + "\n")
                count += 1
    total = time.perf_counter() - t0

    for k, v in stats.items():
        print(f"  {k}: {v:.4f}" if isinstance(v, float) else f"  {k}: {v}")
    print(f"OUT = {count} tuples, total time {total:.4f}s")
    if not args.count_only:
        print(f"written to {args.out}")

    if args.verify:
        ok = sorted(ghw_join(rels)) == sorted(reference_join(rels))
        print("verify:", "OK, matches plain hash joins" if ok else "MISMATCH")
        if not ok:
            sys.exit(1)


if __name__ == "__main__":
    main()
