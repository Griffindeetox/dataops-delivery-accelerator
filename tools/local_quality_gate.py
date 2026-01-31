import pandas as pd
import duckdb
from pathlib import Path
import sys

def fail(msg: str) -> None:
    print(f"[QUALITY GATE] FAIL: {msg}")
    sys.exit(1)

def main() -> None:
    # Allow passing a file path, default to clean dataset
    default_path = Path(__file__).resolve().parents[1] / "data" / "orders_clean.csv"
    data_path = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else default_path

    if not data_path.exists():
        fail(f"Missing dataset: {data_path}")

    df = pd.read_csv(data_path)

    # 1) Schema check
    expected_cols = {"order_id", "customer_id", "amount", "currency", "created_at"}
    missing = expected_cols.difference(df.columns)
    if missing:
        fail(f"Missing columns: {sorted(missing)}")

    # 2) Null threshold (amount should be mostly non-null)
    null_rate = df["amount"].isna().mean()
    if null_rate > 0.05:
        fail(f"amount null rate too high: {null_rate:.2%} (>5%)")

    # 3) Business rule: amount must be > 0
    if (df["amount"].fillna(0) <= 0).any():
        bad = df[df["amount"].fillna(0) <= 0][["order_id", "amount"]].to_dict("records")
        fail(f"Found non-positive amounts: {bad}")

    # 4) Warehouse-style check (DuckDB)
    con = duckdb.connect()
    con.execute("CREATE OR REPLACE TABLE orders AS SELECT * FROM read_csv_auto(?)", [str(data_path)])
    rowcount = con.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    if rowcount < 3:
        fail(f"Rowcount too low: {rowcount}")

    print(f"[QUALITY GATE] PASS: {data_path.name} (schema, nulls, rules, rowcount)")
    sys.exit(0)

if __name__ == "__main__":
    main()
