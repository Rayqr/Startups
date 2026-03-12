from typing import Any, Dict, Optional, TypedDict


class AgentState(TypedDict, total=False):
    user_query: str
    tool_name: str

    company_name: Optional[str]
    company_name_2: Optional[str]
    market: Optional[str]
    country_code: Optional[str]
    requested_field: Optional[str]

    structured_result: str
    retrieval_result: str
    compare_result: str
    retrieval_has_evidence: Optional[bool]
    retrieval_company_grounded: Optional[bool]

    final_response: str
    planner_error: Optional[str]
    planner_confidence: Optional[float]
    planner_validation_notes: Optional[str]

    memory: Dict[str, Any]
