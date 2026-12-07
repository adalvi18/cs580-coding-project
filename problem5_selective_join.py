# Problem 5: compare the two line join algorithms.
import os
import time
from problem2_line_join import load_relation, line_join, semijoin_reduce
from problem3_iterative_join import iterative_line_join


def main():
    folder = os.path.join(os.path.dirname(__file__), "data", "problem5_selective_4line")
    relations = [load_relation(os.path.join(folder, f"R{i}.txt")) for i in range(1, 5)]
    print("Input sizes:", [len(r) for r in relations])
    print("Reduced sizes:", [len(r) for r in semijoin_reduce(relations)])

    start = time.perf_counter()
    result2 = list(line_join(relations))
    time2 = time.perf_counter() - start

    stats = []
    start = time.perf_counter()
    result3 = iterative_line_join(relations, stats)
    time3 = time.perf_counter() - start

    print("Problem 2 output:", len(result2))
    print("Problem 3 output:", len(result3))
    print("Same results:", sorted(result2) == sorted(result3))
    print(f"Problem 2 time: {time2:.6f} seconds")
    print(f"Problem 3 time: {time3:.6f} seconds")
    for name, size, elapsed in stats:
        print(name, size, "tuples")
    print("First five answers:", sorted(result2)[:5])


if __name__ == "__main__":
    main()
