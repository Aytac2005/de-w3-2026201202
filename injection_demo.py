from sqlalchemy import create_engine, text

eng = create_engine("duckdb:///w3.duckdb")


def search_bad(name):
    # ZƏİF: sətir birləşdirmə
    sql = f"SELECT * FROM dim_branch WHERE branch_name = '{name}'"
    print("Sorğu:", sql)
    with eng.connect() as c:
        return c.exec_driver_sql(sql).fetchall()


def search_good(name):
    # TƏHLÜKƏSİZ: parametrli sorğu
    with eng.connect() as c:
        return c.execute(
            text("SELECT * FROM dim_branch WHERE branch_name = :n"),
            {"n": name},
        ).fetchall()


normal = "Nəsimi"
evil = "x' OR '1'='1"

print("=== Normal giriş ===")
print("zəif  :", search_bad(normal))
print("düzgün:", search_good(normal))

print("\n=== Hücum girişi:", evil, "===")
print("zəif  :", search_bad(evil))
print("düzgün:", search_good(evil))