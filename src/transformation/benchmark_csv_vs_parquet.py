from pathlib import Path
import time
import duckdb

CSV_PATH = Path("data/raw/fish_market_sales.csv")
PARQUET_PATH = Path("lakehouse/silver/sales_raw_strings.parquet")
RUNS = 5


def time_query(con: duckdb.DuckDBPyConnection, sql: str, runs: int = RUNS) -> float:
    # Warm-up run so file-system cache doesn't skew the first measurement
    con.execute(sql).fetchall()
    start = time.perf_counter()
    for _ in range(runs):
        con.execute(sql).fetchall()
    return (time.perf_counter() - start) / runs * 1000  # milliseconds


def main() -> None:
    PARQUET_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()

    # Convert CSV -> Parquet with all columns kept as strings (typing happens in Module 6)
    con.execute(
        f"""
        COPY (
            SELECT * FROM read_csv_auto('{CSV_PATH}', all_varchar=true)
        )
        TO '{PARQUET_PATH}' (FORMAT PARQUET, COMPRESSION ZSTD);
        """
    )

    csv_bytes = CSV_PATH.stat().st_size
    parquet_bytes = PARQUET_PATH.stat().st_size
    reduction = (1 - parquet_bytes / csv_bytes) * 100

    csv_sql = (
        f"SELECT Store, Fish, COUNT(*) AS row_count "
        f"FROM read_csv_auto('{CSV_PATH}', all_varchar=true) "
        f"GROUP BY ALL ORDER BY row_count DESC"
    )
    parquet_sql = (
        f"SELECT Store, Fish, COUNT(*) AS row_count "
        f"FROM read_parquet('{PARQUET_PATH}') "
        f"GROUP BY ALL ORDER BY row_count DESC"
    )

    csv_ms = time_query(con, csv_sql)
    parquet_ms = time_query(con, parquet_sql)

    print("=== CSV vs Parquet Comparison ===")
    print(f"CSV size:      {csv_bytes / 1024:.2f} KB ({csv_bytes:,} bytes)")
    print(f"Parquet size:  {parquet_bytes / 1024:.2f} KB ({parquet_bytes:,} bytes)")
    print(f"Size saved:    {reduction:.1f}%")
    print(f"CSV query:     {csv_ms:.2f} ms (avg of {RUNS} runs)")
    print(f"Parquet query: {parquet_ms:.2f} ms (avg of {RUNS} runs)")
    print(f"Speedup:       {csv_ms / parquet_ms:.2f}x")


if __name__ == "__main__":
    main()
