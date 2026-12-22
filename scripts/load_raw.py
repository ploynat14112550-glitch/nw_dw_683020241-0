"""
E + L ของ ELT: อ่านไฟล์ CSV ของ Northwind จาก 2 ระบบ แล้วโหลดเข้า DuckDB โดยไม่แก้ไขเนื้อหา

รัน: python scripts/load_raw.py

ผลลัพธ์: northwind.duckdb ในโฟลเดอร์หลัก มี schema raw และ 9 ตาราง
รันซ้ำได้ โดยใช้ CREATE OR REPLACE TABLE เพื่อ full refresh
"""

import sys
from pathlib import Path

import duckdb

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DB_PATH = ROOT / "northwind.duckdb"

# ตารางใน schema raw → ไฟล์ต้นทาง (มาจาก 2 ระบบ)
SOURCES = {
    # แหล่ง A: ระบบขายปัจจุบัน
    "customer": "raw/customer.csv",
    "employees": "raw/employees.csv",
    "order_details": "raw/order_details.csv",
    "orders": "raw/orders.csv",
    "products": "raw/products.csv",
    "shippers": "raw/shippers.csv",
    "suppliers": "raw/suppliers.csv",
    # แหล่ง B: ระบบขายเดิม
    "legacy_orders": "legacy/orders.csv",
    "legacy_order_details": "legacy/order_details.csv",
}


def main() -> None:
    con = duckdb.connect(str(DB_PATH))
    con.execute("CREATE SCHEMA IF NOT EXISTS raw")

    print(f"โหลดข้อมูลเข้า {DB_PATH.name}")
    for table, relative_path in SOURCES.items():
        csv_path = DATA_DIR / relative_path
        if not csv_path.is_file():
            con.close()
            raise FileNotFoundError(f"ไม่พบไฟล์ {csv_path}")

        con.execute(
            f"""
            CREATE OR REPLACE TABLE raw.{table} AS
            SELECT *
            FROM read_csv('{csv_path.as_posix()}', header = true)
            """
        )
        n = con.execute(f"SELECT COUNT(*) FROM raw.{table}").fetchone()[0]
        print(f" raw.{table:<22} {n:>6,} แถว")

    con.close()
    print("เสร็จแล้ว — ขั้นต่อไป: dbt run")


if __name__ == "__main__":
    main()
