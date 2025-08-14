from fastapi import FastAPI, HTTPException, Request
import uvicorn
from contextlib import asynccontextmanager

from pydantic import BaseModel
from app.agent.agent import LinkedinRecommenderAgent
from app.core.llm import gemini_flash
from app.core.llm_with_tools import gemini_flash_with_tools
from app.utils.config import load_config
from langgraph.checkpoint.postgres import PostgresSaver
import os
from dotenv import load_dotenv
from pydantic import Field



load_dotenv(override=True)
config = load_config()

POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
POSTGRES_HOST = "localhost"
POSTGRES_PORT_LOCALHOST = os.getenv("POSTGRES_PORT_LOCALHOST")
POSTGRES_DB = os.getenv("POSTGRES_DB")

DB_URI = f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT_LOCALHOST}/{POSTGRES_DB}?sslmode=disable"

class ChatRequest(BaseModel):
    message: str
    thread_id: str

class ChatResponse(BaseModel):
    success: bool
    response: str
    conversation_length: int | None = None
    tool_results: list | None = None
    error: str | None = None


class CommentRequest(BaseModel):
    post_text: str
    num_suggestions: int = Field(default=4, ge=1, le=10)
    persona_hint: str | None = None

class CommentResponse(BaseModel):
    comments: list[str]


@asynccontextmanager
async def lifespan(app):
    # Enter the context manager for PostgresSaver
    with PostgresSaver.from_conn_string(DB_URI) as checkpointer:
        agent = LinkedinRecommenderAgent(gemini_flash, gemini_flash_with_tools, checkpointer)
        app.state.checkpointer = checkpointer
        app.state.agent = agent
        yield
        # Cleanup is handled by the context manager automatically

app = FastAPI(lifespan=lifespan)

@app.post("/chat")
def chat(request: ChatRequest):
    try:
        agent = app.state.agent
        state = {
            "messages": [
                {
                    "role": "user",
                    "content": request.message
                }
            ],
            "recursion_depth": 0,
            "current_step": "start"
        }
        config = {"configurable": {"thread_id": request.thread_id}}
        for event in agent.graph_with_checkpoints.stream(state, stream_mode="values", config=config):
            event["messages"][-1].pretty_print()
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/comments")
def generate_comments(request: CommentRequest):
    try:
        agent: LinkedinRecommenderAgent = app.state.agent
        # Build a single prompt that asks the agent to output JSON comments
        hint = f"\nPersona: {request.persona_hint}" if request.persona_hint else ""
        user_prompt = (
            f"Write {request.num_suggestions} helpful LinkedIn comment suggestions for the following post."
            f"{hint}\n\nPost:\n{request.post_text}"
        )
        # Use the same agent but without thread_id to avoid touching memory
        result = agent(user_input=user_prompt, thread_id=None)
        
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
if __name__ == "__main__":
    uvicorn.run("app.main:app", host=config.get("server", "host"), port=int(config.get("server", "port")), reload=False, use_colors=True)