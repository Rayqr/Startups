from src.rag.retriever import retrieve_company_info_for_company
from src.tools.tools import compare_two_companies
from src.workflows.state import AgentState


def compare_node(state: AgentState) -> AgentState:
    company1 = state.get("company_name")
    company2 = state.get("company_name_2")

    if not company1 or not company2:
        state["compare_result"] = "Comparison requires two company names."
        return state

    rows = compare_two_companies(company1, company2)
    structured_lines = [
        (
            f"Name: {row[0]}, Market: {row[1]}, Total Funding USD: {row[2]}, "
            f"Funding Rounds: {row[3]}, Country: {row[4]}, Founded Year: {row[5]}, Status: {row[6]}"
        )
        for row in rows
    ]
    structured_section = (
        "\n".join(structured_lines) if structured_lines else "No structured comparison data found."
    )

    retrieval1 = retrieve_company_info_for_company(
        company_name=company1,
        query=f"{company1} company overview business model market position",
        k=2,
    )
    retrieval2 = retrieve_company_info_for_company(
        company_name=company2,
        query=f"{company2} company overview business model market position",
        k=2,
    )

    state["compare_result"] = (
        "Structured Comparison Data:\n"
        f"{structured_section}\n\n"
        f"Context for {company1}:\n{retrieval1}\n\n"
        f"Context for {company2}:\n{retrieval2}"
    )
    return state
