import re

from src.workflows.state import AgentState

PRONOUN_PATTERN = re.compile(r"\b(it|this company|that company|this one|that one)\b")


def resolve_memory_references(state: AgentState) -> AgentState:
    query = state.get("user_query", "")
    query_lower = query.lower()
    memory = state.get("memory", {})

    last_company = memory.get("last_company_name")
    last_company_2 = memory.get("last_company_name_2")
    last_market = memory.get("last_market")
    last_country = memory.get("last_country_code")

    if not state.get("company_name") and PRONOUN_PATTERN.search(query_lower):
        if last_company:
            state["company_name"] = last_company

    if not state.get("market") and "same market" in query_lower and last_market:
        state["market"] = last_market

    if not state.get("country_code") and "same country" in query_lower and last_country:
        state["country_code"] = last_country

    if state.get("tool_name") == "compare_companies":
        if not state.get("company_name") and last_company:
            state["company_name"] = last_company

        if not state.get("company_name_2") and last_company_2:
            state["company_name_2"] = last_company_2

    return state


def update_memory_from_state(state: AgentState, memory_obj) -> None:
    memory_obj.update(
        company_name=state.get("company_name"),
        company_name_2=state.get("company_name_2"),
        market=state.get("market"),
        country_code=state.get("country_code"),
        tool_name=state.get("tool_name"),
    )
