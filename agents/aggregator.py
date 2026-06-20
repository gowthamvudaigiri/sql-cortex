"""Final report aggregation node."""

from langchain_core.messages import HumanMessage, SystemMessage

from models.schemas import FinalReport, ReviewState
from prompts.aggregator_prompt import AGGREGATOR_SYSTEM_PROMPT
from utils.llm import get_llm


def aggregator_node(state: ReviewState) -> dict[str, FinalReport]:
    context = "\n\n".join([
        "VALIDATION\n" + state["validation"].model_dump_json(indent=2),
        "SECURITY\n" + state["security"].model_dump_json(indent=2),
        "OPTIMIZATION\n" + state["optimization"].model_dump_json(indent=2),
        "FORMATTING\n" + state["formatting"].model_dump_json(indent=2),
    ])
    model = get_llm().with_structured_output(FinalReport, method="function_calling")
    result = model.invoke([
        SystemMessage(content=AGGREGATOR_SYSTEM_PROMPT),
        HumanMessage(content=f"Dialect: {state['dialect']}\n\n{context}"),
    ])
    return {"report": result}
