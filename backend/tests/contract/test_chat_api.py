"""
Contract tests for chat endpoints based on API specification
"""
import pytest
import json
from backend.src.api.chat_api import router
from fastapi.testclient import TestClient
from backend.src.main import app


client = TestClient(app)


def test_chat_endpoint_contract():
    """Test that the chat endpoint matches the API contract"""
    response = client.post(
        "/api/chat",
        json={
            "message": "What is Physical AI?",
            "session_id": "session-12345",
            "use_selected_text": False,
            "selected_text": "",
            "context_window": 5
        },
        headers={"Content-Type": "application/json"}
    )
    
    # Should return 200 OK
    assert response.status_code == 200
    
    # Response should contain required fields
    data = response.json()
    assert "response" in data
    assert "session_id" in data
    assert "sources" in data
    assert "timestamp" in data
    
    # Validate structure of sources
    assert isinstance(data["sources"], list)
    for source in data["sources"]:
        assert "title" in source
        assert "section" in source
        assert "similarity_score" in source


def test_chat_endpoint_with_selected_text():
    """Test that the chat endpoint works with selected text"""
    response = client.post(
        "/api/chat",
        json={
            "message": "What is Physical AI?",
            "session_id": "session-12345",
            "use_selected_text": True,
            "selected_text": "Physical AI represents a fundamental shift from traditional AI",
            "context_window": 5
        },
        headers={"Content-Type": "application/json"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert "session_id" in data
    assert "sources" in data
    assert "timestamp" in data


def test_health_endpoint_contract():
    """Test that the health endpoint matches the API contract"""
    response = client.get("/api/health")
    
    assert response.status_code == 200
    
    data = response.json()
    assert "status" in data
    assert "timestamp" in data
    assert "components" in data
    
    components = data["components"]
    assert "database" in components
    assert "vector_store" in components
    assert "llm_service" in components