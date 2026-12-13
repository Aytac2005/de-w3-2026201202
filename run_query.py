import sys
import time
import duckdb

con = duckdb.connect("w3.duckdb")
sql = open(sys.argv[1], encoding="utf-8").read()

for stmt in [s for s in sql.split(";") if s.strip()]:
    t0 = time.time()
    cur = con.execute(stmt)
    rows = cur.fetchall()
    dt = time.time() - t0
    if cur.description:
        print("\t".join(d[0] for d in cur.description))
    for r in rows[:10]:
        print("\t".join(str(x) for x in r))
    print(f"-- {len(rows)} sətir, {dt:.4f} san")