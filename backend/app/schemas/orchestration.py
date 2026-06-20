from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class IntentType(StrEnum):
    ANALYTICS_QUERY = "analytics_query"
    METRIC_DEFINITION = "metric_definition"
    METRIC_REVIEW = "metric_review"
    FOLLOW_UP = "follow_up"
    UNSAFE_REQUEST = "unsafe_request"
    AMBIGUOUS = "ambiguous"


class PolicyDecision(StrEnum):
    AUTO_RUN = "auto_run"
    PREVIEW_ONLY = "preview_only"
    ASK_CLARIFICATION = "ask_clarification"
    BLOCKED = "blocked"


class RetrievedContext(BaseModel):
    source_id: str
    source_type: str
    title: str
    content: str
    score: float = Field(ge=0)
    citation: str | None = None


class SqlValidationResult(BaseModel):
    is_valid: bool
    decision: PolicyDecision
    reasons: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class ChartSpec(BaseModel):
    chart_type: str
    x_field: str | None = None
    y_field: str | None = None
    series_field: str | None = None


class ReasoningState(BaseModel):
    session_id: str
    user_question: str
    rephrased_question: str | None = None
    role: str = "analyst"
    pod: str = "payments_checkout"
    intent: IntentType | None = None
    retrieved_context: list[RetrievedContext] = Field(default_factory=list)
    linked_metric: str | None = None
    linked_tables: list[str] = Field(default_factory=list)
    sql_plan: dict[str, Any] = Field(default_factory=dict)
    generated_sql: str | None = None
    validation_result: SqlValidationResult | None = None
    execution_result: list[dict[str, Any]] = Field(default_factory=list)
    chart_spec: ChartSpec | None = None
    explanation: str | None = None
    confidence_score: float = Field(default=0, ge=0, le=1)
    follow_up_questions: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)

