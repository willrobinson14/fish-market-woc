## What changed
- **Module 1:** Recorded Decision 001 in `decisions.md` (opting to run locally on Mac with Python, DuckDB, and PySpark rather than Azure/AWS) and documented the data quality issues spotted in `data/raw/fish_market_sales.csv` (missing `customer_id`, mixed date/currency formats, inconsistent customer/postcode/fish/channel values, and sparse `discount` column).
- **Module 2:** Recorded Decision 002 in `decisions.md` (adopting the suggested `src/` and `tests/` project layout).
- Added `.pre-commit-config.yaml` with automated checks: trailing whitespace, end-of-file fixer, large file check (`--maxkb=1024`), private key detection, Ruff (linter and formatter), and SQLFluff (configured for DuckDB).
- Added `.github/pull_request_template.md` to standardise future pull request descriptions.
- Added `.env.example` with placeholders for local API, data paths, DuckDB, and optional PostgreSQL configuration.
- Updated `.gitignore` to ensure real `.env` files are never committed to Git.
- **Module 3:** Recorded Decision 003 in `decisions.md` (adopting SCD Type 2 for official price history using `valid_from` and `valid_to` dates to preserve historical accuracy for financial reporting).
- **Module 4:** Recorded Decisions 004 and 005 in `decisions.md` (Bronze layer layout/metadata strategy and pure-Python ingestion/idempotency strategy).
- Updated `.gitignore` to exclude the local `lakehouse/` directory from Git.
- Added `src/ingestion/ingest_files.py` to copy `fish_market_sales.csv`, `stores.csv`, `fish_catalogue.json`, and `price_list.json` byte-for-byte into `lakehouse/bronze/<source>/ingest_date=YYYY-MM-DD/` with `.meta.json` sidecars and SHA-256 checksum deduplication (`_state/loaded_checksums.json`).
- Added `src/ingestion/ingest_api.py` to ingest `/fish`, `/prices`, and paginated `/reviews` from the mock API with exponential-backoff retries on HTTP 503 responses, atomic `posted_at` watermarking (`_state/reviews_watermark.json`), and append-only run reporting (`_state/run_reports.jsonl`).
- **Module 5:**
  - Created local `lakehouse/silver/` and `lakehouse/gold/` directories and documented layer layout, naming conventions, and write access policies in `docs/lakehouse_layers.md`.
  - Recorded Decision 007 in `docs/decisions.md` (adopting Delta Lake via Python's `deltalake`/`delta-rs` package, queried locally by DuckDB).
  - Added `src/transformation/benchmark_csv_vs_parquet.py` to convert `fish_market_sales.csv` to ZSTD-compressed Parquet (all columns kept as strings) and benchmark file size and aggregate query speed.
  - Added `src/transformation/create_silver_prices.py` to create the `lakehouse/silver/prices` Delta table from `data/reference/price_list.json`.
  - Added `src/transformation/delta_update_and_timetravel.py` to demonstrate ACID `UPDATE` operations, transaction log history, and time travel on `lakehouse/silver/prices`.
  - Added `src/transformation/partition_experiment.py` to compare unpartitioned Parquet vs. partitioning by `order_month` on the sales dataset.
  - Added `src/transformation/delta_schema_evolution.py` to demonstrate schema evolution (`schema_mode="merge"`) by appending a row with a new `is_promotion` boolean column.

## How it was tested
- **Module 1:** Installed `requirements.txt` inside `.venv`, ran `scripts/mock_api.py` and verified endpoints with `curl`, ran `scripts/replay_stream.py --limit 5`, and manually inspected `data/raw/fish_market_sales.csv`.
- **Module 2:** Verified the `src/` directory layout via `ls -la src/`, installed `pre-commit`, and ran `pre-commit run --all-files`. All applicable hooks passed (`sqlfluff-lint` skipped as there are no `.sql` files yet).
- Verified `.env` is ignored by Git via `cat .gitignore | grep .env` (confirmed `.venv/`, `venv/`, and `.env` are listed).
- Verified the `src/` directory layout via `ls -la src/`.
- **Module 4:**
  - Ran `python3 src/ingestion/ingest_files.py` twice: first run landed all 4 files (17,005 sales, 3 stores, 10 fish catalogue, 19 price list); second run skipped all 4 via SHA-256 checksum matching.
  - Started `scripts/mock_api.py --as-of 2025-06-30` (default 5% 503 failure rate) and ran `python3 src/ingestion/ingest_api.py`: recovered from 3 real HTTP 503 retries (pages 4, 8, and 10), landed 1,353 reviews, and set watermark to `2025-06-30T23:41:00`.
  - Reran `ingest_api.py` against the same `--as-of` server to confirm idempotency: fetched 0 new reviews and wrote no duplicate file.
  - Restarted `scripts/mock_api.py` without `--as-of` and reran `ingest_api.py` to confirm incremental loading: fetched only the 447 newer reviews (1,800 total) and advanced watermark to `2025-12-31T19:25:00`.
- **Module 5:**
  - Ran `python3 src/transformation/benchmark_csv_vs_parquet.py`: CSV (2,416.53 KB, 24.75 ms avg) vs. Parquet ZSTD (250.76 KB, 1.29 ms avg) — **89.6% smaller** and **19.17x faster**.
  - Ran `python3 src/transformation/create_silver_prices.py` and verified `lakehouse/silver/prices/` contains Parquet data files alongside `_delta_log/` (19 rows).
  - Ran `python3 src/transformation/delta_update_and_timetravel.py`: updated `F01 (Tuna)` from `£100.0` to `£102.0` (Version 2) and queried Version 1 via time travel to confirm the original `£100.0` value was preserved.
  - Ran `python3 src/transformation/partition_experiment.py`: unpartitioned (1 file, 240.46 KB) vs. partitioned by `order_month` (27 files, 453.75 KB total, avg 16.81 KB/file; 818 unparsed dates noted for Module 6). Concluded partitioning hurts at this data size due to small-file overhead.
  - Ran `python3 src/transformation/delta_schema_evolution.py`: evolved schema to Version 3 by adding `is_promotion: Boolean`; confirmed existing rows automatically return `None` (`NULL`) while the new row stores `True`.

## Business question or module
Modules 1–5: Local setup & data exploration, Git and Engineering Practice, SCD strategy for price history, batch ingestion into the Bronze layer, and local Lake/Lakehouse storage with Parquet and Delta Lake for `fish-market-woc`.
