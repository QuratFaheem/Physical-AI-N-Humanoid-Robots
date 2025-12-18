"""
Integration test for global Q&A functionality 
"""
import pytest
from backend.src.services.rag_service import RAGService


@pytest.mark.asyncio
async def test_global_qa_functionality():
    """Test that the RAG system can answer questions using the entire book corpus"""
    rag_service = RAGService()
    
    # Test question about Physical AI (should use global knowledge)
    response = await rag_service.get_response(
        message="What is Physical AI?",
        use_selected_text=False  # Using global mode
    )
    
    # Verify response contains relevant information about Physical AI
    assert "Physical AI" in response.response or "physical" in response.response
    assert len(response.response) > 0  # Response is not empty
    assert isinstance(response.sources, list)  # Sources are provided
    
    # Test question about ROS 2
    response = await rag_service.get_response(
        message="Explain ROS 2 architecture",
        use_selected_text=False  # Using global mode
    )
    
    assert "ROS" in response.response or "ros" in response.response
    assert len(response.response) > 0
    assert isinstance(response.sources, list)


@pytest.mark.asyncio
async def test_global_qa_with_context():
    """Test that global Q&A provides appropriate context in responses"""
    rag_service = RAGService()
    
    response = await rag_service.get_response(
        message="How do perception and action relate in robotics?",
        use_selected_text=False
    )
    
    # Response should address both perception and action concepts
    assert "perception" in response.response.lower()
    assert "action" in response.response.lower() or "act" in response.response.lower()