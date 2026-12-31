# Storage & Format Benchmarks

## CSV vs Parquet (Module 5, Task 2)
Query: `SELECT Store, Fish, COUNT(*) AS row_count ... GROUP BY ALL ORDER BY row_count DESC`
Data: `data/raw/fish_market_sales.csv` (all columns read as strings, ZSTD compression for Parquet).

| Format | File Size | Avg Query Time (5 runs) |
|---|---|---|
| **CSV** | 2,416.53 KB (2,474,526 bytes) | 24.75 ms |
| **Parquet** | 250.76 KB (256,777 bytes) | 1.29 ms |
| **Improvement** | **89.6% smaller** | **19.17x faster** |
