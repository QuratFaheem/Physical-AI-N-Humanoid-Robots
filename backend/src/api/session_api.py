from fastapi import APIRouter, HTTPException, Depends
from typing import Optional
import uuid
from datetime import datetime
from ..models.rag_models import ChatSession, ChatSessionBase, ChatConfig
from ..services.chat_session_service import ChatSessionService

router = APIRouter()


@router.post("/session")
async def create_session(
    user_id: Optional[str] = None,
    session_config: Optional[ChatConfig] = ChatConfig(),
    session_service: ChatSessionService = Depends(lambda: ChatSessionService())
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


@router.get("/session/{session_id}")
async def get_session_history(
    session_id: str,
    session_service: ChatSessionService = Depends(lambda: ChatSessionService())
):
    """
    Retrieves the conversation history for a specific session.
    """
    session = session_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # In a real implementation, we would retrieve messages from the message service
    # For now, we'll return a placeholder
    messages = []
    
    return {
        "session_id": session_id,
        "history": messages
    }


@router.put("/session/{session_id}/config")
async def update_session_config(
    session_id: str,
    config: ChatConfig,
    session_service: ChatSessionService = Depends(lambda: ChatSessionService())
):
    """
    Updates the configuration for a chat session.
    """
    updated_session = session_service.update_session_config(session_id, config)
    if not updated_session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "session_id": session_id,
        "config": updated_session.config
    }