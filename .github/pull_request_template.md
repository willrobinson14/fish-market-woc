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

## Business question or module
Modules 1–4: Local setup & data exploration, Git and Engineering Practice, SCD strategy for price history, and batch ingestion into the Bronze layer for `fish-market-woc`.
