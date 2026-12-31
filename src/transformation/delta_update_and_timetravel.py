from pathlib import Path
from deltalake import DeltaTable

DELTA_PATH = Path("lakehouse/silver/prices")


def main() -> None:
    dt = DeltaTable(str(DELTA_PATH))
    version_before = dt.version()

    # Grab the first row dynamically so we don't have to guess column values
    rows = dt.to_pyarrow_table().to_pylist()
    target = rows[0]
    fish_id = target["fish_id"]
    valid_from = target["valid_from"]
    old_price = target["price_gbp"]
    new_price = round(float(old_price) + 2.00, 2)

    # 1. Update one price (creates a new Delta version)
    dt.update(
        predicate=f"fish_id = '{fish_id}' AND valid_from = '{valid_from}'",
        updates={"price_gbp": str(new_price)},
    )
    print(f"Updated {fish_id} ({valid_from}): £{old_price} -> £{new_price}")

    # 2. List table history
    print("\n--- Delta Table History ---")
    for entry in dt.history():
        print(
            f"version={entry['version']} | "
            f"operation={entry['operation']} | "
            f"timestamp={entry['timestamp']}"
        )

    # 3. Time travel: query the version before the UPDATE
    dt_before = DeltaTable(str(DELTA_PATH), version=version_before)
    before_row = [
        r
        for r in dt_before.to_pyarrow_table().to_pylist()
        if r["fish_id"] == fish_id and r["valid_from"] == valid_from
    ][0]

    # 4. Query the latest version (after the UPDATE)
    dt_after = DeltaTable(str(DELTA_PATH))
    after_row = [
        r
        for r in dt_after.to_pyarrow_table().to_pylist()
        if r["fish_id"] == fish_id and r["valid_from"] == valid_from
    ][0]

    print("\n--- Time Travel Comparison ---")
    print(f"Version {version_before} (before UPDATE): {before_row}")
    print(f"Version {dt_after.version()} (after UPDATE):  {after_row}")


if __name__ == "__main__":
    main()
