from pathlib import Path
import duckdb

CSV_PATH = Path("data/raw/fish_market_sales.csv")
UNPARTITIONED_PATH = Path("lakehouse/silver/sales_unpartitioned.parquet")
PARTITIONED_DIR = Path("lakehouse/silver/sales_partitioned_by_month")


def main() -> None:
    con = duckdb.connect()

    # Read raw CSV (all strings) and parse order month from mixed date formats
    con.execute(
        f"""
        CREATE OR REPLACE TEMP VIEW sales_with_month AS
        SELECT
            *,
            strftime(
                coalesce(
                    try_strptime("Order Date", '%Y-%m-%d %H:%M'),
                    try_strptime("Order Date", '%Y-%m-%d'),
                    try_strptime("Order Date", '%d/%m/%Y'),
                    try_strptime("Order Date", '%d-%m-%Y')
                ),
                '%Y-%m'
            ) AS order_month
        FROM read_csv_auto('{CSV_PATH}', all_varchar = true)
        """
    )

    # 1. Write unpartitioned Parquet (single file)
    con.execute(
        f"""
        COPY (SELECT * FROM sales_with_month WHERE order_month IS NOT NULL)
        TO '{UNPARTITIONED_PATH}' (FORMAT PARQUET, COMPRESSION ZSTD);
        """
    )

    # 2. Write partitioned Parquet by order_month
    con.execute(
        f"""
        COPY (SELECT * FROM sales_with_month WHERE order_month IS NOT NULL)
        TO '{PARTITIONED_DIR}' (
            FORMAT PARQUET,
            COMPRESSION ZSTD,
            PARTITION_BY (order_month),
            OVERWRITE_OR_IGNORE
        );
        """
    )

    # 3. Count files & compare sizes
    parquet_files = sorted(PARTITIONED_DIR.rglob("*.parquet"))
    total_part_bytes = sum(f.stat().st_size for f in parquet_files)
    avg_file_kb = (total_part_bytes / len(parquet_files)) / 1024 if parquet_files else 0
    unpart_bytes = UNPARTITIONED_PATH.stat().st_size

    skipped_rows = con.execute(
        "SELECT COUNT(*) FROM sales_with_month WHERE order_month IS NULL"
    ).fetchone()[0]

    print("=== Partitioning Experiment (by order_month) ===")
    print(f"Unpartitioned: 1 file, {unpart_bytes / 1024:.2f} KB")
    print(
        f"Partitioned:   {len(parquet_files)} files, {total_part_bytes / 1024:.2f} KB total (avg {avg_file_kb:.2f} KB/file)"
    )
    print(f"Rows without parsed order_month: {skipped_rows}")


if __name__ == "__main__":
    main()
