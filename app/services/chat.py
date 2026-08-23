import uuid
from typing import TypedDict

try:
    from langgraph.graph import END, START, StateGraph
except ImportError:  # pragma: no cover
    StateGraph = None
    START = END = None


class ChatState(TypedDict, total=False):
    message: str
    context: str
    intent: str
    answer: str


def _classify(state: ChatState) -> ChatState:
    terms = ("resume", "job description", "jd", "skill", "document", "experience")
    state["intent"] = "document" if any(term in state["message"].lower() for term in terms) or state.get("context") else "general"
    return state


def _generate(state: ChatState) -> ChatState:
    question = state["message"]
    if state["intent"] == "document" and state.get("context"):
        state["answer"] = f"Based on your uploaded context: {state['context'][:500]}\n\nFor your question, focus on the requirements explicitly named in the job description and turn each gap into a small practice task."
    else:
        state["answer"] = f"A practical way to approach '{question}' is to define the core concept, relate it to a backend example, and explain the trade-offs. Add one concrete example from your own project when answering in an interview."
    return state


def build_workflow():
    if StateGraph is None:
        return None
    graph = StateGraph(ChatState)
    graph.add_node("classify", _classify)
    graph.add_node("generate", _generate)
    graph.add_edge(START, "classify")
    graph.add_edge("classify", "generate")
    graph.add_edge("generate", END)
    return graph.compile()


WORKFLOW = build_workflow()


def respond(message: str, context: str | None = None) -> tuple[str, str]:
    state = {"message": message, "context": context or ""}
    result = WORKFLOW.invoke(state) if WORKFLOW else _generate(_classify(state))
    return result["answer"], result["intent"]


def conversation_id() -> str:
    return str(uuid.uuid4())
