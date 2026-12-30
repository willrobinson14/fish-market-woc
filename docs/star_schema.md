# Gold Star Schema

## Fact Table Grains

- **`fact_sales`:** One row per fish type per order (after removing duplicates), with refunds kept in and flagged with `is_refund`.
- **`fact_reviews`:** One row per review (`sentiment_score` added at end.

## Fact Tables

### `fact_sales`
- **Degenerate Dimension:** `order_id`
- **Foreign Keys:** `order_date_key`, `customer_key`, `fish_key`, `store_key`, `channel_key`, `payment_method_key`
- **Measures:** `quantity`, `unit_price_gbp`, `discount_pct`, `line_total_gbp`, `is_refund`

### `fact_reviews`
- **Degenerate Dimension:** `review_id`
- **Foreign Keys:** `posted_date_key`, `customer_key`, `fish_key`
- **Measures:** `rating`, `likes`, `has_photo`, `sentiment_score` (optional)

## Dimensions

- **`dim_date`** (generated calendar table): `date_key` (PK), `date`, `day_name`, `week`, `month`, `quarter`, `year`[cite: 2]
- **`dim_customer`** (SCD Type 2 on address changes): `customer_key` (PK), `customer_id`, `name`, `email`, `phone`, `delivery_address`, `postcode`, `valid_from`, `valid_to`, `is_current`[cite: 2, 3]
- **`dim_fish`** (SCD Type 2 on `list_price_gbp`, built from `fish_catalogue.json` + `price_list.json`): `fish_key` (PK), `fish_id`, `name`, `category`, `origin`, `unit`, `msc_certified`, `list_price_gbp`, `valid_from`, `valid_to`, `is_current`[cite: 1, 2, 3]
- **`dim_store`** (from `stores.csv`): `store_key` (PK), `store_id`, `store_name`, `area`, `postcode_district`, `opened_on`
- **`dim_channel`**: `channel_key` (PK), `channel`
- **`dim_payment_method`**: `payment_method_key` (PK), `payment_method`

## Star Schema Diagram

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_SALES : order_date_key
    DIM_CUSTOMER ||--o{ FACT_SALES : customer_key
    DIM_FISH ||--o{ FACT_SALES : fish_key
    DIM_STORE ||--o{ FACT_SALES : store_key
    DIM_CHANNEL ||--o{ FACT_SALES : channel_key
    DIM_PAYMENT_METHOD ||--o{ FACT_SALES : payment_method_key

    DIM_DATE ||--o{ FACT_REVIEWS : posted_date_key
    DIM_CUSTOMER ||--o{ FACT_REVIEWS : customer_key
    DIM_FISH ||--o{ FACT_REVIEWS : fish_key

    FACT_SALES {
        string order_id
        int order_date_key FK
        int customer_key FK
        int fish_key FK
        int store_key FK
        int channel_key FK
        int payment_method_key FK
        int quantity
        decimal unit_price_gbp
        decimal discount_pct
        decimal line_total_gbp
        boolean is_refund
    }

    FACT_REVIEWS {
        string review_id
        int posted_date_key FK
        int customer_key FK
        int fish_key FK
        int rating
        int likes
        boolean has_photo
        decimal sentiment_score
    }

    DIM_DATE {
        int date_key PK
        date date
        string day_name
        int week
        int month
        int quarter
        int year
    }

    DIM_CUSTOMER {
        int customer_key PK
        string customer_id
        string name
        string email
        string phone
        string delivery_address
        string postcode
        date valid_from
        date valid_to
        boolean is_current
    }

    DIM_FISH {
        int fish_key PK
        string fish_id
        string name
        string category
        string origin
        string unit
        boolean msc_certified
        decimal list_price_gbp
        date valid_from
        date valid_to
        boolean is_current
    }

    DIM_STORE {
        int store_key PK
        string store_id
        string store_name
        string area
        string postcode_district
        date opened_on
    }

    DIM_CHANNEL {
        int channel_key PK
        string channel
    }

    DIM_PAYMENT_METHOD {
        int payment_method_key PK
        string payment_method
    }
```

## Differences from `docs/target_model.md`

- **Added `dim_payment_method`:** `Payment Method` (e.g. Card, Invoice) exists in `fish_market_sales.csv`, so keeping it as a dimension enables reporting revenue by payment method.
- **Kept extra `fish_catalogue.json` attributes in `dim_fish`:** Included `origin`, `unit`, and `msc_certified` from `data/reference/fish_catalogue.json` for sourcing and sustainability reporting[cite: 1].
- **Sourced `dim_fish` pricing history from `price_list.json`:** `list_price_gbp`, `valid_from`, `valid_to`, and `is_current` (`valid_to IS NULL`) track price changes over time (e.g. Carp dropping from £35 to £15 on 2024-07-06)[cite: 3].
- **Enriched `dim_store` with `stores.csv` attributes:** Included `store_id`, `store_name`, `area`, `postcode_district`, and `opened_on` from `data/reference/stores.csv`.
- **Kept `phone` in `dim_customer`:** Retained because it exists in `fish_market_sales.csv` and serves as a fallback for customer identity when email is missing
