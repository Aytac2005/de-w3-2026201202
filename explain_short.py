import re
import sys
import duckdb

tag = sys.argv[1]
con = duckdb.connect("w3.duckdb")
sql = open("queries/05f_explain.sql", encoding="utf-8").read()
plan = con.execute(sql).fetchall()[0][1]

with open(f"explain_{tag}.txt", "w", encoding="utf-8") as f:
    f.write(plan)

m = re.search(r"Total Time:\s*([\d.]+)", plan)
print("Total Time:", m.group(1) + " san" if m else "(tapılmadı)")
print("Planda INDEX var:", "INDEX" in plan.upper())
print("Tam plan faylda: explain_" + tag + ".txt")