import uuid
from typing import List, Optional
from datetime import datetime
from ..models.base_models import Message, MessageBase


class MessageService:
    def __init__(self):
        # In a real implementation, this would connect to a database
        self.messages = {}
    
    def create_message(self, message_data: MessageBase) -> Message:
        message_id = str(uuid.uuid4())
        message = Message(
            id=message_id,
            session_id=message_data.session_id,
            role=message_data.role,
            content=message_data.content,
            timestamp=datetime.now()
        )
        self.messages[message_id] = message
        
        # Add message to session's message list (in a real implementation, this would be handled in session service)
        return message
    
    def get_message(self, message_id: str) -> Optional[Message]:
        return self.messages.get(message_id)
    
    def get_messages_by_session(self, session_id: str) -> List[Message]:
        return [msg for msg in self.messages.values() if msg.session_id == session_id]