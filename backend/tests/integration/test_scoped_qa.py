"""
Integration test for scoped Q&A functionality
"""
import pytest
from backend.src.services.rag_service import RAGService


@pytest.mark.asyncio
async def test_scoped_qa_functionality():
    """Test that the RAG system only uses selected text as context when scoped mode is enabled"""
    rag_service = RAGService()
    
    # Provide specific text about Physical AI
    selected_text = (
        "Physical AI represents a fundamental shift from traditional AI that operates purely in digital spaces "
        "to AI systems that interact directly with the physical world through robotic embodiments. "
        "This approach recognizes that intelligence emerges not just from abstract computation, but from "
        "the dynamic interaction between an agent and its environment."
    )
    
    # Ask a question related to the selected text
    response = await rag_service.get_response(
        message="What does Physical AI represent?",
        use_selected_text=True,
        selected_text=selected_text
    )
    
    # Response should be based on the selected text
    assert "fundamental shift" in response.response.lower()
    assert "digital spaces" in response.response.lower()
    assert "physical world" in response.response.lower()


@pytest.mark.asyncio
async def test_scoped_qa_isolation():
    """Test that scoped Q&A doesn't use information outside the selected text"""
    rag_service = RAGService()
    
    # Provide text about a specific topic (Physical AI)
    selected_text = (
        "Physical AI represents a fundamental shift from traditional AI that operates purely in digital spaces "
        "to AI systems that interact directly with the physical world through robotic embodiments."
    )
    
    # Ask about a different topic (ROS 2) when only Physical AI text is selected
    response = await rag_service.get_response(
        message="What is ROS 2?",
        use_selected_text=True,
        selected_text=selected_text
    )
    
    # Response should not contain specific information about ROS 2 
    # since it's not in the selected text
    assert "ROS" not in response.response.upper()


@pytest.mark.asyncio
async def test_scoped_qa_accuracy():
    """Test that scoped Q&A accurately reflects the selected text content"""
    rag_service = RAGService()
    
    # Provide text with specific details
    selected_text = (
        "The perception-action loop is the fundamental mechanism by which physical AI systems operate. "
        "It consists of four steps: 1) Perception: Gathering information from the environment "
        "through sensors, 2) Understanding: Processing sensed information to build an internal "
        "representation, 3) Planning: Deciding on appropriate actions based on goals and current "
        "state, 4) Action: Executing physical actions that change the robot's state or environment."
    )
    
    response = await rag_service.get_response(
        message="What are the steps of the perception-action loop?",
        use_selected_text=True,
        selected_text=selected_text
    )
    
    # Response should mention the steps from the selected text
    assert "perception" in response.response.lower()
    assert "action" in response.response.lower()
    assert "sensors" in response.response.lower()
    assert "planning" in response.response.lower() or "deciding" in response.response.lower()