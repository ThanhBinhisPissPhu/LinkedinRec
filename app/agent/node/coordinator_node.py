from colorama import Fore, Style
import json
import logging

from app.agent.state import AgentState, state_to_dict


logger = logging.getLogger(__name__)

class CoordinatorNode:
    def __init__(self, llm_with_tools):
        self.llm_with_tools = llm_with_tools

    def __call__(self, state: AgentState):
        # logger.info(f"{Fore.RED}-------CoordinatorNode-------{Style.RESET_ALL}")
        # logger.info(f"state: {json.dumps(state_to_dict(state), indent=4, ensure_ascii=False)}")
        current_messages = state["messages"]
        response = self.llm_with_tools.invoke(current_messages)

        # Update the state with the new message
        update_state = {}
        
        update_state["messages"] = response
        update_state["current_step"] = "coordinator"

        return update_state
    