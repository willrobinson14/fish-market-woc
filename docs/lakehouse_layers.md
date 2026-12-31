# Lakehouse Layers & Governance

## Directory Layout
```text
lakehouse/
├── bronze/   # Raw, immutable landed data (Module 4)
├── silver/   # Cleaned, typed, deduplicated Delta tables
└── gold/     # Dimensional star schema (facts, dims, bridge tables)
```

## Naming Convention
- **Bronze:** `lakehouse/bronze/<source>/ingest_date=YYYY-MM-DD/<file>` (with `<file>.meta.json` sidecar)
- **Silver:** `lakehouse/silver/<table_name>/` (Delta tables, `snake_case` domain nouns e.g. `prices`, `sales`, `reviews`, `review_photos`, `review_photo_tags`)
- **Gold:** `lakehouse/gold/<table_name>/` (Delta tables prefixed by role: `dim_<name>`, `fact_<name>`, `bridge_<name>`)

## Write Access Policy
| Layer | Who Can Write | Who Can Read | Rule |
|---|---|---|---|
| **Bronze** | Ingestion pipeline only (`src/ingestion/`) | Silver pipeline, Data Engineers (read-only debugging) | Append-only; never edit raw files in place |
| **Silver** | Transformation pipeline only (`src/transformation/`) | Gold pipeline, Data Engineers, Analysts | Written via atomic Delta transactions |
| **Gold** | Transformation pipeline only (`src/transformation/`) | BI tools, Analysts, Notebooks | Read-only for consumers; refreshed by pipeline |

## Partitioning Experiment (Module 5, Task 5)
Partitioned `fish_market_sales.csv` (converted to Parquet, ZSTD) by `order_month`:
- **Unpartitioned:** 1 file, 240.46 KB
- **Partitioned:** 27 files, 453.75 KB total (avg 16.81 KB/file)
- **Unparsed dates:** 818 rows did not match the 4 tested formats (to be handled in Module 6).

**Conclusion:** At this data size, partitioning by `order_month` **hurts**. It nearly doubled total storage size and created 27 tiny files (~17 KB each), adding metadata and I/O overhead with no pruning benefit. We will keep the Silver sales table unpartitioned until volume grows substantially.
