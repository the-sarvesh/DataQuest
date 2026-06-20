# Dataquest Architecture

Dataquest is an enterprise analytics reasoning engine, not a simple chat-with-database wrapper.

The architecture follows two reference ideas:

- Oracle semantic-enriched NL2SQL: semantics are shared infrastructure for retrieval, schema linking, SQL generation, validation, and optimization.
- Data Guru-style analytics copilot: pod context, golden query retrieval, multi-model routing, logging, feedback, and health metric review generation.

## High-Level System

```mermaid
flowchart LR
  User["Business User / Analyst"] --> UI["Next.js Dataquest UI"]
  UI --> API["FastAPI Backend"]
  API --> ORCH["Typed Orchestrator"]

  ORCH --> PLAN["Planner Agent"]
  ORCH --> RAG["Semantic RAG Agent"]
  ORCH --> LINK["Schema + Metric Linking Agent"]
  ORCH --> SQLPLAN["SQL Planning Agent"]
  ORCH --> SQLGEN["SQL Generation Agent"]
  ORCH --> CRITIC["SQL Critic / Repair Agent"]
  ORCH --> POLICY["Policy + Guardrail Agent"]
  ORCH --> EXEC["Oracle Query Executor"]
  ORCH --> INSIGHT["Insight + Chart Agent"]

  RAG --> SEM["Oracle Semantic Store"]
  EXEC --> ADB["Oracle Autonomous Database"]
  POLICY --> GOV["Governance Rules"]

  API --> AUDIT["Audit Logs / Traces"]
  API --> FEEDBACK["Feedback Review Queue"]
  API --> EVAL["Evaluation Engine"]
```

## Offline Semantic Enrichment

The offline path prepares enterprise knowledge before a user asks a question.

Inputs:

- Oracle schema metadata.
- Pod/domain YAML configuration.
- Metric definitions.
- Business glossary.
- Guardrail rules.
- Golden SQL queries.
- Historical query logs.
- Analyst-approved feedback.

Outputs:

- Semantic documents for RAG.
- Metric definitions.
- Table and column descriptions.
- Join relationships.
- Sensitivity labels.
- Golden query examples.
- Retrieval-ready chunks with citations.

## Online Reasoning Flow

When a user asks a question:

1. Create a typed reasoning state.
2. Classify intent and complexity.
3. Retrieve pod context, metric definitions, schema docs, guardrails, and golden queries.
4. Link business terms to governed metrics, tables, columns, joins, filters, and time grain.
5. Produce a structured SQL plan.
6. Generate Oracle SQL.
7. Validate and repair SQL if safe.
8. Apply policy and guardrails.
9. Execute only approved read-only SQL.
10. Generate explanation, chart spec, confidence, follow-ups, and audit trace.

## Agent Boundaries

The system uses controlled orchestration. Agents are typed modules, not an autonomous swarm.

- Planner Agent: intent, complexity, and clarification decisions.
- Retrieval Agent: semantic and golden query RAG.
- Schema Linking Agent: metric/table/column/filter mapping.
- SQL Planning Agent: structured SQL plan before SQL text.
- SQL Generation Agent: Oracle SQL generation.
- SQL Critic Agent: validation, semantic drift check, and safe repair.
- Policy Agent: safety decision.
- Execution Agent: read-only Oracle execution.
- Insight Agent: explanation, charts, and follow-up questions.
- Evaluation Agent: correctness, safety, RAG, latency, and efficiency scoring.

