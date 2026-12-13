import sys
import pandas as pd
from sqlalchemy import create_engine, text

ID = int(sys.argv[1])
dom = sys.argv[2]
eng = create_engine("duckdb:///w3.duckdb")


def rd(n):
    return pd.read_csv(f"{dom}{n}{ID}.csv")


people = rd("people")
items = rd("items")
events = rd("events")
changes = rd("changes")

with eng.begin() as c:
    for stmt in open("schema.sql", encoding="utf-8").read().split(";"):
        if stmt.strip():
            c.execute(text(stmt))

    c.execute(text("""
        INSERT INTO dim_date
        SELECT CAST(strftime(d, '%Y%m%d') AS INTEGER), d,
               year(d), month(d), quarter(d), dayofweek(d)
        FROM (SELECT CAST(range AS DATE) AS d
              FROM range(DATE '2026-01-01', DATE '2027-01-01', INTERVAL 1 DAY))
    """))

    br = sorted(events.branch.unique())
    c.execute(text("INSERT INTO dim_branch VALUES (:k, :n)"),
              [{"k": i + 1, "n": b} for i, b in enumerate(br)])

    c.execute(text("INSERT INTO dim_item VALUES (:k, :k, :t, :c, :p)"),
              [{"k": int(r.item_id), "t": r.title, "c": r.category, "p": float(r.price)}
               for r in items.itertuples()])

    ch = (changes.sort_values(["person_id", "changed_at"])
                 .drop_duplicates(["person_id", "changed_at"], keep="last"))
    chg = {pid: g for pid, g in ch.groupby("person_id")}

    rows = []
    key = 1
    for p in people.itertuples():
        cur = dict(branch=p.branch, plan=p.plan, start="2026-01-01")
        if p.person_id in chg:
            for x in chg[p.person_id].itertuples():
                rows.append((key, int(p.person_id), p.name, cur["branch"], cur["plan"],
                             cur["start"], x.changed_at, False))
                key += 1
                cur = dict(branch=x.new_branch, plan=x.new_plan, start=x.changed_at)
        rows.append((key, int(p.person_id), p.name, cur["branch"], cur["plan"],
                     cur["start"], "9999-12-31", True))
        key += 1

    c.execute(text("INSERT INTO dim_person VALUES (:a,:b,:c,:d,:e,:f,:g,:h)"),
              [dict(zip("abcdefgh", r)) for r in rows])

    events.to_sql("stg_events", c, index=False, if_exists="replace")
    c.execute(text("""
        INSERT INTO fact_event
        SELECT e.event_id, dp.person_key, e.item_id, b.branch_key,
               CAST(strftime(CAST(e.event_date AS DATE), '%Y%m%d') AS INTEGER),
               e.quantity, e.quantity * i.price
        FROM stg_events e
        JOIN dim_person dp ON dp.person_id = e.person_id
             AND CAST(e.event_date AS DATE) >= dp.valid_from
             AND CAST(e.event_date AS DATE) < dp.valid_to
        JOIN dim_branch b ON b.branch_name = e.branch
        JOIN dim_item i ON i.item_id = e.item_id
    """))

    for t in ["dim_date", "dim_branch", "dim_item", "dim_person", "fact_event"]:
        print(t, c.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar())