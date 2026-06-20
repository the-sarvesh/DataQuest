# Dataquest

Dataquest is a governed enterprise analytics copilot for payments, checkout, and risk analytics. The project combines Oracle-style semantic-enriched NL2SQL with a Data Guru-style reasoning bot, health metrics generator, golden-query RAG, model routing, feedback, logging, and evaluation.

This repository is being built step by step for a hackathon demo. Each implementation step is documented in `docs/BUILD_LOG.md`.

## What We Are Building

- A FastAPI backend that connects to Oracle Autonomous Database.
- An Oracle-backed semantic store for metrics, table context, golden queries, feedback, and evaluation.
- A deterministic multi-agent orchestration graph for reasoning, retrieval, SQL planning, guardrails, execution, and insights.
- A Next.js frontend for the reasoning bot, metric review generator, semantic catalog, feedback queue, and evaluation dashboard.

## Current Status

Step 1 is the foundation:

- Architecture documentation.
- Oracle setup documentation.
- Backend project skeleton.
- Typed configuration and health endpoint.
- Initial payments domain pack.

## Local Requirements

- Python 3.11+
- Node.js 20+
- Oracle Autonomous Database wallet for live DB access
- OpenAI API key for live LLM mode, with mock mode available for local demos

## Important Secret Handling

Do not commit credentials.

Local secrets should live in:

- `.env`
- `.secrets/oracle_wallet/`

Both are ignored by Git.

