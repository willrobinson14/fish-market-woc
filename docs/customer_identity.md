# Customer Identity Resolution

Because `fish_market_sales.csv` has no `customer_id` and contains namesakes (multiple distinct people sharing the same name), we resolve customer identity using a deterministic fallback rule.

## Proposed `customer_id` Rule

1. **Normalised Email** (`TRIM(LOWER(Email))`) — primary identifier. Also hashed via `SHA-256` to link to `customer_reviews.jsonl`'s `customer_ref`.
2. **Normalised Phone** (strip spaces, hyphens, and non-digit/`+` characters) — used when email is null.
3. **Normalised Name + Postcode** (`LOWER(Customer Name) | UPPER(Postcode)`) — used when both email and phone are null.
4. **Flag as ambiguous** (`name` only, `NO_POSTCODE`) — retained for manual review rather than merging with unrelated customers.

## Test Results (`fish_market_sales.csv`)

- **Total rows tested:** 17,005
- **Distinct `customer_id` values produced:** 1,242

| Match Tier | Rows | % of Rows | Distinct Customers |
|---|---|---|---|
| `1_email` | 16,498 | 97.02% | 899 |
| `2_phone` | 494 | 2.91% | 330 |
| `3_name_postcode` | 5 | 0.03% | 5 |
| `4_ambiguous_name_only` | 8 | 0.05% | 8 |
| **Total** | **17,005** | **100.00%** | **1,242** |

## Data Quality & Ambiguity Findings

- **Shared emails (>1 distinct name):** `0` — email cleanly identifies a single person.
- **Namesakes (same name, >1 distinct email):** **80 names** are shared by multiple customers. Four names (*ben brown*, *lucas ali*, *noah williams*, *nadia lewis*) belong to **3** distinct email addresses each; the remaining 76 belong to **2**.
- **Potential phone-tier inflation:** The 494 rows missing email produced **330** distinct phone-based `customer_id`s. In the warehouse build, we should check whether those phone numbers actually belong to existing email-tier customers (so they merge into the 899 rather than creating duplicate customer rows).
- **Ambiguous rows (missing both email and phone — 13 rows total):**
  - **5 rows with name + postcode:** `FM-002317` (*chloe lewis*, `E1 8HD`), `FM-003368` (*hannah taylor*, `N7 3DN`), `FM-004523` (*omar evans*, `SE16 1EX`), `FM-007411` (*tom moore*, `N19 7YH`), `FM-007797` (*grace davies*, `EC3 8HW`).
    - *Note:* `tom moore` appears in the namesake list (2 distinct emails), so `FM-007411` is especially ambiguous without checking postcode history.
  - **8 rows with name only (`NO_POSTCODE`):** `FM-000040` (*ivy evans*), `FM-001600` (*ivy brown*), `FM-001809` (*mohammed wilson*), `FM-002664` (*rosa baker*), `FM-002667` (*hannah wilson*), `FM-004207` (*nadia ahmed*), `FM-004678` (*priya hughes*), `FM-005212` (*freya davies*).

## Review Linkage Validation (`customer_reviews.jsonl`)

Matching `customer_ref` against `sha256(norm_email)`:
- **Total reviews:** 1,800
- **Unique `customer_ref` values:** 674
- **Matched customers:** **673** (99.85%)
- **Unmatched:** 1 customer (worth checking if their sales rows are missing email or absent from this sales export).
