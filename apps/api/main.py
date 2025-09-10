from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .schemas import InvokeRequest, InvokeResponse
from .graph_state import SessionState
from .graph.builder import get_agent_app

# --- FastAPI App Setup ---
app = FastAPI(
    title="Multi-Agent Study Planner API",
    description="API for orchestrating study planner agents with LangGraph.",
    version="0.1.0",
)

# --- CORS Middleware ---
# This is crucial for allowing the frontend (running on a different port)
# to communicate with the backend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for simplicity in development
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
)


# --- LangGraph Setup ---
# Compile the graph from our builder module
agent_app = get_agent_app()


# --- API Endpoints ---

@app.get("/", tags=["Health"])
async def read_root():
    """Health check endpoint."""
    return {"status": "ok", "message": "API is running."}

@app.post("/invoke", response_model=InvokeResponse, tags=["Agent"])
async def invoke_agent(request: InvokeRequest) -> dict:
    """
    Main endpoint to interact with the agentic system.
    This endpoint initializes the graph with the user's request and settings,
    runs the agentic workflow, and returns the final response.
    """
    # Initialize the state for the graph from the request
    initial_state: SessionState = {
        "session_id": request.session_id,
        "messages": [{"role": "user", "content": request.content}],
        "summary": None,
        "last_turn_ids": [],
        "agent_context": {},
        "session_db_state": {}, # This will be populated by the context_builder node
        "output": None,
        "trace": [],
        "settings": request.settings.model_dump(),
    }

    # Run the graph with the initial state
    # The second argument provides configuration, like the recursion limit
    final_state = agent_app.invoke(initial_state, {"recursion_limit": 10})

    # Return the structured response
    return {
        "output": final_state.get("output", {}),
        "trace": final_state.get("trace", [])
    }
