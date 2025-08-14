from typing import Dict, Any, List, Optional
from colorama import Fore, Style
import logging
import os
from dotenv import load_dotenv

from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.postgres import PostgresSaver

from app.agent.node.coordinator_node import CoordinatorNode
from app.agent.node.tools_node import ToolsNode
from app.agent.tools import TOOLS_BY_NAME
from app.agent.state import AgentState
from app.agent.routes.routes import routes_from_coordinator
from app.agent.prompt import COORDINATOR_SYSTEM_PROMPT, COMMENT_RECOMMENDER_SYSTEM_PROMPT

load_dotenv(override=True)
logger = logging.getLogger(__name__)

class LinkedinRecommenderAgent:
    """
    Single-agent architecture for LinkedIn Post and Comment recommendation system using LangGraph.
    This agent can orchestrate multiple tools including RAG pipeline.
    """
    
    def __init__(
        self,
        llm,
        llm_with_tools,
        checkpointer: Optional[PostgresSaver] = None,
    ):
        """
        Initialize the university agent with available tools
        
        Args:
            llm: The LLM to use for the agent.
            llm_with_tools: The LLM with tools to use for the agent.
            checkpointer: Optional PostgresSaver for conversation memory
        """
        self.llm = llm
        self.llm_with_tools = llm_with_tools
        self.checkpointer = checkpointer
        
        # Initialize tools
        self.tools = TOOLS_BY_NAME
        
        # Create the graph nodes
        self.coordinator_node = CoordinatorNode(self.llm_with_tools)
        self.tools_node = ToolsNode(self.tools)

        # Create two graph compilations: one with checkpoints, one without
        self.graph_with_checkpoints = None
        self.graph_stateless = None
        
        if self.checkpointer is not None:
            self.checkpointer.setup()
            self.graph_with_checkpoints = self._create_graph().compile(checkpointer=self.checkpointer)
        
        # Always create a stateless version for non-conversational tasks
        self.graph_stateless = self._create_graph().compile()
        
    
    def _create_graph(self) -> StateGraph:
        """Create the LangGraph workflow"""
        
        # Create the graph
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("coordinator", self.coordinator_node)
        workflow.add_node("tools", self.tools_node)

        # Add edges
        workflow.add_edge("tools", "coordinator")
        
        # Add conditional edges
        workflow.add_conditional_edges(
            "coordinator",
            routes_from_coordinator,
            {
                "tools": "tools",
                "end": END
            }
        )
        
        # Set entry point
        workflow.set_entry_point("coordinator")

        return workflow

    
    def __call__(self, user_input: str, thread_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Main chat method that processes user input and returns response
        
        Args:
            user_input: User's question or input
            thread_id: Unique identifier for the chat session (thread)
        Returns:
            Dictionary containing response and metadata
        """
        try:
            # Initialize state
            # Choose system prompt based on whether this is a conversational or stateless run
            system_prompt = COMMENT_RECOMMENDER_SYSTEM_PROMPT if thread_id is None else COORDINATOR_SYSTEM_PROMPT
            
            state = {
                "messages": [
                    SystemMessage(content=system_prompt),
                    HumanMessage(content=user_input),
                ],
                "recursion_depth": 0,
                "current_step": "start",
            }

            logger.info(f"{Fore.RED}-------User Input-------{Style.RESET_ALL}")
            logger.info(f"user_input: {user_input}")
            
            # Run the graph
            # Choose which graph to use based on whether we need checkpoints
            if thread_id and self.graph_with_checkpoints is not None:
                # Use checkpointed graph for conversational memory
                config = {"configurable": {"thread_id": thread_id}}
                result = self.graph_with_checkpoints.invoke(state, config=config)
            else:
                # Use stateless graph for non-conversational tasks
                result = self.graph_stateless.invoke(state)

            # Extract the final response
            messages = result["messages"]
            
            # Find the last AI message that's not a tool message
            final_response = ""
            for message in reversed(messages):
                if isinstance(message, AIMessage) and not hasattr(message, 'tool_call_id'):
                    final_response = message.content
                    break
            
            # If no final response found, create one
            if not final_response:
                final_response = "Tôi đã xử lý yêu cầu của bạn. Bạn có cần thêm thông tin gì không?"
            
            return {
                "success": True,
                "response": final_response,
                "conversation_length": len(messages),
                "tool_results": result.get("tool_results", [])
            }
            
        except Exception as e:
            error_response = f"Xin lỗi, đã xảy ra lỗi: {str(e)}"
            
            return {
                "success": False,
                "response": error_response,
                "error": str(e)
            }


    
    def get_available_tools(self) -> List[Dict[str, Any]]:
        """Get list of available tools and their schemas"""
        tools_info = []
        for tool_name, tool in self.tools.items():
            tools_info.append({
                "name": tool_name,
                "description": tool.description
            })
        return tools_info