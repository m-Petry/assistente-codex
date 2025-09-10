from typing import TypedDict, List, Optional, Dict, Any
from langchain_core.messages import BaseMessage

class SessionState(TypedDict):
    """
    Represents the full state of a session's execution graph.
    This is the central object passed between nodes.
    """
    # ID for the current session
    session_id: str

    # The history of messages in the conversation
    messages: List[BaseMessage]

    # The latest summary of the conversation
    summary: Optional[str]

    # IDs of the last few turns, for context management
    last_turn_ids: List[str]

    # Context passed to the agent, like the next action to take
    agent_context: Dict[str, Any]

    # State of the user's session (e.g., active goals, current week)
    # This mirrors the 'sessions' table in the DB
    session_db_state: Dict[str, Any]

    # The final output to be returned to the user
    output: Optional[Dict[str, Any]]

    # A log of the steps taken in the graph for observability
    trace: List[Dict[str, Any]]

    # API keys and model settings for the current invocation
    settings: Dict[str, Any]
