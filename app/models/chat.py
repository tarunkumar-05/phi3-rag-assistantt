from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class Message(BaseModel):
    role: str = Field(..., description="Role of the sender: 'system', 'user', or 'assistant'")
    content: str = Field(..., description="The content of the message")

class ChatRequest(BaseModel):
    model: Optional[str] = Field(None, description="Model to use for generation (defaults to app config if not provided)")
    messages: List[Message] = Field(..., description="List of previous messages in the conversation")
    stream: Optional[bool] = Field(False, description="Whether to stream the response")
    options: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional model parameters like temperature, top_p, etc.")
    session_id: Optional[str] = Field(None, description="Session ID for chat history persistence")
    persona: Optional[str] = Field("default", description="Persona role from prompt engine")

class CompletionRequest(BaseModel):
    model: Optional[str] = Field(None, description="Model to use for generation")
    prompt: str = Field(..., description="The prompt to generate a completion for")
    stream: Optional[bool] = Field(False, description="Whether to stream the response")
    options: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional model parameters")
    system: Optional[str] = Field(None, description="System message to override the model's default")

class ChatResponse(BaseModel):
    model: str
    created_at: str
    message: Message
    done: bool
    total_duration: Optional[int] = None
    load_duration: Optional[int] = None
    prompt_eval_duration: Optional[int] = None
    eval_duration: Optional[int] = None

class CompletionResponse(BaseModel):
    model: str
    created_at: str
    response: str
    done: bool
    total_duration: Optional[int] = None
    load_duration: Optional[int] = None
    prompt_eval_duration: Optional[int] = None
    eval_duration: Optional[int] = None
