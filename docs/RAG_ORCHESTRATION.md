# RAG And Orchestration

Dataquest uses semantic retrieval before SQL generation. The LLM should receive governed context, not raw database dumps.

## RAG Inputs

- Pod configuration.
- Business glossary.
- Metric definitions.
- Table and column descriptions.
- Sensitivity labels.
- Join paths.
- Guardrails.
- Golden query examples.
- Analyst-approved feedback.

## Retrieval Strategy

Version 1 uses hybrid fallback RAG:

- Keyword scoring.
- Normalized token overlap.
- Local cosine-style similarity.
- Oracle-stored semantic documents.

When Oracle `VECTOR` support is available, the retriever can add Oracle AI Vector Search without changing the orchestrator contract.

## Orchestration Contract

Each agent receives and returns typed state. This makes the system inspectable and testable.

The state includes:

- Session ID.
- User question.
- Rephrased question.
- Role and pod.
- Intent.
- Retrieved context.
- Linked metric and schema objects.
- SQL plan.
- Generated SQL.
- Validation result.
- Policy decision.
- Execution result.
- Explanation.
- Chart spec.
- Confidence score.
- Follow-up questions.
- Errors.

