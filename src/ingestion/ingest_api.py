#!/usr/bin/env python3
"""Tasks 3, 4 & 6: Ingest /fish, /prices, and incremental /reviews from the mock API."""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent.parent
BRONZE_DIR = ROOT / "lakehouse" / "bronze"
STATE_DIR = BRONZE_DIR / "_state"
WATERMARK_FILE = STATE_DIR / "reviews_watermark.json"
RUN_REPORTS_FILE = STATE_DIR / "run_reports.jsonl"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fetch_json_with_retry(
    url: str,
    max_attempts: int = 5,
    base_delay: float = 0.5,
) -> tuple[dict, int]:
    """Fetch JSON from url with exponential backoff on HTTP 503 / URLError."""
    retries = 0
    for attempt in range(1, max_attempts + 1):
        try:
            with urlopen(url, timeout=10) as resp:
                return json.loads(resp.read().decode("utf-8")), retries
        except HTTPError as err:
            if err.code == 503 and attempt < max_attempts:
                retries += 1
                delay = base_delay * (2 ** (attempt - 1))
                log.warning(
                    "HTTP 503 on %s (attempt %d/%d) — retrying in %.1fs",
                    url,
                    attempt,
                    max_attempts,
                    delay,
                )
                time.sleep(delay)
                continue
            raise
        except URLError as err:
            if attempt < max_attempts:
                retries += 1
                delay = base_delay * (2 ** (attempt - 1))
                log.warning(
                    "Connection error on %s (%s) (attempt %d/%d) — retrying in %.1fs",
                    url,
                    err.reason,
                    attempt,
                    max_attempts,
                    delay,
                )
                time.sleep(delay)
                continue
            raise
    raise RuntimeError(f"Failed to fetch {url} after {max_attempts} attempts")


def load_watermark() -> str | None:
    if WATERMARK_FILE.exists():
        data = json.loads(WATERMARK_FILE.read_text(encoding="utf-8"))
        return data.get("last_posted_at")
    return None


def save_watermark(watermark: str) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = WATERMARK_FILE.with_suffix(".tmp")
    tmp.write_text(
        json.dumps({"last_posted_at": watermark}, indent=2),
        encoding="utf-8",
    )
    tmp.replace(WATERMARK_FILE)


def write_sidecar(
    dest_file: Path,
    source_name: str,
    source_url: str,
    record_count: int,
    ingested_at: str,
    batch_id: str,
) -> None:
    meta = {
        "source_name": source_name,
        "source_url": source_url,
        "sha256_checksum": sha256_bytes(dest_file.read_bytes()),
        "record_count": record_count,
        "ingested_at": ingested_at,
        "batch_id": batch_id,
    }
    dest_file.with_suffix(dest_file.suffix + ".meta.json").write_text(
        json.dumps(meta, indent=2),
        encoding="utf-8",
    )


def ingest_simple_endpoint(
    base_url: str,
    endpoint: str,
    source_name: str,
    ingest_date: str,
    ingested_at: str,
    batch_id: str,
) -> tuple[int, int]:
    url = f"{base_url}{endpoint}"
    payload, retries = fetch_json_with_retry(url)
    records = payload.get("data", [])

    dest_dir = BRONZE_DIR / source_name / f"ingest_date={ingest_date}"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_file = dest_dir / "data.json"
    dest_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    write_sidecar(dest_file, source_name, url, len(records), ingested_at, batch_id)
    log.info(
        "Landed %s: %d records (retries=%d) -> %s",
        source_name,
        len(records),
        retries,
        dest_file.relative_to(ROOT),
    )
    return len(records), retries


def ingest_reviews(
    base_url: str,
    ingest_date: str,
    ingested_at: str,
    batch_id: str,
    page_size: int = 100,
) -> tuple[int, int, str | None]:
    watermark = load_watermark()
    if watermark:
        log.info("Incremental /reviews load using watermark posted_at > %s", watermark)
    else:
        log.info("Full initial /reviews load (no watermark found)")

    all_rows: list[dict] = []
    total_retries = 0
    page = 1

    while True:
        params: dict[str, object] = {"page": page, "page_size": page_size}
        if watermark:
            params["since"] = watermark
        url = f"{base_url}/reviews?{urlencode(params)}"
        payload, retries = fetch_json_with_retry(url)
        total_retries += retries

        chunk = payload.get("data", [])
        all_rows.extend(chunk)
        log.info(
            "Fetched /reviews page %d: %d rows (total so far: %d)",
            page,
            len(chunk),
            len(all_rows),
        )

        next_page = payload.get("next_page")
        if next_page is None:
            break
        page = next_page

    if not all_rows:
        log.info("No new reviews since watermark (%s). Skipping file write.", watermark)
        return 0, total_retries, watermark

    # Write JSONL first; update watermark ONLY after disk write succeeds
    dest_dir = BRONZE_DIR / "api_reviews" / f"ingest_date={ingest_date}"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_file = dest_dir / f"{batch_id}.jsonl"
    dest_file.write_text(
        "\n".join(json.dumps(r) for r in all_rows) + "\n",
        encoding="utf-8",
    )

    source_url = f"{base_url}/reviews" + (f"?since={watermark}" if watermark else "")
    write_sidecar(
        dest_file, "api_reviews", source_url, len(all_rows), ingested_at, batch_id
    )

    new_watermark = max(r["posted_at"] for r in all_rows)
    save_watermark(new_watermark)
    log.info(
        "Landed api_reviews: %d records (retries=%d) | new watermark=%s",
        len(all_rows),
        total_retries,
        new_watermark,
    )
    return len(all_rows), total_retries, new_watermark


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--page-size", type=int, default=100)
    args = parser.parse_args()

    start_time = time.monotonic()
    now = datetime.now(timezone.utc)
    ingest_date = now.strftime("%Y-%m-%d")
    ingested_at = now.isoformat()
    batch_id = f"batch_{now.strftime('%Y%m%dT%H%M%SZ')}_{uuid.uuid4().hex[:6]}"

    log.info(
        "Starting API ingestion | batch_id=%s | base_url=%s", batch_id, args.base_url
    )

    fish_count, fish_retries = ingest_simple_endpoint(
        args.base_url, "/fish", "api_fish", ingest_date, ingested_at, batch_id
    )
    prices_count, prices_retries = ingest_simple_endpoint(
        args.base_url, "/prices", "api_prices", ingest_date, ingested_at, batch_id
    )
    reviews_count, reviews_retries, watermark = ingest_reviews(
        args.base_url, ingest_date, ingested_at, batch_id, page_size=args.page_size
    )

    duration_s = round(time.monotonic() - start_time, 2)
    report = {
        "batch_id": batch_id,
        "ingested_at": ingested_at,
        "duration_seconds": duration_s,
        "records": {
            "api_fish": fish_count,
            "api_prices": prices_count,
            "api_reviews": reviews_count,
        },
        "total_retries": fish_retries + prices_retries + reviews_retries,
        "reviews_watermark": watermark,
    }

    STATE_DIR.mkdir(parents=True, exist_ok=True)
    with RUN_REPORTS_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(report) + "\n")

    print("\n--- Run Report ---")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
