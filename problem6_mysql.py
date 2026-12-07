# Problem 6: compare MySQL with the two Python joins.
import os
import time
from getpass import getpass
import mysql.connector
from problem2_line_join import load_relation, line_join
from problem3_iterative_join import iterative_line_join

QUERY = """SELECT R1.A1, R1.A2, R2.A3, R3.A4, R4.A5
FROM R1
JOIN R2 ON R1.A2 = R2.A2
JOIN R3 ON R2.A3 = R3.A3
JOIN R4 ON R3.A4 = R4.A4"""


def main():
    folder = os.path.join(os.path.dirname(__file__), 'data', 'problem5_selective_4line')
    relations = [load_relation(os.path.join(folder, f'R{i}.txt')) for i in range(1, 5)]
    conn = mysql.connector.connect(host='localhost', user=input('MySQL user: ') or 'root',
                                   password=getpass('MySQL password: '))
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS cs580_project")
    cursor.execute("USE cs580_project")
    # Temporary tables disappear when the connection closes.
    for i in range(1, 5):
        cursor.execute(f'CREATE TEMPORARY TABLE R{i} (A{i} BIGINT, A{i+1} BIGINT)')
        cursor.executemany(f'INSERT INTO R{i} VALUES (%s, %s)', relations[i-1])
    conn.commit()

    start = time.perf_counter()
    result2 = list(line_join(relations))
    time2 = time.perf_counter() - start
    start = time.perf_counter()
    result3 = iterative_line_join(relations)
    time3 = time.perf_counter() - start
    start = time.perf_counter()
    cursor.execute(QUERY)
    result_sql = cursor.fetchall()
    time_sql = time.perf_counter() - start

    print('MySQL output:', len(result_sql))
    print('Same results:', sorted(result_sql) == sorted(result2) == sorted(result3))
    print(f'Problem 2 time: {time2:.6f} seconds')
    print(f'Problem 3 time: {time3:.6f} seconds')
    print(f'MySQL time: {time_sql:.6f} seconds')
    d2, d3 = abs(time_sql-time2), abs(time_sql-time3)
    print('MySQL closer to:', 'Problem 2' if d2 < d3 else 'Problem 3' if d3 < d2 else 'Both equally')
    cursor.execute('EXPLAIN ' + QUERY)
    print('MySQL execution plan:')
    for row in cursor.fetchall():
        print(row)
    cursor.close()
    conn.close()


if __name__ == '__main__':
    main()
