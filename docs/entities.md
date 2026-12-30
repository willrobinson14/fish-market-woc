# Business Entities

| Entity | Natural Key | Attributes | Source |
|---|---|---|---|
| **Customer** | None (surrogate `customer_id` needed; `customer_ref` hash exists in reviews) | `customer_name`, `email`, `phone`, `delivery_address`, `postcode`, `customer_ref` | `data/raw/fish_market_sales.csv`, `data/raw/customer_reviews.jsonl` |
| **Order** | `order_id` | `order_date`, `notes` (+ FKs to customer, store, channel, payment method) | `data/raw/fish_market_sales.csv`, `stream/order_events.jsonl` |
| **Order Line** | `(order_id, fish_id)` for CSV; `event_id` for stream | `quantity`, `unit_price`, `discount`, `line_total`, `event_type`, `event_time`, `event_id` | `data/raw/fish_market_sales.csv`, `stream/order_events.jsonl` |
| **Fish** | `fish_id` (e.g. `F01`) | `name`, `category`, `origin`, `unit`, `msc_certified` | `data/reference/fish_catalogue.json`, `data/raw/fish_market_sales.csv` |
| **Fish Price** | `(fish_id, valid_from)` | `fish`, `price_gbp`, `valid_from`, `valid_to` | `data/reference/price_list.json` |
| **Store** | `store_id` (e.g. `S01`) | `store_name`, `area`, `postcode_district`, `opened_on` | `data/reference/stores.csv`, `data/raw/fish_market_sales.csv` |
| **Sales Channel** | `channel_name` (cleaned) | `channel_name` | `data/raw/fish_market_sales.csv`, `stream/order_events.jsonl` |
| **Payment Method** | `payment_method_name` | `payment_method_name` | `data/raw/fish_market_sales.csv` |
| **Review** | `review_id` (e.g. `R01012`) | `posted_at`, `customer_name`, `customer_ref`, `fish`, `fish_id`, `rating`, `title`, `text`, `likes` | `data/raw/customer_reviews.jsonl`, `data/reference/fish_catalogue.json` |
| **Review Photo** | `(review_id, file)` | `file`, `width`, `height` | `data/raw/customer_reviews.jsonl` |
| **Review Photo Tag** | `(review_id, file, tag)` | `tag` | `data/raw/customer_reviews.jsonl` |
