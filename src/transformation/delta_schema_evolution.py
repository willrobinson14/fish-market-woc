from pathlib import Path
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

DELTA_PATH = Path("lakehouse/silver/prices")


def main() -> None:
    # 1. Create one new row WITH the new column: is_promotion
    new_row = pa.Table.from_pylist(
        [
            {
                "fish_id": "F01",
                "fish": "Tuna",
                "price_gbp": 89.99,
                "valid_from": "2026-01-01",
                "valid_to": None,
                "is_promotion": True,
            }
        ]
    )

    # 2. Append with schema_mode="merge" so Delta evolves the table schema
    write_deltalake(
        str(DELTA_PATH),
        new_row,
        mode="append",
        schema_mode="merge",
    )

    dt = DeltaTable(str(DELTA_PATH))
    print(f"Table version after schema evolution: {dt.version()}")
    print("\n--- Updated Schema ---")
    print(dt.schema().to_arrow())

    print("\n--- Sample Old Rows + New Row ---")
    rows = dt.to_pyarrow_table().to_pylist()
    print("Old row example:", rows[0])
    print("New row example:", rows[-1])


if __name__ == "__main__":
    main()
