# Gold Star Schema

## Fact Table Grains

- **`fact_sales`:** One row per fish type per order (after removing duplicates), with refunds kept in and flagged with `is_refund`.
- **`fact_reviews`:** One row per review (`sentiment_score` added at the end).
- **`bridge_review_photo_tag`:** One row per tag per review photo (connects `fact_reviews` to `dim_photo_tag` for many-to-many tag analytics).

## Fact & Bridge Tables

### `fact_sales`
- **Degenerate Dimension:** `order_id`
- **Foreign Keys:** `order_date_key`, `customer_key`, `fish_key`, `store_key`, `channel_key`, `payment_method_key`
- **Measures:** `quantity`, `unit_price_gbp`, `discount_pct`, `line_total_gbp`, `is_refund`

### `fact_reviews`
- **Degenerate Dimension:** `review_id`
- **Foreign Keys:** `posted_date_key`, `customer_key`, `fish_key`
- **Measures:** `rating`, `likes`, `has_photo`, `sentiment_score` (optional)

### `bridge_review_photo_tag`
- **Keys:** `review_id` (FK to `fact_reviews`), `tag_key` (FK to `dim_photo_tag`)
- **Purpose:** Many-to-many bridge allowing tag-level analysis (e.g. average rating or likes per photo tag) without duplicating rows in `fact_reviews`.

## Dimensions

- **`dim_date`** (generated calendar table): `date_key` (PK), `date`, `day_name`, `week`, `month`, `quarter`, `year`
- **`dim_customer`** (SCD Type 2 on address changes): `customer_key` (PK), `customer_id`, `name`, `email`, `phone`, `delivery_address`, `postcode`, `valid_from`, `valid_to`, `is_current`
- **`dim_fish`** (SCD Type 2 on `list_price_gbp`, built from `fish_catalogue.json` + `price_list.json`): `fish_key` (PK), `fish_id`, `name`, `category`, `origin`, `unit`, `msc_certified`, `list_price_gbp`, `valid_from`, `valid_to`, `is_current`
- **`dim_store`** (from `stores.csv`): `store_key` (PK), `store_id`, `store_name`, `area`, `postcode_district`, `opened_on`
- **`dim_channel`**: `channel_key` (PK), `channel`
- **`dim_payment_method`**: `payment_method_key` (PK), `payment_method`
- **`dim_photo_tag`** (from `customer_reviews.jsonl` `photo.tags`): `tag_key` (PK), `tag`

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

    FACT_REVIEWS ||--o{ BRIDGE_REVIEW_PHOTO_TAG : review_id
    DIM_PHOTO_TAG ||--o{ BRIDGE_REVIEW_PHOTO_TAG : tag_key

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
        string review_id PK
        int posted_date_key FK
        int customer_key FK
        int fish_key FK
        int rating
        int likes
        boolean has_photo
        decimal sentiment_score
    }

    BRIDGE_REVIEW_PHOTO_TAG {
        string review_id PK, FK
        int tag_key PK, FK
    }

    DIM_PHOTO_TAG {
        int tag_key PK
        string tag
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
