import json
from pathlib import Path
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

PRICES_JSON = Path("data/reference/price_list.json")
DELTA_PATH = Path("lakehouse/silver/prices")


def main() -> None:
    DELTA_PATH.parent.mkdir(parents=True, exist_ok=True)

    rows = json.loads(PRICES_JSON.read_text())
    table = pa.Table.from_pylist(rows)

    write_deltalake(str(DELTA_PATH), table, mode="overwrite")

    dt = DeltaTable(str(DELTA_PATH))
    print(f"Created Delta table: {DELTA_PATH}")
    print(
        f"Version: {dt.version()} | Rows: {dt.to_pyarrow_table(engine='datafusion').num_rows}"
    )
    print(f"Files: {dt.file_uris()}")


if __name__ == "__main__":
    main()
