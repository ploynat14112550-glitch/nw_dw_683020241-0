import sys

import duckdb


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python scripts/query.py \"SQL QUERY\"")

    con = duckdb.connect("northwind.duckdb", read_only=True)
    try:
        rows = con.execute(sys.argv[1]).fetchall()
        columns = [description[0] for description in con.description]
        print("\t".join(columns))
        for row in rows:
            print("\t".join("" if value is None else str(value) for value in row))
    finally:
        con.close()


if __name__ == "__main__":
    main()
