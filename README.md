## LinkedIn Content Recommender (LangGraph Single-Agent)

An agentic system that recommends LinkedIn post ideas, drafts, and high-quality comment suggestions. It uses a LangGraph single-agent workflow with tool-calling for RAG over your local corpus and web search for recency.

Built with FastAPI, LangGraph, Google Gemini, RAGFlow, and optional Postgres checkpoints for conversational memory.

### What you can do
- Generate tailored post ideas and drafts
- Produce concise, value-adding comment suggestions
- Search your internal corpus (RAG) and/or the web for trends and references

## 🏗️ Architecture

- **LangGraph StateGraph** orchestrates two nodes:
  - `coordinator` (LLM with tools): decides whether to call tools based on the system prompt in `app/agent/prompt.py`
  - `tools` (executor): runs requested tools and returns results to the LLM
- **Tools** (see `app/agent/tools.py`):
  - `rag_tool`: RAGFlow-powered retrieval with advanced document understanding (PDFs, presentations, images, etc.)
  - `web_search_tool`: Tavily-powered web search with summarized answers
- **Checkpoints/Memory**: If a `thread_id` is provided, the graph uses Postgres checkpoints via `langgraph.checkpoint.postgres`.

## 🚀 Quick start

### Prerequisites
- Python 3.10+
- Docker (for Postgres, pgAdmin, and RAGFlow)
- API keys: Google Gemini (`GOOGLE_API_KEY`), Tavily (`TAVILY_API_KEY`), RAGFlow (`RAGFLOW_API_KEY`)

### Installation
```bash
git clone <your-repo-url>
cd linkedin-rec
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### Environment
Create a `.env` file in the project root (copy from `env_template.txt`):
```bash
GOOGLE_API_KEY=your-gemini-key
TAVILY_API_KEY=your-tavily-key
RAGFLOW_API_KEY=your-ragflow-key

# Postgres for LangGraph checkpoints
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=langgraph
POSTGRES_PORT_LOCALHOST=5432
POSTGRES_PORT_CONTAINER=5432

# RAGFlow Configuration
RAGFLOW_BASE_URL=http://localhost:9380
RAGFLOW_DATASET_NAME=linkedin_content_knowledge
RAGFLOW_PORT=9380

# Optional pgAdmin
PGADMIN_PORT_LOCALHOST=5050
PGADMIN_PORT_CONTAINER=80
PGADMIN_DEFAULT_EMAIL=admin@example.com
PGADMIN_DEFAULT_PASSWORD=admin
```

Edit `app/config.cfg` as needed:
```ini
[server]
host=0.0.0.0
port=3000

[vector_store]
path=data/vector_store

[model]
embedding_model=all-MiniLM-L6-v2
generation_model=gemini-flash

[max_recursion_depth]
value=5
```

### Quick Setup with RAGFlow
Use the automated setup script:
```bash
python setup_ragflow.py
```

Or manual setup:

### Start infrastructure (Postgres + RAGFlow)
```bash
docker compose up -d
```

### Setup RAGFlow Knowledge Base
1) Wait for RAGFlow to start (visit http://localhost:9380)
2) Create account and generate API key
3) Update your `.env` file with the RAGFlow API key
4) Upload documents:
```bash
python -m app.utils.ragflow_manager setup data
```

### Run the API server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 3000
```

Server: `http://localhost:3000`

## Endpoints

### POST `/comments`
Generates LinkedIn comment suggestions. Returns a wrapper JSON with the model output in `response`.

Request body:
```json
{
  "post_text": "here is a post example",
  "num_suggestions": 3,
  "persona_hint": "Optional short hint about tone or persona"
}
```

cURL example:
```bash
curl -X POST http://localhost:3000/comments \
  -H "Content-Type: application/json" \
  -d '{"post_text": "here is a post example", "num_suggestions": 2}'
```

Response shape (parse `response` to extract comments JSON):
```json
{
  "success": true,
  "response": "{\"comments\": [\"...\", \"...\"]}",
  "conversation_length": 3,
  "tool_results": []
}
```

### POST `/chat`
Conversational entrypoint. When a `thread_id` is provided, the agent uses Postgres checkpoints. Current implementation streams events to server logs; the HTTP response body is empty. For programmatic usage, call the agent directly (see below).

Example request:
```bash
curl -X POST http://localhost:3000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Suggest 5 post ideas for B2B founders in AI", "thread_id": "user-1"}'
```

## Tools
- **rag_tool**: Retrieves from your RAGFlow knowledge base with advanced document understanding (PDFs, presentations, images, tables, etc.). Handles complex document layouts and visual content.
- **web_search_tool**: Uses Tavily to retrieve and summarize recent information.

Routing is defined by the system prompt in `app/agent/prompt.py`. The coordinator chooses when to call tools; `ToolsNode` executes and feeds results back to the LLM.

## RAGFlow Features
- **Advanced Document Processing**: Handles PDFs, Word docs, PowerPoint, Excel, images with OCR
- **Table Extraction**: Extracts structured data from tables in documents
- **Visual Understanding**: Processes charts, diagrams, and visual content
- **Web UI**: Manage documents at http://localhost:9380
- **API Integration**: Seamlessly integrated with your existing LangGraph agent

## Project structure
```
linkedin-rec/
├── app/
│   ├── agent/
│   │   ├── agent.py               # LangGraph agent orchestrator
│   │   ├── node/
│   │   │   ├── coordinator_node.py
│   │   │   └── tools_node.py
│   │   ├── prompt.py              # System prompts for coordinator and comments
│   │   ├── state.py               # LangGraph state
│   │   └── tools.py               # rag_tool, web_search_tool
│   ├── core/
│   │   ├── embedding.py
│   │   ├── llm.py                 # Gemini models
│   │   └── llm_with_tools.py      # LLM bound with tools
│   ├── data_indexing/
│   │   ├── data_indexing.py       # Prepares test.json from source data
│   │   └── vector_store_building.py
│   ├── utils/
│   │   └── config.py
│   ├── config.cfg
│   └── main.py                    # FastAPI app and endpoints
├── data/
│   └── vector_store/              # FAISS index output
├── docker-compose.yml             # Postgres + pgAdmin
├── requirements.txt
└── README.md
```

