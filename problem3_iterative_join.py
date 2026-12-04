import argparse
import sys
import time

from problem1_hash_join import hash_join
from problem2_line_join import line_join, load_relation, relation_files_in


def iterative_line_join(rels, stats=None):
    if not rels:
        return []
    current = [tuple(t) for t in rels[0]]          # R1-1 = R1
    for i in range(1, len(rels)):
        t0 = time.perf_counter()
        current = hash_join(current, rels[i])      # R1-(i+1) = R1-i ⋈ R_{i+1}
        if stats is not None:
            stats.append((f"R1-{i + 1}", len(current), time.perf_counter() - t0))
        if not current:                            # empty: later joins stay empty
            break
    return current


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("data_dir", nargs="?")
    p.add_argument("--files", nargs="+", help="relation files in join order, instead of DATA_DIR")
    p.add_argument("--out", help="write output tuples here (default: problem3_output.txt)")
    p.add_argument("--count-only", action="store_true", help="count the output without writing it")
    p.add_argument("--verify", action="store_true", help="check against Problem 2's Yannakakis join")
    args = p.parse_args()

    if args.files:
        files = args.files
    elif args.data_dir:
        files = relation_files_in(args.data_dir)
    else:
        p.error("give DATA_DIR or --files")

    rels = [load_relation(f) for f in files]
    k = len(rels)
    print(f"{k} relations, attributes A1..A{k + 1}, sizes {[len(r) for r in rels]}")

    stats = []
    t0 = time.perf_counter()
    result = iterative_line_join(rels, stats)
    elapsed = time.perf_counter() - t0

    print("intermediate results:")
    for name, size, secs in stats:
        print(f"  {name:>6}: {size:>10} tuples  ({secs:.3f}s)")
    if len(stats) < k - 1:
        print("  (stopped early: an intermediate result was empty)")
    print(f"OUT = {len(result)} tuples in {elapsed:.3f}s")

    if not args.count_only:
        out_path = args.out or "problem3_output.txt"
        with open(out_path, "w") as f:
            for t in result:
                f.write(" ".join(map(str, t)) + "\n")
        print(f"written to {out_path}")

    if args.verify:
        ok = sorted(result) == sorted(line_join(rels))
        print("verify:", "OK, matches Problem 2's join" if ok else "MISMATCH")
        if not ok:
            sys.exit(1)


if __name__ == "__main__":
    main()
