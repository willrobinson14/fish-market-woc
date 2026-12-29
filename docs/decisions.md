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
