import uuid
from typing import List, Optional
from datetime import datetime
from ..models.base_models import Document, DocumentBase, DocumentStatus


class DocumentService:
    def __init__(self):
        # In a real implementation, this would connect to a database
        self.documents = {}
    
    def create_document(self, document_data: DocumentBase) -> Document:
        doc_id = str(uuid.uuid4())
        document = Document(
            id=doc_id,
            title=document_data.title,
            content=document_data.content,
            source=document_data.source,
            metadata=document_data.metadata,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            status=DocumentStatus.PENDING
        )
        self.documents[doc_id] = document
        return document
    
    def get_document(self, doc_id: str) -> Optional[Document]:
        return self.documents.get(doc_id)
    
    def update_document_status(self, doc_id: str, status: DocumentStatus):
        if doc_id in self.documents:
            self.documents[doc_id].status = status
            self.documents[doc_id].updated_at = datetime.now()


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