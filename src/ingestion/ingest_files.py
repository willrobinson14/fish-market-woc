#!/usr/bin/env python3
"""Task 2: Land raw & reference files untouched into Bronze with metadata."""

from __future__ import annotations

import hashlib
import json
import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
BRONZE_DIR = ROOT / "lakehouse" / "bronze"
STATE_FILE = BRONZE_DIR / "_state" / "loaded_checksums.json"

FILE_SOURCES = {
    "sales": ROOT / "data" / "raw" / "fish_market_sales.csv",
    "stores": ROOT / "data" / "reference" / "stores.csv",
    "fish_catalogue": ROOT / "data" / "reference" / "fish_catalogue.json",
    "price_list": ROOT / "data" / "reference" / "price_list.json",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def count_records(path: Path) -> int:
    if path.suffix == ".csv":
        with path.open("r", encoding="utf-8") as f:
            return max(0, sum(1 for _ in f) - 1)
    if path.suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        return len(data) if isinstance(data, list) else 1
    return 0


def load_checksums() -> dict[str, str]:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {}


def save_checksums(checksums: dict[str, str]) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(checksums, indent=2), encoding="utf-8")
    tmp.replace(STATE_FILE)


def main() -> None:
    now = datetime.now(timezone.utc)
    ingest_date = now.strftime("%Y-%m-%d")
    batch_id = f"batch_{now.strftime('%Y%m%dT%H%M%SZ')}_{uuid.uuid4().hex[:6]}"
    checksums = load_checksums()

    print(f"Starting file ingestion | batch_id={batch_id} | ingest_date={ingest_date}")
    for source_name, src_path in FILE_SOURCES.items():
        if not src_path.exists():
            raise FileNotFoundError(f"Missing source file: {src_path}")

        checksum = sha256_file(src_path)
        if checksums.get(source_name) == checksum:
            print(f"  [SKIP] {source_name}: unchanged (checksum already loaded)")
            continue

        dest_dir = BRONZE_DIR / source_name / f"ingest_date={ingest_date}"
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest_file = dest_dir / src_path.name
        shutil.copy2(src_path, dest_file)

        records = count_records(src_path)
        meta = {
            "source_name": source_name,
            "source_file_name": src_path.name,
            "source_path": str(src_path.relative_to(ROOT)),
            "sha256_checksum": checksum,
            "record_count": records,
            "ingested_at": now.isoformat(),
            "batch_id": batch_id,
        }
        meta_file = dest_dir / f"{src_path.name}.meta.json"
        meta_file.write_text(json.dumps(meta, indent=2), encoding="utf-8")

        checksums[source_name] = checksum
        print(
            f"  [LANDED] {source_name}: {records} records -> {dest_file.relative_to(ROOT)}"
        )

    save_checksums(checksums)
    print("File ingestion complete.")


if __name__ == "__main__":
    main()
