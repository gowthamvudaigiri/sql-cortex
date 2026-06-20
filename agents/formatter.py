"""Enterprise SQL formatting node."""

import sqlglot
from langchain_core.messages import HumanMessage, SystemMessage

from models.schemas import FormattingResult, ReviewState
from prompts.formatter_prompt import FORMATTER_SYSTEM_PROMPT
from utils.llm import get_llm


def formatting_node(state: ReviewState) -> dict[str, FormattingResult]:
    try:
        deterministic_format = sqlglot.transpile(
            state["sql"], read=state["dialect"], write=state["dialect"], pretty=True
        )
        baseline = ";\n\n".join(deterministic_format)
    except sqlglot.errors.SqlglotError:
        baseline = state["sql"]

    model = get_llm().with_structured_output(FormattingResult, method="function_calling")
    result = model.invoke([
        SystemMessage(content=FORMATTER_SYSTEM_PROMPT),
        HumanMessage(content=(
            f"Dialect: {state['dialect']}\nOriginal SQL:\n{state['sql']}"
            f"\nSQLGlot formatting baseline:\n{baseline}"
        )),
    ])
    return {"formatting": result}
