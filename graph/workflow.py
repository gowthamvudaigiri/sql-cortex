"""SQL Cortex's extensible LangGraph orchestration workflow."""

from __future__ import annotations

from collections.abc import Callable
from time import perf_counter

from langgraph.graph import END, START, StateGraph

from agents.aggregator import aggregator_node
from agents.formatter import formatting_node
from agents.optimizer import optimization_node
from agents.security import security_node
from agents.validator import validation_node
from models.schemas import ReviewResponse, ReviewState

NODE_ORDER = ("validation", "security", "optimization", "formatting", "report")


def build_workflow():
    builder = StateGraph(ReviewState)
    builder.add_node("validation", validation_node)
    builder.add_node("security", security_node)
    builder.add_node("optimization", optimization_node)
    builder.add_node("formatting", formatting_node)
    builder.add_node("report", aggregator_node)
    builder.add_edge(START, "validation")
    builder.add_edge("validation", "security")
    builder.add_edge("security", "optimization")
    builder.add_edge("optimization", "formatting")
    builder.add_edge("formatting", "report")
    builder.add_edge("report", END)
    return builder.compile()


workflow = build_workflow()


def analyze_sql(
    sql: str,
    dialect: str,
    on_node_complete: Callable[[str], None] | None = None,
) -> ReviewResponse:
    if not sql.strip():
        raise ValueError("SQL input cannot be empty.")

    started = perf_counter()
    state: ReviewState = {"sql": sql.strip(), "dialect": dialect, "errors": []}
    for update in workflow.stream(state, stream_mode="updates"):
        for node_name, values in update.items():
            state.update(values)
            if on_node_complete:
                on_node_complete(node_name)

    return ReviewResponse(
        **state,
        execution_seconds=perf_counter() - started,
    )

