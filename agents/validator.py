"""SQL correctness validation node."""

from __future__ import annotations

import sqlglot
from langchain_core.messages import HumanMessage, SystemMessage

from models.schemas import Finding, ReviewState, Severity, ValidationResult
from prompts.validator_prompt import VALIDATOR_SYSTEM_PROMPT
from utils.llm import get_llm


def validation_node(state: ReviewState) -> dict[str, ValidationResult]:
    sql, dialect = state["sql"], state["dialect"]
    try:
        statements = sqlglot.parse(sql, read=dialect)
        statement_type = statements[0].key.upper() if statements else None
        parser_context = f"SQLGlot parsed {len(statements)} statement(s) successfully."
    except sqlglot.errors.ParseError as exc:
        return {"validation": ValidationResult(
            is_valid=False,
            summary="The query contains a syntax error and should not be executed.",
            parsed_statement_type=None,
            findings=[Finding(
                severity=Severity.CRITICAL,
                category="syntax",
                message=str(exc),
                recommendation="Correct the syntax for the selected dialect, then review again.",
            )],
        )}

    model = get_llm().with_structured_output(ValidationResult, method="function_calling")
    result = model.invoke([
        SystemMessage(content=VALIDATOR_SYSTEM_PROMPT),
        HumanMessage(content=f"Dialect: {dialect}\nParser: {parser_context}\nSQL:\n{sql}"),
    ])
    if result.parsed_statement_type is None:
        result.parsed_statement_type = statement_type
    return {"validation": result}
