# Silver Data Contract: `silver.sales`

This contract defines the schema, types, nullability, allowed values, and transformation rules for the cleaned, typed, and conformed sales table (`silver.sales`). Module 6 implements and tests these exact rules.

## Grain & Uniqueness
- **Grain:** One row per fish type per order (after removing exact duplicate rows).
- **Primary Key:** `(order_id, fish_id)` — must be unique and not null in `silver.sales`.
- **Reconciliation Rule:** `COUNT(bronze.raw_sales) = COUNT(silver.sales) + COUNT(silver.sales_rejected) + exact_duplicates_removed`.

## Column Specification

| Column Name | Type | Nullable | Allowed Values / Format | Transformation & Validation Rule |
|---|---|---|---|---|
| `order_id` | `STRING` | `NOT NULL` | Pattern `^FM-\d{6}$` | Trim whitespace and uppercase. Reject if null or malformed. |
| `order_ts` | `TIMESTAMP` | `NOT NULL` | Valid date between `2023-01-01` and `2025-12-31` | Parse all mixed date formats into a standard timestamp. Quarantine rows with unparseable dates or impossible years. |
| `customer_id` | `STRING` | `NOT NULL` | Non-empty string | Apply identity rule: `norm_email`, else `norm_phone`, else `norm_name \| norm_postcode`. Flag `name`-only rows as ambiguous/quarantine. |
| `customer_name` | `STRING` | `NOT NULL` | Title Case string | Trim extra spaces and standardise casing (e.g. `TRIM(INITCAP(...))`). |
| `email` | `STRING` | `NULL` | Valid email regex or `NULL` | `NULLIF(TRIM(LOWER(Email)), '')`. Set to `NULL` if blank. |
| `email_hash` | `STRING` | `NULL` | 64-char hex (`SHA-256`) | `sha256(email)` when `email IS NOT NULL`; used to link `fact_reviews` via `customer_ref`. |
| `phone` | `STRING` | `NULL` | Digits and optional leading `+` | Strip spaces, hyphens, and punctuation (`REGEXP_REPLACE(..., '[^0-9+]', '', 'g')`). |
| `delivery_address` | `STRING` | `NULL` | Trimmed string | Trim whitespace and collapse internal double spaces. |
| `postcode` | `STRING` | `NULL` | Uppercase UK postcode format | `NULLIF(TRIM(UPPER(Postcode)), '')`. |
| `store_id` | `STRING` | `NOT NULL` | `S01`, `S02`, `S03` | Map raw store name to `store_id` from `data/reference/stores.csv`. Reject unknown stores. |
| `channel` | `STRING` | `NOT NULL` | `walk_in`, `online`, `phone` | Standardise raw channel strings (lowercase, trim, map variants) to the three accepted values. Reject unknown values. |
| `payment_method` | `STRING` | `NOT NULL` | Non-empty standardised string | Trim and standardise casing (e.g. `card`, `invoice`, `cash`). |
| `fish_id` | `STRING` | `NOT NULL` | `F01`–`F10` (from `fish_catalogue.json`) | Conform raw fish names via an alias table (typos/variants) joined to `data/reference/fish_catalogue.json`. Reject unmapped fish. |
| `fish_name` | `STRING` | `NOT NULL` | Conformed catalogue name | Populate from `fish_catalogue.json` (`name`) rather than raw text. |
| `quantity` | `INTEGER` | `NOT NULL` | Non-zero integer (negative allowed for refunds) | Cast to integer. Reject nulls or `0`. |
| `unit_price_gbp` | `DECIMAL(10,2)` | `NOT NULL` | `>= 0.00` | Strip `£`, commas, and whitespace; cast to `DECIMAL(10,2)`. Compare against `price_list.json` for `order_ts::date`. |
| `discount_pct` | `DECIMAL(5,2)` | `NOT NULL` | `0.00` to `100.00` | Strip `%` if present; coalesce null/blank to `0.00`. |
| `line_total_gbp` | `DECIMAL(10,2)` | `NOT NULL` | Any decimal (negative for refunds) | Strip `£`, commas, and whitespace; cast to `DECIMAL(10,2)`. Must reconcile to `ROUND(quantity * unit_price_gbp * (1 - discount_pct / 100), 2)`. |
| `is_refund` | `BOOLEAN` | `NOT NULL` | `true`, `false` | `true` when `quantity < 0` or `line_total_gbp < 0` (or explicit refund flag/note); otherwise `false`. |
| `notes` | `STRING` | `NULL` | Free text | Trim whitespace; convert empty string to `NULL`. |

## Quarantine Table: `silver.sales_rejected`

No row may be dropped silently. Any row that fails a hard validation rule is routed to `silver.sales_rejected` with:
- All original raw columns (as `VARCHAR`)
- `rejected_reason` (`STRING`, `NOT NULL`) — e.g. `impossible_year`, `unparseable_date`, `unmapped_fish_name`, `invalid_channel`, `line_total_mismatch`, `missing_order_id`, `ambiguous_customer_id`
- `rejected_at` (`TIMESTAMP`, `NOT NULL`) — load timestamp

## Deduplication Rule
Exact duplicate rows across all raw columns are removed before loading `silver.sales` and counted separately as `duplicates_removed` for row-count reconciliation.

## Price List & Reconciliation Checks (Module 6 Tests)
1. **Unique & Not Null:** `(order_id, fish_id)` is unique and not null in `silver.sales`.
2. **Accepted Values:** `channel IN ('walk_in', 'online', 'phone')` and `store_id IN ('S01', 'S02', 'S03')`.
3. **Line Total Reconciliation:** Custom test verifying `ABS(line_total_gbp - ROUND(quantity * unit_price_gbp * (1 - discount_pct / 100), 2)) <= 0.01`.
4. **Price List Check:** Flag or test any row where `unit_price_gbp` disagrees with `price_list.json` active on `order_ts::date`.
