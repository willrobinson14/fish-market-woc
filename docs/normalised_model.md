# Normalised (3NF) Operational Database Model

This Mermaid ER diagram models the fish market as a normalised (3NF) operational database, separating repeating attributes (customer details, fish metadata, store, sales channel, and payment method) into their own tables so each fact is stored once.

```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER : places
    STORE ||--o{ ORDER : fulfils
    SALES_CHANNEL ||--o{ ORDER : receives
    PAYMENT_METHOD ||--o{ ORDER : pays_with
    ORDER ||--|{ ORDER_LINE : contains
    FISH ||--o{ ORDER_LINE : sold_in
    FISH ||--o{ FISH_PRICE : priced_by
    CUSTOMER ||--o{ REVIEW : writes
    FISH ||--o{ REVIEW : rated_on

    CUSTOMER {
        string customer_id PK
        string customer_name
        string email
        string phone
        string delivery_address
        string postcode
        string customer_ref
    }

    STORE {
        string store_id PK
        string store_name
        string area
        string postcode_district
        date opened_on
    }

    SALES_CHANNEL {
        int channel_id PK
        string channel_name
    }

    PAYMENT_METHOD {
        int payment_method_id PK
        string payment_method_name
    }

    FISH {
        string fish_id PK
        string name
        string category
        string origin
        string unit
        boolean msc_certified
    }

    FISH_PRICE {
        string fish_id PK, FK
        date valid_from PK
        date valid_to
        decimal price_gbp
    }

    ORDER {
        string order_id PK
        date order_date
        string customer_id FK
        string store_id FK
        int channel_id FK
        int payment_method_id FK
        string notes
    }

    ORDER_LINE {
        string order_id PK, FK
        string fish_id PK, FK
        int quantity
        decimal unit_price
        decimal discount
        decimal line_total
    }

    REVIEW {
        string review_id PK
        timestamp posted_at
        string customer_id FK
        string customer_ref
        string fish_id FK
        int rating
        string title
        string text
        int likes
        string photo
    }
