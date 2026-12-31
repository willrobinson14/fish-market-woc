## 001. Choose your platform
- Date: 2026-12-29
- Options: Azure, AWS, or fully local on your Mac
- Decision: Fully locally on mac
- Why: I have chosen to run locally on my Mac using Python, DuckDB, and PySpark rather than Azure or AWS. It avoids cloud setup and any cost risks, keeps iteration fast on this ~17,000-row dataset, and lets me focus on the core data engineering fundamentals—cleaning, modelling, testing, and orchestration—using the repo's built-in mock API and stream replay tools.
- Consequences: Working locally means I won't get hands-on experience with cloud-specific UIs like Azure Databricks or AWS S3/Glue during this build.

## 002. Src/ Layout
- Date: 2026-12-29
- Options: Use the suggested src/ layout or the layout your tools expect
- Decision: suggested src/ layout
- Why: I aim to keep the suggested src/ and tests/ layout from the main README (ingestion/, transformation/, orchestration/, quality/, infra/, and tests/), keeping all pipeline code separated by responsibility rather than mixing it in the root directory.
- Consequences: May need adapting if tools change.

## 003. Normalising Nested Review Photo Tags (Module 3)
- Date: 2026-12-30
- Options: Keep `photo` as a nested JSON column inside `review`, or normalise into separate `review_photo` and `review_photo_tag` tables in Silver
- Decision: Normalise into `review_photo` and `review_photo_tag` tables in the Silver layer (while keeping raw JSONL untouched in Bronze)
- Why: Most reviews have `photo: null`, and `photo.tags` is a one-to-many array. Flattening them into dedicated tables avoids repeated JSON parsing and null-checking during downstream analytics (e.g. comparing photo tags against ratings or likes).
- Consequences: Two additional small tables and one `UNNEST` transformation step in the Silver pipeline.

## 004. SCD Strategy
- Date: 2026-12-30
- Options: SCD Type 1 (overwrite), SCD Type 2 (historical rows with validity dates), or snapshot per batch
- Decision: SCD Type 2 (using `valid_from` and `valid_to` columns)
- Why: Official fish prices change over time, and historical sales need to be joined against the exact price valid on the transaction date (`valid_from <= sale_date <= valid_to`) to preserve accurate revenue and margin reporting.
- Consequences: Slightly larger dimension table and date-range join logic required in downstream transformations, rather than simple key-only joins.

## 005. Bronze Layer Storage & Layout
- Date: 2026-12-30
- Options: Overwrite raw files in place, load directly into a database (e.g. DuckDB/PostgreSQL), or a local medallion-style Bronze folder partitioned by `ingest_date`
- Decision: Local `lakehouse/bronze/<source>/ingest_date=YYYY-MM-DD/` layout with sidecar `<filename>.meta.json` files
- Why: Keeps landed source files (`sales`, `stores`, `fish_catalogue`, `price_list`, and API payloads) byte-for-byte unchanged for full auditability and easy reprocessing, while recording load metadata (`source_name`, `source_path_or_url`, `sha256_checksum`, `record_count`, `ingested_at`, and `batch_id`) alongside each file. Excluding `lakehouse/` in `.gitignore` keeps local data out of Git.
- Consequences: Creates small `.meta.json` sidecar files for each landed object and relies on local disk management rather than managed cloud object storage (e.g. ADLS/S3).

## 006. Ingestion Tooling & Idempotency Strategy
- Date: 2026-12-30
- Options: Third-party ingestion/HTTP frameworks (e.g. `dlt`, `requests`, Airbyte) or pure Python standard library (`urllib`, `hashlib`, `json`) with local state files
- Decision: Pure Python scripts in `src/ingestion/` (`ingest_files.py` and `ingest_api.py`) using SHA-256 checksum deduplication (`_state/loaded_checksums.json`) and atomic `posted_at` watermarking (`_state/reviews_watermark.json`)
- Why: Avoids unnecessary external dependencies while handling everything needed locally—exponential-backoff retries on HTTP 503 responses, paginated `/reviews` extraction, safe incremental loads, and append-only run reporting (`_state/run_reports.jsonl`). Updating the watermark atomically only after disk writes succeed ensures a mid-run failure safely retries from the last good position.
- Consequences: State files live locally in `lakehouse/bronze/_state/` and would need to be migrated to a shared state store (e.g. database or cloud storage) if the pipeline moves to distributed or scheduled cloud execution.

## 007. Table Format Choice: Delta Lake
- Date: 2026-12-30
- Options: Plain Parquet files, Apache Iceberg (`pyiceberg`), or Delta Lake (`deltalake` / delta-rs)
- Decision: Delta Lake via Python's `deltalake` package (`delta-rs`), queried directly by DuckDB
- Why: Lightweight local setup on macOS with zero JVM/Spark overhead, atomic ACID transactions, built-in `UPDATE`/`MERGE`, schema evolution, and time travel via `_delta_log`. DuckDB reads local Delta tables natively.
- Consequences: Table metadata lives in a `_delta_log/` folder alongside the Parquet data files inside each `lakehouse/silver/` and `lakehouse/gold/` table directory.
