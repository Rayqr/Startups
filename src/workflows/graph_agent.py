from src.workflows.compare_node import compare_node
from src.workflows.extractor_node import extractor_node
from src.workflows.memory import ConversationMemory
from src.workflows.memory_node import resolve_memory_references, update_memory_from_state
from src.workflows.memo_node import memo_node
from src.workflows.planner_validation import validate_and_maybe_fallback_plan
from src.workflows.retrieval_node import retrieval_node
from src.workflows.router import route_tool
from src.workflows.state import AgentState
from src.workflows.structured_node import structured_lookup_node

conversation_memory = ConversationMemory()


def dispatch_tool(state: AgentState) -> AgentState:
    tool_name = state.get("tool_name")

    if tool_name == "structured_lookup":
        return structured_lookup_node(state)

    if tool_name == "semantic_search":
        state = retrieval_node(state)

        # Execution-time fallback: if semantic retrieval has no evidence for a
        # named company, run structured lookup so we still return grounded facts.
        if state.get("company_name") and not state.get("retrieval_company_grounded", False):
            state = structured_lookup_node(state)
            notes = state.get("planner_validation_notes") or ""
            fallback_note = "execution_fallback:semantic_to_structured_no_retrieval"
            state["planner_validation_notes"] = (
                f"{notes}; {fallback_note}".strip("; ").strip()
            )

        return state

    if tool_name == "compare_companies":
        return compare_node(state)

    if tool_name == "generate_memo":
        state = structured_lookup_node(state)
        state = retrieval_node(state)
        return state

    state["planner_error"] = f"Unsupported tool_name at dispatch: {tool_name!r}."
    return state


def run_graph_agent(user_query: str) -> str:
    state: AgentState = {
        "user_query": user_query,
        "memory": conversation_memory.get_memory(),
    }

    state = extractor_node(state)
    state = resolve_memory_references(state)
    state = validate_and_maybe_fallback_plan(state)
    state = route_tool(state)

    print("\nPLANNER STATE:")
    print(
        {
            "tool_name": state.get("tool_name"),
            "company_name": state.get("company_name"),
            "company_name_2": state.get("company_name_2"),
            "market": state.get("market"),
            "country_code": state.get("country_code"),
            "requested_field": state.get("requested_field"),
            "planner_confidence": state.get("planner_confidence"),
            "planner_validation_notes": state.get("planner_validation_notes"),
        }
    )

    state = dispatch_tool(state)
    state = memo_node(state)

    update_memory_from_state(state, conversation_memory)

    print("\nUPDATED MEMORY:")
    print(conversation_memory.get_memory())

    return state["final_response"]


if __name__ == "__main__":
    while True:
        question = input("\nAsk the workflow agent (or type 'exit'): ")
        if question.lower() == "exit":
            break

        response = run_graph_agent(question)
        print("\nWorkflow Agent Response:\n")
        print(response)
