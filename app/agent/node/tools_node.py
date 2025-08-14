from colorama import Fore, Style
from langchain_core.messages import ToolMessage
import logging
import json

from app.agent.state import AgentState, state_to_dict

logger = logging.getLogger(__name__)

class ToolsNode:
    def __init__(self, tools_by_name):
        self.tools_by_name = tools_by_name

    def __call__(self, state: AgentState):
        # logger.info(f"{Fore.RED}-------ToolsNode-------{Style.RESET_ALL}")
        # logger.info(f"state: {json.dumps(state_to_dict(state), indent=4, ensure_ascii=False)}")
        current_messages = state["messages"]
        last_message = current_messages[-1]
        if not last_message.tool_calls:
            logger.warning(f"No tool calls found in the last message")
            return state
        
        tool_messages_to_add = []
        tool_calls = last_message.tool_calls
        logger.info(f"tool_calls: {tool_calls}")
        for tool_call in tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]

            tool_result = self.tools_by_name[tool_name].invoke(tool_args)
            logger.info(f"tool_name: {tool_name}")
            logger.info(f"tool_args: {tool_args}")
            logger.info(f"tool_result: {tool_result}")

            tool_messages_to_add.append(ToolMessage(content=tool_result, tool_call_id=tool_call["id"], name=tool_name))

        updated_state = {}
        updated_state["messages"] = tool_messages_to_add
        updated_state["current_step"] = "tools"

        return updated_state