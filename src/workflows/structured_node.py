from typing import Optional

from src.tools.tools import (
    get_company_funding_profile,
    get_market_funding_stats,
    get_top_companies_by_country,
    get_top_companies_by_funding,
    get_top_companies_by_market,
)
from src.workflows.state import AgentState

FIELD_INDEX = {
    "name": 0,
    "market": 1,
    "funding_total_usd": 2,
    "funding_rounds": 3,
    "country_code": 4,
    "founded_year": 5,
    "status": 6,
}

FIELD_ALIASES = {
    "funding": "funding_total_usd",
    "funding_total": "funding_total_usd",
    "total_funding": "funding_total_usd",
    "rounds": "funding_rounds",
    "founded": "founded_year",
    "founded year": "founded_year",
    "country": "country_code",
}

UNAVAILABLE_FIELDS = {"market_cap"}


def _normalize_requested_field(raw: Optional[str]) -> Optional[str]:
    if raw is None:
        return None
    cleaned = raw.strip().lower().replace("-", "_")
    return FIELD_ALIASES.get(cleaned, cleaned)


def _format_profile_row(row) -> str:
    return (
        f"Name: {row[0]}, Market: {row[1]}, Total Funding USD: {row[2]}, "
        f"Funding Rounds: {row[3]}, Country: {row[4]}, Founded Year: {row[5]}, Status: {row[6]}"
    )

def structured_lookup_node(state: AgentState) -> AgentState:
    user_query = state.get("user_query", "").lower()
    requested_field = _normalize_requested_field(state.get("requested_field"))
    company_name = state.get("company_name")
    market = state.get("market")
    country_code = state.get("country_code")

    if company_name:
        rows = get_company_funding_profile(company_name)
        if not rows:
            state["structured_result"] = f"No structured profile found for {company_name}."
            return state

        if requested_field in UNAVAILABLE_FIELDS:
            state["structured_result"] = (
                f"Requested field '{requested_field}' is not available in the structured dataset for {company_name}. "
                "Available structured fields: name, market, funding_total_usd, funding_rounds, country_code, founded_year, status."
            )
            return state

        if requested_field in FIELD_INDEX:
            idx = FIELD_INDEX[requested_field]
            lines = [f"Name: {row[0]}, {requested_field}: {row[idx]}" for row in rows]
            state["structured_result"] = "\n".join(lines)
            return state

        state["structured_result"] = "\n".join(_format_profile_row(row) for row in rows)
        return state

    if market:
        rows = get_top_companies_by_market(market) or get_top_companies_by_market(market.title())
        if not rows:
            state["structured_result"] = f"No structured results found for market: {market}."
            return state

        lines = [
            f"Name: {row[0]}, Market: {row[1]}, Total Funding USD: {row[2]}, "
            f"Funding Rounds: {row[3]}, Country: {row[4]}"
            for row in rows
        ]
        state["structured_result"] = "\n".join(lines)
        return state

    if country_code:
        rows = get_top_companies_by_country(country_code.upper())
        if not rows:
            state["structured_result"] = f"No structured results found for country code: {country_code}."
            return state

        lines = [
            f"Name: {row[0]}, Market: {row[1]}, Total Funding USD: {row[2]}, Country: {row[3]}"
            for row in rows
        ]
        state["structured_result"] = "\n".join(lines)
        return state

    market_stats_intent = requested_field == "market_stats" or any(
        phrase in user_query
        for phrase in [
            "market stats",
            "funding stats",
            "across markets",
            "average funding",
            "by market",
        ]
    )

    if market_stats_intent:
        rows = get_market_funding_stats()
        if not rows:
            state["structured_result"] = "No market funding statistics found."
            return state

        lines = [
            f"Market: {row[0]}, Company Count: {row[1]}, "
            f"Average Funding USD: {row[2]}, Max Funding USD: {row[3]}"
            for row in rows
        ]
        state["structured_result"] = "\n".join(lines)
        return state

    rows = get_top_companies_by_funding()
    if not rows:
        state["structured_result"] = "No top-funded company results found."
        return state

    lines = [
        f"Name: {row[0]}, Market: {row[1]}, Total Funding USD: {row[2]}, Country: {row[3]}"
        for row in rows
    ]
    state["structured_result"] = "\n".join(lines)
    return state
