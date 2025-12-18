from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
from ..base_models import MessageRole, ChatSessionStatus, ChatConfig


# RAG System Models

class DocumentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    INDEXED = "indexed"
    UPDATED = "updated"


class DocumentBase(BaseModel):
    title: str
    content: str
    source: str
    metadata: Dict[str, Any]


class Document(DocumentBase):
    id: str
    embedding: Optional[List[float]] = None
    created_at: datetime
    updated_at: datetime
    status: DocumentStatus = DocumentStatus.PENDING


class ChatSessionBase(BaseModel):
    user_id: Optional[str] = None
    config: ChatConfig = ChatConfig()


class ChatSession(ChatSessionBase):
    id: str
    created_at: datetime
    updated_at: datetime
    messages: List[str]  # List of message IDs
    status: ChatSessionStatus = ChatSessionStatus.ACTIVE


class MessageBase(BaseModel):
    session_id: str
    role: MessageRole
    content: str


class Message(MessageBase):
    id: str
    timestamp: datetime
    context: Optional[Dict[str, Any]] = None


class ChatConfigBase(BaseModel):
    use_selected_text_only: bool = False
    selected_text: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 500


class ChatConfig(ChatConfigBase):
    id: str
    session_id: str
    created_at: datetime
    updated_at: datetime