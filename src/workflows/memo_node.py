from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from src.workflows.state import AgentState

load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)


def memo_node(state: AgentState) -> AgentState:
    prompt = f"""
You are a venture intelligence analyst.

You must answer ONLY using the evidence below.
Do not use outside knowledge.
If evidence is missing, state that explicitly.

Planner output:
- tool_name: {state.get("tool_name", "")}
- planner_error: {state.get("planner_error", "")}

User query:
{state.get("user_query", "")}

Structured lookup evidence:
{state.get("structured_result", "")}

Semantic search evidence:
{state.get("retrieval_result", "")}

Comparison evidence:
{state.get("compare_result", "")}

Rules:
1. Ground every claim in provided evidence.
2. If an evidence block is empty, say that block had no usable evidence.
3. If user requested memo/report/brief style, use sections when relevant:
- Company Overview
- Funding Profile
- Business Context
- Key Takeaways
4. For semantic evidence, reference chunk labels when possible (e.g., [Chunk 1]).
"""

    response = llm.invoke(prompt)
    state["final_response"] = response.content.strip()
    return state
