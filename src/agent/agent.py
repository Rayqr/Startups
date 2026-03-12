from src.tools.tools import (
    get_top_companies_by_funding,
    get_top_companies_in_market,
    get_recently_funded_companies,
    get_companies_founded_after,
)


def venture_agent(user_query: str):
    query_lower = user_query.lower()

    if "top funded" in query_lower:
        return get_top_companies_by_funding()

    elif "software" in query_lower:
        return get_top_companies_in_market("Software")

    elif "recent" in query_lower or "recently funded" in query_lower:
        return get_recently_funded_companies()

    elif "founded after" in query_lower:
        # simple version: hardcode 2018 for now
        return get_companies_founded_after(2018)

    else:
        return "Sorry, I do not understand that query yet."


if __name__ == "__main__":
    while True:
        user_input = input("\nAsk the venture agent a question (or type 'exit'): ")

        if user_input.lower() == "exit":
            break

        result = venture_agent(user_input)
        print("\nResult:")
        print(result)