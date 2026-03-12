import re
from typing import Optional

from src.workflows.state import AgentState

VALID_TOOLS = {
    "structured_lookup",
    "semantic_search",
    "compare_companies",
    "generate_memo",
}

VALID_REQUESTED_FIELDS = {
    "name",
    "market",
    "funding_total_usd",
    "funding_rounds",
    "country_code",
    "founded_year",
    "status",
    "market_stats",
    "market_cap",
    None,
}

FIELD_ALIASES = {
    "market_capitalization": "market_cap",
    "market_capitalisation": "market_cap",
    "total_funding": "funding_total_usd",
    "funding": "funding_total_usd",
    "rounds": "funding_rounds",
    "founded": "founded_year",
}

COMPARE_PATTERN = re.compile(r"\b(compare|vs|versus)\b")


def _normalize_requested_field(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None

    if not isinstance(value, str):
        value = str(value)

    normalized = value.strip().lower().replace("-", "_")
    if not normalized:
        return None

    return FIELD_ALIASES.get(normalized, normalized)


def _has_structured_intent(query: str) -> bool:
    q = query.lower()
    markers = [
        "top",
        "highest",
        "lowest",
        "most",
        "least",
        "count",
        "average",
        "avg",
        "max",
        "min",
        "rank",
        "ranking",
        "how many",
        "funding",
        "founded year",
        "status",
        "country code",
        "market cap",
        "valuation",
    ]
    return any(marker in q for marker in markers)


def _has_semantic_intent(query: str) -> bool:
    q = query.lower()
    markers = [
        "what does",
        "business model",
        "describe",
        "description",
        "background",
        "strategy",
        "overview",
        "narrative",
    ]
    return any(marker in q for marker in markers)


def _fallback_tool(query: str, requested_field: Optional[str]) -> str:
    q = query.lower()

    if COMPARE_PATTERN.search(q):
        return "compare_companies"

    if any(marker in q for marker in ["memo", "brief", "report", "summary", "summarize"]):
        return "generate_memo"

    if requested_field is not None or _has_structured_intent(q):
        return "structured_lookup"

    if _has_semantic_intent(q):
        return "semantic_search"

    return "generate_memo"


def validate_and_maybe_fallback_plan(
    state: AgentState,
    confidence_threshold: float = 0.55,
) -> AgentState:
    query = state.get("user_query", "")
    notes = []
    inconsistent = False

    tool_name = (state.get("tool_name") or "").strip().lower()
    requested_field = _normalize_requested_field(state.get("requested_field"))

    if tool_name not in VALID_TOOLS:
        notes.append(f"invalid_tool:{tool_name or '<empty>'}")
        tool_name = "generate_memo"
        inconsistent = True

    if requested_field not in VALID_REQUESTED_FIELDS:
        notes.append(f"invalid_requested_field:{requested_field}")
        requested_field = None

    country_code = state.get("country_code")
    if country_code and not re.fullmatch(r"[A-Za-z]{3}", str(country_code).strip()):
        notes.append(f"invalid_country_code:{country_code}")
        state["country_code"] = None

    if COMPARE_PATTERN.search(query.lower()) and tool_name != "compare_companies":
        notes.append("compare_marker_forced_tool")
        tool_name = "compare_companies"

    if requested_field is not None and tool_name == "semantic_search":
        notes.append("structured_field_forced_structured_lookup")
        tool_name = "structured_lookup"

    if tool_name == "semantic_search" and _has_structured_intent(query):
        notes.append("semantic_search_conflicts_with_structured_intent")
        inconsistent = True

    if tool_name == "structured_lookup" and _has_semantic_intent(query) and requested_field is None:
        notes.append("structured_lookup_conflicts_with_semantic_intent")
        inconsistent = True

    confidence = state.get("planner_confidence")
    low_confidence = isinstance(confidence, (int, float)) and float(confidence) < confidence_threshold

    if low_confidence:
        notes.append(f"low_confidence:{float(confidence):.2f}")

    if low_confidence or inconsistent:
        fallback = _fallback_tool(query, requested_field=requested_field)
        if fallback != tool_name:
            notes.append(f"fallback_tool:{fallback}")
            tool_name = fallback
        else:
            notes.append("fallback_tool:no_change")

    state["tool_name"] = tool_name
    state["requested_field"] = requested_field
    state["planner_validation_notes"] = "; ".join(notes) if notes else None

    return state
