from app.agent.state import AgentState
from app.utils.config import load_config

import logging
from colorama import Fore, Style

logger = logging.getLogger(__name__)

config = load_config()
MAX_RECURSION_DEPTH = int(config.get("max_recursion_depth", "value"))

def routes_from_coordinator(state: AgentState):
    logger.info(f"{Fore.RED}-------routes_from_coordinator-------{Style.RESET_ALL}")
    logger.info(f"state: {state}")
    if state["recursion_depth"] >= MAX_RECURSION_DEPTH:
        return "end"
    else:
        if state["messages"][-1].tool_calls:
            state["recursion_depth"] += 1
            return "tools"
        else:
            return "end"
        