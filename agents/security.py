"""SQL security review node."""

from langchain_core.messages import HumanMessage, SystemMessage

from models.schemas import ReviewState, SecurityResult
from prompts.security_prompt import SECURITY_SYSTEM_PROMPT
from utils.llm import get_llm


def security_node(state: ReviewState) -> dict[str, SecurityResult]:
    model = get_llm().with_structured_output(SecurityResult, method="function_calling")
    result = model.invoke([
        SystemMessage(content=SECURITY_SYSTEM_PROMPT),
        HumanMessage(content=f"Dialect: {state['dialect']}\nSQL:\n{state['sql']}"),
    ])
    return {"security": result}
