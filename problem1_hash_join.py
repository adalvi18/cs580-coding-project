import argparse
import os
import sys
from collections import defaultdict


def load_relation(path):
    seen = set()
    tuples = []
    with open(path) as f:
        for lineno, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) != 2:
                raise ValueError(f"{path}:{lineno}: expected 2 integers, got {line!r}")
            t = (int(parts[0]), int(parts[1]))
            if t not in seen:
                seen.add(t)
                tuples.append(t)
    return tuples


def hash_join(r1, r2):
    """Join r1 and r2 on (last column of r1) = (first column of r2).

    For Problem 1, r1 holds pairs (a, b), so this is R1(A, B) ⋈ R2(B, C).
    r1 may also hold longer tuples (a1, ..., aj); Problem 3 relies on this
    to join an intermediate result with the next relation in the line.
    """
    # Build: hash R2 on its B attribute (first column).
    h = defaultdict(list)
    for (b, c) in r2:
        h[b].append((b, c))

    # Probe: scan R1 and look up each tuple's B value (its last column).
    result = []
    for t in r1:
        for (_, c) in h.get(t[-1], ()):  # .get avoids inserting empty keys
            result.append(t + (c,))
    return result


def nested_loop_join(r1, r2):
    """Brute-force reference: compare every pair. Used only to check the hash join."""
    return [(a, b1, c) for (a, b1) in r1 for (b2, c) in r2 if b1 == b2]


def main():
    default_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "problem1_hash_join")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("data_dir", nargs="?", default=default_dir)
    p.add_argument("--out", default="problem1_output.txt", help="where to write the join result")
    p.add_argument("--verify", action="store_true", help="also check against a nested-loop join")
    args = p.parse_args()

    r1 = load_relation(os.path.join(args.data_dir, "R1.txt"))
    r2 = load_relation(os.path.join(args.data_dir, "R2.txt"))
    print(f"|R1| = {len(r1)}, |R2| = {len(r2)}")

    result = hash_join(r1, r2)
    result.sort()

    with open(args.out, "w") as f:
        for (a, b, c) in result:
            f.write(f"{a} {b} {c}\n")

    print(f"|q| = {len(result)} tuples, written to {args.out}")
    print("first 10 results (A B C):")
    for t in result[:10]:
        print("  ", *t)

    if args.verify:
        expected = sorted(nested_loop_join(r1, r2))
        if expected == result:
            print("verify: OK, hash join matches nested-loop join")
        else:
            print("verify: MISMATCH")
            sys.exit(1)


if __name__ == "__main__":
    main()
