# Bronze Layout & Ingestion Decision Record

## Tool Choice
- **Ingestion Tool:** Local Python.
- **Why:** Lightweight, zero-infrastructure, easy to debug, and maps directly to how Azure Data Factory / AWS Glue / Databricks ingestion jobs handle checksums, retries, pagination, and watermarks.
- **Storage:** Local Medallion lakehouse under `lakehouse/` (`bronze/`, `silver/`, `gold/`). `lakehouse/` is added to `.gitignore` so raw landed data and local state are not committed to Git.

## Directory Layout

All raw files and API responses land untouched in `lakehouse/bronze/`, partitioned by source and ingestion date:

```text
lakehouse/
└── bronze/
    ├── sales/ingest_date=YYYY-MM-DD/
    │   ├── fish_market_sales.csv
    │   └── fish_market_sales.csv.meta.json
    ├── stores/ingest_date=YYYY-MM-DD/
    │   ├── stores.csv
    │   └── stores.csv.meta.json
    ├── fish_catalogue/ingest_date=YYYY-MM-DD/
    │   ├── fish_catalogue.json
    │   └── fish_catalogue.json.meta.json
    ├── price_list/ingest_date=YYYY-MM-DD/
    │   ├── price_list.json
    │   └── price_list.json.meta.json
    ├── api_fish/ingest_date=YYYY-MM-DD/
    │   ├── data.json
    │   └── data.json.meta.json
    ├── api_prices/ingest_date=YYYY-MM-DD/
    │   ├── data.json
    │   └── data.json.meta.json
    ├── api_reviews/ingest_date=YYYY-MM-DD/
    │   ├── batch_<batch_id>.jsonl
    │   └── batch_<batch_id>.jsonl.meta.json
    └── _state/
        ├── loaded_checksums.json     # Idempotency ledger for file sources
        ├── reviews_watermark.json    # Latest posted_at timestamp loaded
        └── run_reports.jsonl         # Append-only log of every ingestion run
