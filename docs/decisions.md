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
