# Data Profiling: `data/raw/fish_market_sales.csv`

- **Total rows:** 17,005
- **Columns:** 16 (loaded as `VARCHAR` using `all_varchar = true`)
- **Order ID range:** `FM-000001` to `FM-009631` (multiple rows per order — one row per fish line item)

## Column Summary

| Column | Null % | Example Min / Max |
|---|---|---|
| `Order ID` | 0.00% | `FM-000001` – `FM-009631` |
| `Order Date` | 0.00% | `01/01/2024` – `9 Sep 2025` |
| `Customer Name` | 0.00% | `  Adam Hughes` – `zara wilson` |
| `Email` | 2.98% | `adam.ahmed226@example.com` – `zara.wilson710@example.com` |
| `Phone` | 2.02% | `07700 900000` – `07700900899` |
| `Delivery Address` | 55.03% | `1 Lighthouse Road, London` – `99 Quay Walk, London` |
| `Postcode` | 55.03% | `E1 1NZ` – `se16 8zf` |
| `Fish` | 0.00% | ` Carp` – `tuna` (47 distinct raw values) |
| `Quantity` | 0.00% | `-1` – `9` |
| `Unit Price` | 0.00% | `10.00` – `£9.98` |
| `Discount` | 93.45% | `10%` – `10%` |
| `Line Total` | 0.00% | `-10.00` – `99.80` |
| `Sales Channel` | 0.00% | `Online` – `web` |
| `Store` | 0.00% | `Archway Shop` – `Riverside Shop` |
| `Payment Method` | 0.00% | `Card` – `Invoice` |
| `Notes` | 82.42% | `Call on arrival` – `Refund` |

## Data Quality Problems Found (10 Distinct Issues)

1. **No Customer ID (entity resolution required)**
   There is no `customer_id` column. Customer details (`Customer Name`, `Email`, `Phone`, `Delivery Address`, `Postcode`) are repeated on every order line.
2. **Inconsistent `Fish` casing, leading whitespace, and spelling (47 raw values for 10 fish)**
   Examples: `Mackerel` (2,479), `MACKEREL` (55), ` Mackerel` (52), `Makerel` (32), `mackerel` (31); `Salmon` (2,430) vs `Samon` (45); `Sea Bass` (1,764) vs `Seabass` (32); `Tuna` (1,392) vs `Tuna fish` (26); `Sardines` (1,246) vs `Sardine` (20); `Haddock` (1,430) vs `Hadock` (19).
3. **Mixed `Order Date` formats**
   Dates appear in multiple string formats, e.g. `01/01/2024` (DD/MM/YYYY) vs `9 Sep 2025` (D Mon YYYY).
4. **Inconsistent `Customer Name` casing and leading whitespace**
   Examples: `  Adam Hughes` (leading spaces) vs `zara wilson` (lowercase).
5. **Inconsistent `Phone` formatting and missing values**
   2.02% null, and populated numbers mix spaces with unspaced strings: e.g. `07700 900000` vs `07700900899`.
6. **Missing `Email` values**
   2.98% of rows have no email address, so email alone cannot uniquely identify every customer.
7. **High null rate and mixed casing in `Delivery Address` / `Postcode`**
   Both columns are 55.03% null (likely in-store collections), and postcodes mix uppercase and lowercase (e.g. `E1 1NZ` vs `se16 8zf`).
8. **Currency symbols mixed into numeric `Unit Price`**
   Some prices are plain numbers (`10.00`) while others include a `£` prefix (`£9.98`), preventing direct numeric casting.
9. **Negative quantities and line totals (refunds)**
   `Quantity` includes `-1` and `Line Total` includes `-10.00`, alongside `Refund` appearing in `Notes` (82.42% null).
10. **Inconsistent `Sales Channel` values**
    Same channel represented differently (e.g. `Online` vs `web`).
11. **Sparse percentage string in `Discount`**
    93.45% null; populated values are stored as percentage strings (`10%`) rather than numeric decimals (`0.10`).
