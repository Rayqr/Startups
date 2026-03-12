import json
import os
from typing import Any, Optional

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from src.workflows.state import AgentState

load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
DEBUG_PLANNER = os.getenv("WORKFLOW_DEBUG_PLANNER", "0") == "1"

SQL_SCHEMA_FIELDS = [
    "name",
    "market",
    "funding_total_usd",
    "funding_rounds",
    "country_code",
    "founded_year",
    "status",
]

PLANNER_TOOLS = [
    "structured_lookup",
    "semantic_search",
    "compare_companies",
    "generate_memo",
]


def _extract_json_blob(raw: str) -> str:
    text = raw.strip()
    if not text.startswith("```"):
        return text

    lines = text.splitlines()
    if lines and lines[0].startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].startswith("```"):
        lines = lines[:-1]

    body = "\n".join(lines).strip()
    if body.lower().startswith("json"):
        body = body[4:].strip()
    return body


def _clean_optional(value: Any) -> Optional[str]:
    if value is None:
        return None
    if isinstance(value, str):
        cleaned = value.strip()
        return cleaned if cleaned else None
    return str(value)


def _parse_confidence(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        return None
    return max(0.0, min(1.0, numeric))


def extractor_node(state: AgentState) -> AgentState:
    user_query = state["user_query"]
    memory = state.get("memory", {})

    prompt = f"""
You are a planner for a venture intelligence workflow.

Available tools:
- structured_lookup: Use SQL-like structured data retrieval.
- semantic_search: Use vector-store retrieval for qualitative context.
- compare_companies: Compare two companies using available evidence.
- generate_memo: Produce memo/brief style synthesis from gathered evidence.

Structured data schema (companies table):
- {", ".join(SQL_SCHEMA_FIELDS)}

Vector store purpose:
- Short qualitative company descriptions and business context snippets.
- Best for narrative/background/business-model style queries.

Conversation memory:
- last_company_name: {memory.get("last_company_name")}
- last_company_name_2: {memory.get("last_company_name_2")}
- last_market: {memory.get("last_market")}
- last_country_code: {memory.get("last_country_code")}
- last_tool_name: {memory.get("last_tool_name")}

Decision rubric:
- Use structured_lookup for field values, rankings, top/highest/lowest/most/least, aggregates (count/average/max/min), and filters over market/country/funding/year/status.
- Use semantic_search for what a company does, business model, description, background, strategy, or narrative context.
- Use compare_companies for explicit company comparisons.
- Use generate_memo for explicit memo/report/brief/summary requests.

Return ONLY valid JSON with this exact schema:
{{
  "tool_name": "one of {PLANNER_TOOLS}",
  "company_name": "string or null",
  "company_name_2": "string or null",
  "market": "string or null",
  "country_code": "3-letter code or null",
  "requested_field": "name | market | funding_total_usd | funding_rounds | country_code | founded_year | status | market_stats | market_cap | null",
  "planner_confidence": "number between 0 and 1"
}}

Rules:
- Use memory only if the user explicitly references prior context (for example: "it", "this company", "same market", "same country").
- Return only JSON and no explanation.

User query: "{user_query}"
"""

    response = llm.invoke(prompt)
    raw = response.content if isinstance(response.content, str) else str(response.content)

    try:
        extracted = json.loads(_extract_json_blob(raw))
    except json.JSONDecodeError:
        state["tool_name"] = "generate_memo"
        state["requested_field"] = None
        state["planner_confidence"] = 0.0
        state["planner_error"] = "Planner JSON parsing failed; defaulted to generate_memo."
        if DEBUG_PLANNER:
            print("\nPLANNER DEBUG:")
            print({"raw_response": raw, "error": state["planner_error"]})
        return state

    tool_name = _clean_optional(extracted.get("tool_name"))
    tool_name = tool_name.lower() if tool_name else "generate_memo"

    country_code = _clean_optional(extracted.get("country_code"))
    country_code = country_code.upper() if country_code else None

    state["tool_name"] = tool_name
    state["company_name"] = _clean_optional(extracted.get("company_name"))
    state["company_name_2"] = _clean_optional(extracted.get("company_name_2"))
    state["market"] = _clean_optional(extracted.get("market"))
    state["country_code"] = country_code
    state["requested_field"] = _clean_optional(extracted.get("requested_field"))
    state["planner_confidence"] = _parse_confidence(extracted.get("planner_confidence"))

    if DEBUG_PLANNER:
        print("\nPLANNER DEBUG:")
        print(
            {
                "raw_response": raw,
                "parsed": extracted,
                "planner_tool_name": state.get("tool_name"),
                "planner_requested_field": state.get("requested_field"),
                "planner_confidence": state.get("planner_confidence"),
            }
        )

    return state
