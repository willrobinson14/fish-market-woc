## What changed
- **Module 1:** Recorded Decision 001 in `decisions.md` (opting to run locally on Mac with Python, DuckDB, and PySpark rather than Azure/AWS) and documented the data quality issues spotted in `data/raw/fish_market_sales.csv` (missing `customer_id`, mixed date/currency formats, inconsistent customer/postcode/fish/channel values, and sparse `discount` column).
- **Module 2:** Recorded Decision 002 in `decisions.md` (adopting the suggested `src/` and `tests/` project layout).
- Added `.pre-commit-config.yaml` with automated checks: trailing whitespace, end-of-file fixer, large file check (`--maxkb=1024`), private key detection, Ruff (linter and formatter), and SQLFluff (configured for DuckDB).
- Added `.github/pull_request_template.md` to standardise future pull request descriptions.
- Added `.env.example` with placeholders for local API, data paths, DuckDB, and optional PostgreSQL configuration.
- Updated `.gitignore` to ensure real `.env` files are never committed to Git.

## How it was tested
- **Module 1:** Installed `requirements.txt` inside `.venv`, ran `scripts/mock_api.py` and verified endpoints with `curl`, ran `scripts/replay_stream.py --limit 5`, and manually inspected `data/raw/fish_market_sales.csv`.
- **Module 2:** Verified the `src/` directory layout via `ls -la src/`, installed `pre-commit`, and ran `pre-commit run --all-files`. All applicable hooks passed (`sqlfluff-lint` skipped as there are no `.sql` files yet).
- Verified `.env` is ignored by Git via `cat .gitignore | grep .env` (confirmed `.venv/`, `venv/`, and `.env` are listed).
- Verified the `src/` directory layout via `ls -la src/`.
## Business question or module
Module 1 (Local setup & data exploration) and Module 2 (Git and Engineering Practice) — establishes the local-first environment, initial data quality findings, repository structure, and automated code checks for `fish-market-woc`.
