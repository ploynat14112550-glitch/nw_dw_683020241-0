import sys
from decimal import Decimal
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "northwind.duckdb"


def check(con, name, actual, expected):
    status = "PASS" if actual == expected else "FAIL"
    print(f"{status} {name}: actual={actual}, expected={expected}")
    return actual == expected


def main():
    con = duckdb.connect(str(DB_PATH), read_only=True)
    checks = []

    counts = {
        "stg_customers": (con.execute("select count(*) from main_staging.stg_customers").fetchone()[0], 29),
        "stg_employees": (con.execute("select count(*) from main_staging.stg_employees").fetchone()[0], 9),
        "stg_suppliers": (con.execute("select count(*) from main_staging.stg_suppliers").fetchone()[0], 10),
        "stg_shippers": (con.execute("select count(*) from main_staging.stg_shippers").fetchone()[0], 3),
        "stg_products": (con.execute("select count(*) from main_staging.stg_products").fetchone()[0], 45),
        "stg_orders": (con.execute("select count(*) from main_staging.stg_orders").fetchone()[0], 48),
        "stg_order_details": (con.execute("select count(*) from main_staging.stg_order_details").fetchone()[0], 58),
        "stg_legacy_orders": (con.execute("select count(*) from main_staging.stg_legacy_orders").fetchone()[0], 830),
        "stg_legacy_order_details": (con.execute("select count(*) from main_staging.stg_legacy_order_details").fetchone()[0], 2155),
        "dim_customer": (con.execute("select count(*) from main_warehouse.dim_customer").fetchone()[0], 29),
        "dim_employee": (con.execute("select count(*) from main_warehouse.dim_employee").fetchone()[0], 9),
        "dim_product": (con.execute("select count(*) from main_warehouse.dim_product").fetchone()[0], 45),
        "dim_shipper": (con.execute("select count(*) from main_warehouse.dim_shipper").fetchone()[0], 4),
        "dim_date": (con.execute("select count(*) from main_warehouse.dim_date").fetchone()[0], 1461),
        "fact_sales": (con.execute("select count(*) from main_warehouse.fact_sales").fetchone()[0], 2213),
    }

    for name, (actual, expected) in counts.items():
        checks.append(check(con, f"{name} row count", actual, expected))

    fact_total = con.execute(
        "select coalesce(sum(net_amount), 0) from main_warehouse.fact_sales"
    ).fetchone()[0]
    checks.append(check(con, "fact_sales net amount", Decimal(str(fact_total)).quantize(Decimal("0.01")), Decimal("942697.65")))

    source_totals = dict(con.execute(
        "select source_system, round(sum(net_amount), 2) from main_warehouse.fact_sales group by 1"
    ).fetchall())
    checks.append(check(con, "current net amount", Decimal(str(source_totals.get("current", 0))), Decimal("68137.00")))
    checks.append(check(con, "legacy net amount", Decimal(str(source_totals.get("legacy", 0))), Decimal("874560.65")))

    missing_keys = con.execute(
        """
        select count(*)
        from main_warehouse.fact_sales
        where order_date_key is null
           or customer_key is null
           or employee_key is null
           or product_key is null
           or shipper_key is null
        """
    ).fetchone()[0]
    checks.append(check(con, "fact dimension key nulls", missing_keys, 0))

    unknown_shipper_count = con.execute(
        "select count(*) from main_warehouse.fact_sales where shipper_key = 0"
    ).fetchone()[0]
    print(f"INFO fact_sales rows using unknown shipper: {unknown_shipper_count}")

    con.close()
    sys.exit(0 if all(checks) else 1)


if __name__ == "__main__":
    main()
