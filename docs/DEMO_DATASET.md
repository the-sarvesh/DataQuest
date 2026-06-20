# DataQuest Demo Dataset

This dataset is loaded into the `DATAQUEST_APP` Oracle schema for the hackathon demo.

It complements Oracle Autonomous Database sample/marketplace-style retail data with a governed analytics dataset that is safe to recreate.

| Table | Rows |
| --- | ---: |
| `merchants` | 300 |
| `products` | 400 |
| `inventory_snapshots` | 1,600 |
| `orders` | 12,000 |
| `order_items` | 30,056 |
| `payment_attempts` | 12,000 |
| `refunds` | 522 |
| `chargebacks` | 10 |
| `support_tickets` | 1,800 |
| `campaign_daily_metrics` | 3,600 |

## Demo Coverage

- Payments and checkout reliability.
- Refunds and chargebacks.
- Merchant segmentation and regional performance.
- Retail orders, products, and inventory.
- Support operations and campaign performance.

## Safety

The generated customer emails use the reserved `example.test` domain and are synthetic.
The loader is deterministic except for the local generated database password.
