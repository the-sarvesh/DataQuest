# Dataquest Build Log

This file records each build step so the project can be explained during the hackathon.

## Step 1: Foundation

Goal: create the documented project foundation before adding complex orchestration.

What this step adds:

- Project-level README.
- Architecture document.
- Oracle setup document.
- Backend FastAPI skeleton.
- Environment configuration shape.
- Initial payments checkout domain pack.
- A `/health` endpoint that reports app, LLM, and Oracle configuration readiness.

Why this matters:

- Enterprise analytics tools need traceability. The documentation starts with the system design, not after the code is finished.
- Oracle wallet and API secrets must be handled locally and kept out of Git.
- The backend needs explicit service boundaries before adding RAG and multi-agent orchestration.

What is not done yet:

- No live Oracle connection is attempted until the wallet and `.env` are configured.
- No SQL generation or query execution yet.
- No frontend yet.

## Step 2: Oracle Access And Demo Data

Goal: move the project from admin-only connectivity to a dedicated Oracle application schema with enough data for an enterprise analytics demo.

What this step adds:

- OCI CLI profile `DEFAULT` connected to the Mumbai Autonomous Database.
- Oracle wallet extracted under `.secrets/oracle_wallet/`.
- Dedicated database user `DATAQUEST_APP`.
- Local `.env` updated so the backend connects as `DATAQUEST_APP`, not `ADMIN`.
- Repeatable loader script at `backend/scripts/setup_oracle_demo.py`.
- Synthetic marketplace-style enterprise dataset documented in `docs/DEMO_DATASET.md`.
- Semantic views matching the initial payments domain pack:
  - `dim_merchants`
  - `fact_payments`
  - `fact_refunds`
  - `fact_chargebacks`

Why this matters:

- The app should not use the `ADMIN` account for normal runtime queries.
- The demo now has realistic domains for NL2SQL and semantic retrieval: checkout, payments, refunds, chargebacks, inventory, orders, support, and campaigns.
- The loader is deterministic and can be rerun before demos.

Verification:

- Backend Oracle health check succeeds.
- `DATAQUEST_APP.fact_payments` has 12,000 rows.
- `DATAQUEST_APP.orders` has 12,000 rows.
- `DATAQUEST_APP.order_items` has 30,056 rows.
