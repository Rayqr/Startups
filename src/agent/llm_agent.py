from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from langchain.agents import initialize_agent, AgentType

from src.rag.retriever import retrieve_company_info
from src.tools.tools import (
    get_top_companies_by_market,
    get_top_companies_by_country,
    get_market_funding_stats,
    get_company_funding_profile,
)

load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)


@tool
def top_companies_market(market: str) -> str:
    """Use this for structured funding questions about a market, such as Software, Biotechnology, Internet, Mobile, or E-Commerce."""
    rows = get_top_companies_by_market(market)

    if not rows:
        return f"No companies found for market: {market}"

    formatted_rows = []
    for row in rows:
        formatted_rows.append(
            f"Name: {row[0]}, Market: {row[1]}, Total Funding USD: {row[2]}, "
            f"Funding Rounds: {row[3]}, Country: {row[4]}"
        )

    return "\n".join(formatted_rows)


@tool
def top_companies_country(country_code: str) -> str:
    """Use this for structured funding questions about a country code, such as USA, CHN, IND, CAN, or GBR."""
    rows = get_top_companies_by_country(country_code)

    if not rows:
        return f"No companies found for country code: {country_code}"

    formatted_rows = []
    for row in rows:
        formatted_rows.append(
            f"Name: {row[0]}, Market: {row[1]}, Total Funding USD: {row[2]}, Country: {row[3]}"
        )

    return "\n".join(formatted_rows)


@tool
def market_stats() -> str:
    """Use this for aggregate funding analysis across markets."""
    rows = get_market_funding_stats()

    if not rows:
        return "No market statistics found."

    formatted_rows = []
    for row in rows:
        formatted_rows.append(
            f"Market: {row[0]}, Company Count: {row[1]}, "
            f"Average Funding USD: {row[2]}, Max Funding USD: {row[3]}"
        )

    return "\n".join(formatted_rows)


@tool
def company_funding_profile(company_name: str) -> str:
    """Use this for structured funding questions about a specific company, such as funding total, funding rounds, country, founded year, and status."""
    rows = get_company_funding_profile(company_name)

    if not rows:
        return f"No funding profile found for company: {company_name}"

    formatted_rows = []
    for row in rows:
        formatted_rows.append(
            f"Name: {row[0]}, Market: {row[1]}, Total Funding USD: {row[2]}, "
            f"Funding Rounds: {row[3]}, Country: {row[4]}, Founded Year: {row[5]}, Status: {row[6]}"
        )

    return "\n".join(formatted_rows)


@tool
def company_info_retrieval_tool(query: str) -> str:
    """Use this for qualitative company questions, such as what a company does, its business model, or business context from stored documents."""
    return retrieve_company_info(query)


tools = [
    top_companies_market,
    top_companies_country,
    market_stats,
    company_funding_profile,
    company_info_retrieval_tool,
]

agent = initialize_agent(
    tools=tools,
    llm=llm,
    agent=AgentType.OPENAI_FUNCTIONS,
    verbose=True,
    agent_kwargs={
        "system_message": (
            "You are a venture intelligence analyst. "
            "Use SQL tools for structured funding data and retrieval tools for qualitative company context. "
            "When the user asks for a memo, organize the answer with these sections when possible: "
            "Company Overview, Funding Profile, Business Context, and Key Takeaways. "
            "Be concise, factual, and analytical."
        )
    },
)

if __name__ == "__main__":
    while True:
        question = input("\nAsk the venture agent: ")

        if question.lower() == "exit":
            break

        response = agent.run(question)

        print("\nAgent response:")
        print(response)