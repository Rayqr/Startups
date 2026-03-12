from src.workflows.state import AgentState
from src.workflows.planner_validation import VALID_TOOLS


def route_tool(state: AgentState) -> AgentState:
    tool_name = (state.get("tool_name") or "").strip()

    if tool_name not in VALID_TOOLS:
        state["planner_error"] = (
            f"Invalid tool_name from planner: {tool_name!r}. Defaulted to generate_memo."
        )
        tool_name = "generate_memo"

    state["tool_name"] = tool_name
    return state
