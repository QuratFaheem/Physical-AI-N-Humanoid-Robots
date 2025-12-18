import uuid
from typing import List, Optional
from datetime import datetime
from ..models.base_models import ChatSession, ChatSessionBase, ChatSessionStatus, ChatConfig


class ChatSessionService:
    def __init__(self):
        # In a real implementation, this would connect to a database
        self.sessions = {}
    
    def create_session(self, session_data: ChatSessionBase) -> ChatSession:
        session_id = str(uuid.uuid4())
        session = ChatSession(
            id=session_id,
            user_id=session_data.user_id,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            messages=[],
            config=session_data.config,
            status=ChatSessionStatus.ACTIVE
        )
        self.sessions[session_id] = session
        return session
    
    def get_session(self, session_id: str) -> Optional[ChatSession]:
        return self.sessions.get(session_id)
    
    def update_session_timestamp(self, session_id: str):
        if session_id in self.sessions:
            self.sessions[session_id].updated_at = datetime.now()
    
    def update_session_config(self, session_id: str, config: ChatConfig):
        if session_id in self.sessions:
            self.sessions[session_id].config = config
            self.sessions[session_id].updated_at = datetime.now()