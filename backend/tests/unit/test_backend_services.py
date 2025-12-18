"""
Unit tests for backend services
"""
import pytest
from unittest.mock import Mock, AsyncMock, patch
from backend.src.services.book_part_service import BookPartService
from backend.src.services.chat_session_service import ChatSessionService
from backend.src.services.message_service import MessageService
from backend.src.services.document_service import DocumentService
from backend.src.services.rag_service import RAGService


@pytest.fixture
def book_part_service():
    return BookPartService()


@pytest.fixture
def chat_session_service():
    return ChatSessionService()


@pytest.fixture
def message_service():
    return MessageService()


@pytest.fixture
def document_service():
    return DocumentService()


@pytest.fixture
def rag_service():
    return RAGService()


class TestBookPartService:
    def test_create_book_part(self, book_part_service):
        """Test creating a book part"""
        from backend.src.models.base_models import BookPartBase
        
        part_data = BookPartBase(
            title="Test Part",
            description="Test Description",
            order=1
        )
        
        result = book_part_service.create_book_part(part_data)
        
        assert result.title == "Test Part"
        assert result.description == "Test Description"
        assert result.order == 1
        assert result.id is not None
        assert result.chapters == []

    def test_get_book_part(self, book_part_service):
        """Test getting a book part"""
        from backend.src.models.base_models import BookPartBase
        
        part_data = BookPartBase(
            title="Test Part",
            description="Test Description",
            order=1
        )
        
        created_part = book_part_service.create_book_part(part_data)
        retrieved_part = book_part_service.get_book_part(created_part.id)
        
        assert retrieved_part.id == created_part.id
        assert retrieved_part.title == created_part.title


class TestChatSessionService:
    def test_create_session(self, chat_session_service):
        """Test creating a chat session"""
        from backend.src.models.base_models import ChatSessionBase, ChatConfig
        
        session_data = ChatSessionBase(
            user_id="test_user",
            config=ChatConfig()
        )
        
        result = chat_session_service.create_session(session_data)
        
        assert result.user_id == "test_user"
        assert result.id is not None
        assert result.status == "active"
        assert result.messages == []

    def test_get_session(self, chat_session_service):
        """Test getting a chat session"""
        from backend.src.models.base_models import ChatSessionBase, ChatConfig
        
        session_data = ChatSessionBase(
            user_id="test_user",
            config=ChatConfig()
        )
        
        created_session = chat_session_service.create_session(session_data)
        retrieved_session = chat_session_service.get_session(created_session.id)
        
        assert retrieved_session.id == created_session.id
        assert retrieved_session.user_id == created_session.user_id


class TestMessageService:
    def test_create_message(self, message_service):
        """Test creating a message"""
        from backend.src.models.base_models import MessageBase, MessageRole
        
        message_data = MessageBase(
            session_id="test_session",
            role=MessageRole.USER,
            content="Hello, world!"
        )
        
        result = message_service.create_message(message_data)
        
        assert result.session_id == "test_session"
        assert result.role == MessageRole.USER
        assert result.content == "Hello, world!"
        assert result.id is not None

    def test_get_messages_by_session(self, message_service):
        """Test getting messages by session"""
        from backend.src.models.base_models import MessageBase, MessageRole
        
        msg1_data = MessageBase(
            session_id="test_session",
            role=MessageRole.USER,
            content="Hello"
        )
        
        msg2_data = MessageBase(
            session_id="test_session",
            role=MessageRole.ASSISTANT,
            content="Hi there"
        )
        
        message_service.create_message(msg1_data)
        message_service.create_message(msg2_data)
        
        messages = message_service.get_messages_by_session("test_session")
        
        assert len(messages) == 2
        assert messages[0].content in ["Hello", "Hi there"]
        assert messages[1].content in ["Hello", "Hi there"]


class TestDocumentService:
    def test_create_document(self, document_service):
        """Test creating a document"""
        from backend.src.models.rag_models import DocumentBase
        
        doc_data = DocumentBase(
            title="Test Document",
            content="This is test content",
            source="test_source",
            metadata={"key": "value"}
        )
        
        result = document_service.create_document(doc_data)
        
        assert result.title == "Test Document"
        assert result.content == "This is test content"
        assert result.source == "test_source"
        assert result.metadata == {"key": "value"}
        assert result.id is not None
        assert result.status == "pending"

    def test_get_document(self, document_service):
        """Test getting a document"""
        from backend.src.models.rag_models import DocumentBase
        
        doc_data = DocumentBase(
            title="Test Document",
            content="This is test content",
            source="test_source",
            metadata={"key": "value"}
        )
        
        created_doc = document_service.create_document(doc_data)
        retrieved_doc = document_service.get_document(created_doc.id)
        
        assert retrieved_doc.id == created_doc.id
        assert retrieved_doc.title == created_doc.title


class TestRAGService:
    @pytest.mark.asyncio
    async def test_process_document(self, rag_service):
        """Test processing a document"""
        from backend.src.models.rag_models import Document
        
        # Create a mock document
        doc = Document(
            id="test_id",
            title="Test Document",
            content="This is test content",
            source="test_source",
            metadata={"key": "value"},
            created_at=__import__('datetime').datetime.now(),
            updated_at=__import__('datetime').datetime.now(),
            status="pending"
        )
        
        # This is a mock, so we just verify it doesn't error
        await rag_service.process_document(doc)
        # Since this is a mock implementation, there's no state change to verify

    @pytest.mark.asyncio
    async def test_get_response(self, rag_service):
        """Test getting a response from RAG"""
        result = await rag_service.get_response("test query")
        
        assert hasattr(result, 'response')
        assert hasattr(result, 'sources')
        assert isinstance(result.response, str)
        assert isinstance(result.sources, list)