from typing import TypedDict, Annotated
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    recursion_depth: int
    current_step: str

def state_to_dict(state: AgentState) -> dict:
    serializable_state = {}
    for key, value in state.items():
        if key == "messages":
            serializable_state[key] = [
                {
                    "type": type(msg).__name__,
                    "content": msg.content,
                    "additional_kwargs": msg.additional_kwargs,
                    "response_metadata": msg.response_metadata
                } for msg in value
            ]
        else:
            serializable_state[key] = value
    return serializable_state