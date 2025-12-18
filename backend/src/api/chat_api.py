from fastapi import APIRouter, HTTPException, Depends
from typing import Optional
import uuid
from datetime import datetime
from ..models.base_models import (
    Message, ChatSession, ChatSessionBase, MessageBase, 
    Document, DocumentBase, ChatConfig
)
from ..services.chat_session_service import ChatSessionService
from ..services.message_service import MessageService
from ..services.document_service import DocumentService
from ..services.rag_service import RAGService

router = APIRouter()

# Dependency injection for services
def get_session_service():
    # In a real implementation, you'd use a proper DI container
    return ChatSessionService()

def get_message_service():
    return MessageService()

def get_document_service():
    return DocumentService()

def get_rag_service():
    return RAGService()


# Chat Endpoint - POST /api/chat
@router.post("/chat")
async def chat(
    message: str,
    session_id: str,
    use_selected_text: Optional[bool] = False,
    selected_text: Optional[str] = "",
    context_window: Optional[int] = 5,
    session_service: ChatSessionService = Depends(get_session_service),
    message_service: MessageService = Depends(get_message_service),
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Initiates a conversation or continues an existing one with the RAG chatbot.
    """
    # Verify session exists
    session = session_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=400, detail="Invalid session ID")
    
    # Save user message
    user_message = MessageBase(
        session_id=session_id,
        role="user",
        content=message
    )
    saved_user_message = message_service.create_message(user_message)
    
    # Get response from RAG system
    response = await rag_service.get_response(
        message=message,
        use_selected_text=use_selected_text,
        selected_text=selected_text,
        session_id=session_id
    )
    
    # Save assistant message
    assistant_message = MessageBase(
        session_id=session_id,
        role="assistant",
        content=response.response,
        context={"sources": response.sources}
    )
    saved_assistant_message = message_service.create_message(assistant_message)
    
    # Update session timestamp
    session_service.update_session_timestamp(session_id)
    
    return {
        "response": response.response,
        "session_id": session_id,
        "sources": response.sources,
        "timestamp": datetime.now().isoformat()
    }


# Initialize Chat Session - POST /api/chat/session
@router.post("/chat/session")
async def create_session(
    user_id: Optional[str] = None,
    session_config: Optional[ChatConfig] = ChatConfig(),
    session_service: ChatSessionService = Depends(get_session_service)
):
    """
    Creates a new chat session.
    """
    session_data = ChatSessionBase(
        user_id=user_id,
        config=session_config
    )
    session = session_service.create_session(session_data)
    
    return {
        "session_id": session.id,
        "created_at": session.created_at.isoformat(),
        "status": session.status
    }


# Get Session History - GET /api/chat/session/{session_id}
@router.get("/chat/session/{session_id}")
async def get_session_history(
    session_id: str,
    session_service: ChatSessionService = Depends(get_session_service),
    message_service: MessageService = Depends(get_message_service)
):
    """
    Retrieves the conversation history for a specific session.
    """
    session = session_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    messages = message_service.get_messages_by_session(session_id)
    
    history = []
    for msg in messages:
        history.append({
            "role": msg.role,
            "content": msg.content,
            "timestamp": msg.timestamp.isoformat(),
            "sources": msg.context.get("sources", []) if msg.context else []
        })
    
    return {
        "session_id": session_id,
        "history": history
    }


# Index Book Content - POST /api/index/content
@router.post("/index/content")
async def index_content(
    content_id: str,
    title: str,
    content: str,
    metadata: dict,
    document_service: DocumentService = Depends(get_document_service),
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Indexes book content for RAG retrieval.
    """
    document_data = DocumentBase(
        title=title,
        content=content,
        source=content_id,
        metadata=metadata
    )
    
    document = document_service.create_document(document_data)
    
    # Process and embed the document
    await rag_service.process_document(document)
    
    return {
        "status": "indexed",
        "content_id": content_id,
        "indexed_at": datetime.now().isoformat()
    }


# Health Check - GET /api/health
@router.get("/health")
async def health_check():
    """
    Checks the health status of the RAG system.
    """
    # In a real implementation, you would check actual connections
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "database": "connected",  # Would be actual status in real implementation
            "vector_store": "connected",  # Would be actual status in real implementation
            "llm_service": "available"  # Would be actual status in real implementation
        }
    }