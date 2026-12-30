# Slowly Changing Dimensions (SCD) Strategy

To keep historical reporting accurate without losing past context, the Gold star schema applies **SCD Type 2** to track changes over time on key attributes, and **SCD Type 1** (overwrite in place) for corrections or non-historical metadata.

## Summary of Decisions by Dimension

| Dimension | Attribute(s) | SCD Type | Reasoning |
|---|---|---|---|
| **`dim_customer`** | `delivery_address`, `postcode` | **Type 2** | Every sale must join to the address that was true on the order date (e.g. for accurate delivery-area/regional reporting over time). |
| **`dim_customer`** | `name`, `email`, `phone` | **Type 1** | Typos, formatting fixes, or contact updates overwrite in place so the customer keeps a single clean identity. |
| **`dim_fish`** | `list_price_gbp` | **Type 2** | Built from `data/reference/price_list.json`. Price changes over time must preserve historical list prices so sales can be compared against the price in force on that date. |
| **`dim_fish`** | `name`, `category`, `origin`, `unit`, `msc_certified` | **Type 1** | Catalogue metadata is conformed from `data/reference/fish_catalogue.json` and updated in place if corrected. |
| **`dim_store`** | `store_name`, `area`, `postcode_district`, `opened_on` | **Type 1** | Small, static reference table (`stores.csv`); no historical changes to track. |
| **`dim_channel`** | `channel` | **Type 1** | Static lookup table. |
| **`dim_payment_method`** | `payment_method` | **Type 1** | Static lookup table. |
| **`dim_date`** | All attributes | **Type 0** | Fixed calendar dimension; dates and calendar attributes never change. |

## How SCD Type 2 Rows Work

Every Type 2 dimension (`dim_customer`, `dim_fish`) includes three tracking columns:
- `valid_from` (`date`): the first date this version of the row was active.
- `valid_to` (`date`, nullable): the last date this version was active (`NULL` means it is still active).
- `is_current` (`boolean`): `true` for the active row (`valid_to IS NULL`), `false` for historical rows.

When joining `fact_sales` to a Type 2 dimension, the lookup matches on the natural key **and** the order date:

```sql
order_date >= valid_from
AND (order_date <= valid_to OR valid_to IS NULL)
```

## Sketch: Carp Price Change (6 July 2024) in `dim_fish`

### Before 6 July 2024
One active row exists for Carp (`F05`) at £35.00:

| `fish_key` | `fish_id` | `name` | `list_price_gbp` | `valid_from` | `valid_to` | `is_current` |
|---|---|---|---|---|---|---|
| `5` | `F05` | Carp | `35.00` | `2024-01-01` | `NULL` | `true` |

### On & After 6 July 2024
When the price drops to £15.00, we **close** the old row (`valid_to = 2024-07-05`, `is_current = false`) and **insert** a new row with a new surrogate key (`fish_key = 11`, `valid_from = 2024-07-06`, `valid_to = NULL`, `is_current = true`):

| `fish_key` | `fish_id` | `name` | `list_price_gbp` | `valid_from` | `valid_to` | `is_current` |
|---|---|---|---|---|---|---|
| `5` | `F05` | Carp | `35.00` | `2024-01-01` | `2024-07-05` | `false` |
| `11` | `F05` | Carp | `15.00` | `2024-07-06` | `NULL` | `true` |

### How `fact_sales` Joins to It
- A Carp order on **2024-07-05** matches `fish_key = 5` (£35.00).
- A Carp order on **2024-07-06** matches `fish_key = 11` (£15.00).
