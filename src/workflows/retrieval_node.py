from src.rag.retriever import retrieve_company_info, retrieve_company_info_for_company
from src.workflows.state import AgentState


def _has_retrieval_evidence(text: str) -> bool:
    return "[Chunk " in (text or "")


def retrieval_node(state: AgentState) -> AgentState:
    user_query = state.get("user_query", "")
    company_name = state.get("company_name")

    if company_name:
        retrieval_query = f"{company_name} {user_query}".strip()
        company_result = retrieve_company_info_for_company(
            company_name=company_name,
            query=retrieval_query,
            k=3,
        )

        if "No relevant documents found for company" in company_result:
            state["retrieval_company_grounded"] = False
            fallback = retrieve_company_info(query=retrieval_query, k=3)
            state["retrieval_result"] = (
                f"{company_result}\n\nFallback semantic search (unfiltered):\n{fallback}"
            )
        else:
            state["retrieval_company_grounded"] = True
            state["retrieval_result"] = company_result
    else:
        state["retrieval_result"] = retrieve_company_info(query=user_query, k=3)
        state["retrieval_company_grounded"] = None

    state["retrieval_has_evidence"] = _has_retrieval_evidence(state["retrieval_result"])
    return state
