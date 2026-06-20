"""Dialect-aware SQL optimization node."""

from langchain_core.messages import HumanMessage, SystemMessage

from models.schemas import OptimizationResult, ReviewState
from prompts.optimizer_prompt import OPTIMIZER_SYSTEM_PROMPT
from utils.llm import get_llm


def optimization_node(state: ReviewState) -> dict[str, OptimizationResult]:
    validation = state["validation"].model_dump_json(indent=2)
    model = get_llm().with_structured_output(OptimizationResult, method="function_calling")
    result = model.invoke([
        SystemMessage(content=OPTIMIZER_SYSTEM_PROMPT),
        HumanMessage(content=(
            f"Dialect: {state['dialect']}\nValidation context:\n{validation}"
            f"\nOriginal SQL:\n{state['sql']}"
        )),
    ])
    return {"optimization": result}
