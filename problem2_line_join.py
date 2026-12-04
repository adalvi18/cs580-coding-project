import argparse
import os
import random
import re
import sys
import time
from collections import defaultdict
from itertools import product


# ---------------------------------------------------------------- loading

def load_relation(path):
    """Return the relation in `path` as a list of distinct (int, int) tuples."""
    seen = set()
    out = []
    with open(path) as f:
        for lineno, line in enumerate(f, 1):
            parts = line.split()
            if not parts:
                continue
            if len(parts) != 2:
                raise ValueError(f"{path}:{lineno}: expected 2 integers, got {line!r}")
            t = (int(parts[0]), int(parts[1]))
            if t not in seen:
                seen.add(t)
                out.append(t)
    return out


def relation_files_in(data_dir):
    """R1.txt, R2.txt, ... in numeric order (R10 after R9), requiring no gaps."""
    nums = sorted(int(m.group(1)) for name in os.listdir(data_dir)
                  if (m := re.fullmatch(r"R(\d+)\.txt", name)))
    if not nums or nums != list(range(1, len(nums) + 1)):
        raise ValueError(f"{data_dir}: expected R1.txt .. Rm.txt with no gaps, found {nums}")
    return [os.path.join(data_dir, f"R{i}.txt") for i in nums]


# ---------------------------------------------------------------- algorithm

def semijoin_reduce(rels):
    """Full reducer for a path: backward pass then forward pass. Returns new lists."""
    rels = [list(r) for r in rels]
    m = len(rels)

    # Backward: R_i := R_i ⋉ R_{i+1}  (join attribute = 2nd col of R_i, 1st col of R_{i+1})
    for i in range(m - 2, -1, -1):
        keys = {x for (x, _) in rels[i + 1]}
        rels[i] = [t for t in rels[i] if t[1] in keys]

    # Forward: R_i := R_i ⋉ R_{i-1}  (join attribute = 1st col of R_i, 2nd col of R_{i-1})
    for i in range(1, m):
        keys = {y for (_, y) in rels[i - 1]}
        rels[i] = [t for t in rels[i] if t[0] in keys]

    return rels


def line_join(rels):
    """Yield every output tuple (a1, ..., a_{m+1}) of the line join of `rels`."""
    m = len(rels)
    if m == 0:
        return
    rels = semijoin_reduce(rels)

    # index[i][x] = list of y with (x, y) in R_{i+1}, for relations 2..m
    index = [None] * m
    for i in range(1, m):
        h = defaultdict(list)
        for (x, y) in rels[i]:
            h[x].append(y)
        index[i] = h

    # Iterative DFS. `path` is the current partial tuple (a1..a_{d+1}),
    # stack[d] is an iterator over the candidates for the next attribute.
    for (a1, a2) in rels[0]:
        if m == 1:
            yield (a1, a2)
            continue
        path = [a1, a2]
        stack = [iter(index[1][a2])]
        while stack:
            nxt = next(stack[-1], None)
            if nxt is None:            # exhausted this level: backtrack
                stack.pop()
                path.pop()
                continue
            path.append(nxt)
            if len(path) == m + 1:     # full tuple
                yield tuple(path)
                path.pop()
            else:                      # go one relation deeper
                stack.append(iter(index[len(path) - 1][nxt]))


def naive_line_join(rels):
    """Reference implementation: join left to right with no semijoin pruning."""
    partial = [tuple(t) for t in rels[0]]
    for r in rels[1:]:
        h = defaultdict(list)
        for (x, y) in r:
            h[x].append(y)
        partial = [p + (y,) for p in partial for y in h.get(p[-1], ())]
    return partial


# ---------------------------------------------------------------- testing

def selftest(trials=300, seed=580):
    """Compare line_join against the naive join on random instances, m = 1..10."""
    rng = random.Random(seed)
    for trial in range(trials):
        m = rng.randint(1, 10)
        dom = rng.randint(1, 8)
        n = rng.randint(0, 15)
        rels = []
        for _ in range(m):
            r = {(rng.randint(-dom, dom), rng.randint(-dom, dom)) for _ in range(n)}
            rels.append(list(r))
        got = sorted(line_join(rels))
        want = sorted(naive_line_join(rels))
        if got != want:
            print(f"selftest FAILED on trial {trial} (m={m})")
            return False
    # Edge cases: empty relation in the middle, and one with no matches at all.
    assert list(line_join([[(1, 2)], [], [(3, 4)]])) == []
    assert list(line_join([[(1, 2)], [(5, 6)]])) == []
    print(f"selftest OK: {trials} random instances (1-10 relations) match the naive join")
    return True


# ---------------------------------------------------------------- main

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("data_dir", nargs="?")
    p.add_argument("--files", nargs="+", help="relation files in join order, instead of DATA_DIR")
    p.add_argument("--out", help="write output tuples here (default: problem2_output.txt)")
    p.add_argument("--count-only", action="store_true", help="count the output without writing it")
    p.add_argument("--verify", action="store_true", help="check against the naive join (may be slow)")
    p.add_argument("--selftest", action="store_true", help="run randomized correctness tests")
    args = p.parse_args()

    if args.selftest:
        sys.exit(0 if selftest() else 1)

    if args.files:
        files = args.files
    elif args.data_dir:
        files = relation_files_in(args.data_dir)
    else:
        p.error("give DATA_DIR, --files, or --selftest")
    if len(files) > 10:
        print(f"note: {len(files)} relations (the assignment assumes at most 10)")

    rels = [load_relation(f) for f in files]
    m = len(rels)
    print(f"{m} relations, attributes A1..A{m + 1}")
    print("sizes before reduction:", [len(r) for r in rels])
    print("sizes after reduction: ", [len(r) for r in semijoin_reduce(rels)])

    t0 = time.perf_counter()
    if args.count_only:
        count = sum(1 for _ in line_join(rels))
        sample = []
    else:
        out_path = args.out or "problem2_output.txt"
        count = 0
        sample = []
        with open(out_path, "w") as f:
            for t in line_join(rels):
                f.write(" ".join(map(str, t)) + "\n")
                if count < 5:
                    sample.append(t)
                count += 1
    elapsed = time.perf_counter() - t0

    print(f"OUT = {count} tuples in {elapsed:.3f}s")
    if not args.count_only:
        print(f"written to {out_path}")
        for t in sample:
            print("  ", *t)

    if args.verify:
        want = sorted(naive_line_join(rels))
        got = sorted(line_join(rels))
        print("verify:", "OK, matches the naive join" if got == want else "MISMATCH")
        if got != want:
            sys.exit(1)


if __name__ == "__main__":
    main()
