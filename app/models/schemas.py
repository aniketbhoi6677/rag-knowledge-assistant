from typing import Optional, List, Dict, Any
from pydantic import BaseModel


class ChatRequest(BaseModel):
    session_id: str
    question: str
    filename: Optional[str] = None


class ChatResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]


class RenameDocumentRequest(BaseModel):
    old_filename: str
    new_filename: str


class StandardResponse(BaseModel):
    status: str
    message: str