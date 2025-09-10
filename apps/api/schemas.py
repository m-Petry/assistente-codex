import uuid
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

# -----------------
# Settings Models
# -----------------

class ApiKeys(BaseModel):
    """Model to hold API keys for different services."""
    openai_api_key: Optional[str] = Field(None, description="OpenAI API Key")
    gemini_api_key: Optional[str] = Field(None, description="Gemini API Key")

class SessionSettings(BaseModel):
    """Model for session-specific settings, including model choice."""
    model_provider: str = Field("openai", description="The provider of the LLM ('openai' or 'gemini')")
    model_name: str = Field("gpt-4.1-turbo", description="The specific model name to use for the session")
    api_keys: ApiKeys

# -----------------
# Database Models
# -----------------

class Session(BaseModel):
    """Pydantic model for the 'sessions' table."""
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    started_at: datetime = Field(default_factory=datetime.utcnow)
    last_turn_id: Optional[uuid.UUID] = None
    active_goal_id: Optional[str] = None
    active_concurso_name: Optional[str] = None
    last_agent_type: Optional[str] = None
    last_agent_payload: Optional[Dict[str, Any]] = None
    last_agent_ts: Optional[datetime] = None
    current_week: Optional[int] = None

class ChatMessage(BaseModel):
    """Pydantic model for the 'chat_messages' table."""
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    session_id: str
    user_id: str
    role: str = Field(description="Role of the message sender ('user', 'assistant', 'system')")
    content: str
    meta: Optional[Dict[str, Any]] = None
    token_count: Optional[int] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ChatSummary(BaseModel):
    """Pydantic model for the 'chat_summaries' table."""
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    session_id: str
    summary: str
    meta: Optional[Dict[str, Any]] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


# -----------------
# API Request/Response Models
# -----------------

class InvokeRequest(BaseModel):
    """Request model for the main /invoke endpoint."""
    session_id: str
    user_id: str
    content: str
    settings: SessionSettings

class InvokeResponse(BaseModel):
    """Response model for the main /invoke endpoint."""
    output: Dict[str, Any]
    trace: List[Dict[str, Any]] # To show the execution path
