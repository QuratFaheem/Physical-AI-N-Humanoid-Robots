from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


# Book Content Models
class BookPartBase(BaseModel):
    title: str
    description: str
    order: int


class BookPart(BookPartBase):
    id: str
    chapters: List[str]  # List of chapter IDs


class ChapterBase(BaseModel):
    title: str
    content: str
    order: int
    part_id: str


class Chapter(ChapterBase):
    id: str
    sections: List[str]  # List of section IDs


class SectionBase(BaseModel):
    title: str
    content: str
    order: int
    chapter_id: str


class Section(SectionBase):
    id: str
    code_examples: List[str]  # List of code example IDs


class CodeExampleBase(BaseModel):
    title: str
    language: str
    code: str
    explanation: str
    section_id: str


class CodeExample(CodeExampleBase):
    id: str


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


class ChatSessionStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"


class ChatConfig(BaseModel):
    use_selected_text_only: bool = False
    selected_text: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 500


class ChatSessionBase(BaseModel):
    user_id: Optional[str] = None
    config: ChatConfig = ChatConfig()


class ChatSession(ChatSessionBase):
    id: str
    created_at: datetime
    updated_at: datetime
    messages: List[str]  # List of message IDs
    status: ChatSessionStatus = ChatSessionStatus.ACTIVE


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"


class MessageBase(BaseModel):
    session_id: str
    role: MessageRole
    content: str


class Message(MessageBase):
    id: str
    timestamp: datetime
    context: Optional[Dict[str, Any]] = None


# Simulation Models
class JointType(str, Enum):
    REVOLUTE = "revolute"
    PRISMATIC = "prismatic"
    FIXED = "fixed"


class Joint(BaseModel):
    id: str
    robot_id: str
    name: str
    type: JointType
    parent_link: str
    child_link: str
    limits: Optional[Dict[str, Any]] = None


class Link(BaseModel):
    id: str
    robot_id: str
    name: str
    inertial: Optional[Dict[str, Any]] = None
    visual: Optional[Dict[str, Any]] = None
    collision: Optional[Dict[str, Any]] = None


class RobotModel(BaseModel):
    id: str
    name: str
    urdf_path: str
    description: str
    joints: List[Joint]
    links: List[Link]