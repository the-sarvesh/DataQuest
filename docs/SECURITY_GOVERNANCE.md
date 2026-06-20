# Security And Governance

Dataquest is designed around governance-first analytics.

## Secret Handling

- `.env` is local only.
- `.secrets/` is local only.
- Oracle wallets are never committed.
- User DB passwords are never logged or stored.

## SQL Guardrails

The guardrail engine will block or downgrade:

- Write queries.
- DDL.
- `SELECT *`.
- Sensitive columns.
- Forbidden tables.
- Missing date filters on fact tables.
- Unbounded raw detail queries.
- Excessive joins.
- Broad expensive scans.

## LLM Data Protection

The LLM receives:

- Metric definitions.
- Schema descriptions.
- Approved examples.
- SQL plans.
- Aggregate summaries.

The LLM should not receive:

- Raw PII rows.
- Oracle wallet contents.
- DB passwords.
- Unredacted sensitive values.

