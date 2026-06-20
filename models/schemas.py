"""Pydantic contracts shared by agents, workflow, and UI."""

from __future__ import annotations

from enum import Enum
from typing import Annotated, Literal, TypedDict

from pydantic import BaseModel, Field


class Severity(str, Enum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Finding(BaseModel):
    severity: Severity
    category: str = Field(min_length=1)
    message: str = Field(min_length=1)
    recommendation: str = Field(min_length=1)
    line: int | None = Field(default=None, ge=1)


class ValidationResult(BaseModel):
    is_valid: bool
    summary: str
    findings: list[Finding] = Field(default_factory=list)
    parsed_statement_type: str | None = None


class OptimizationResult(BaseModel):
    summary: str
    findings: list[Finding] = Field(default_factory=list)
    optimized_sql: str
    changes_made: list[str] = Field(default_factory=list)
    estimated_impact: Literal["none", "low", "medium", "high"] = "none"


class SecurityResult(BaseModel):
    summary: str
    risk_level: Severity
    findings: list[Finding] = Field(default_factory=list)
    safe_to_execute: bool


class FormattingResult(BaseModel):
    summary: str
    formatted_sql: str
    conventions_applied: list[str] = Field(default_factory=list)


class FinalReport(BaseModel):
    executive_summary: str
    quality_score: int = Field(ge=0, le=100)
    production_readiness: Literal["ready", "ready_with_changes", "not_ready"]
    critical_actions: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)


class AgentError(BaseModel):
    agent: str
    message: str


class ReviewState(TypedDict, total=False):
    sql: str
    dialect: str
    validation: ValidationResult
    security: SecurityResult
    optimization: OptimizationResult
    formatting: FormattingResult
    report: FinalReport
    errors: Annotated[list[AgentError], lambda left, right: left + right]


class ReviewResponse(BaseModel):
    sql: str
    dialect: str
    validation: ValidationResult
    security: SecurityResult
    optimization: OptimizationResult
    formatting: FormattingResult
    report: FinalReport
    errors: list[AgentError] = Field(default_factory=list)
    execution_seconds: float = Field(ge=0)

