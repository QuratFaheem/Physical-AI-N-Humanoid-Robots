# RAG Chatbot API Contract

## Overview
This document defines the API contract for the RAG (Retrieval-Augmented Generation) chatbot backend that will be integrated with the Physical AI and Humanoid Robots book.

## Base URL
```
https://api.physical-ai-book.com
```

## Authentication
All endpoints require a valid API key in the header:
```
Authorization: Bearer {API_KEY}
```

## API Endpoints

### 1. Chat Endpoint
**POST** `/api/chat`

Initiates a conversation or continues an existing one with the RAG chatbot.

#### Request
```json
{
  "message": "What is Physical AI?",
  "session_id": "session-12345",
  "use_selected_text": false,
  "selected_text": "",
  "context_window": 5
}
```

#### Response
```json
{
  "response": "Physical AI refers to the intersection of artificial intelligence with physical systems and environments...",
  "session_id": "session-12345",
  "sources": [
    {
      "title": "Part I: Foundations of Physical AI",
      "section": "Definition of Physical AI",
      "similarity_score": 0.87
    }
  ],
  "timestamp": "2025-12-16T10:30:00Z"
}
```

#### Error Response
```json
{
  "error": "Invalid session ID",
  "code": "INVALID_SESSION",
  "timestamp": "2025-12-16T10:30:00Z"
}
```

### 2. Initialize Chat Session
**POST** `/api/chat/session`

Creates a new chat session.

#### Request
```json
{
  "user_id": "user-67890",
  "session_config": {
    "use_selected_text_only": false,
    "model_params": {
      "temperature": 0.7,
      "max_tokens": 500
    }
  }
}
```

#### Response
```json
{
  "session_id": "session-abcde",
  "created_at": "2025-12-16T10:30:00Z",
  "status": "active"
}
```

### 3. Get Session History
**GET** `/api/chat/session/{session_id}`

Retrieves the conversation history for a specific session.

#### Response
```json
{
  "session_id": "session-12345",
  "history": [
    {
      "role": "user",
      "content": "What is Physical AI?",
      "timestamp": "2025-12-16T10:25:00Z"
    },
    {
      "role": "assistant",
      "content": "Physical AI refers to the intersection of artificial intelligence with physical systems and environments...",
      "timestamp": "2025-12-16T10:25:05Z",
      "sources": ["Part I: Foundations of Physical AI"]
    }
  ]
}
```

### 4. Index Book Content
**POST** `/api/index/content`

Indexes book content for RAG retrieval.

#### Request
```json
{
  "content_id": "part1-chapter1-section2",
  "title": "Embodied Intelligence Principles",
  "content": "Embodied intelligence is the idea that intelligence emerges from the interaction between an agent and its environment...",
  "metadata": {
    "part": "Part I",
    "chapter": "Chapter 1",
    "section": "Section 2",
    "page_numbers": [15, 22]
  }
}
```

#### Response
```json
{
  "status": "indexed",
  "content_id": "part1-chapter1-section2",
  "indexed_at": "2025-12-16T10:30:00Z"
}
```

### 5. Health Check
**GET** `/api/health`

Checks the health status of the RAG system.

#### Response
```json
{
  "status": "healthy",
  "timestamp": "2025-12-16T10:30:00Z",
  "components": {
    "database": "connected",
    "vector_store": "connected",
    "llm_service": "available"
  }
}
```

## Data Models

### ChatMessage
```json
{
  "id": "msg-12345",
  "session_id": "session-12345",
  "role": "user|assistant",
  "content": "Message content",
  "timestamp": "2025-12-16T10:30:00Z",
  "sources": ["source-ids"]
}
```

### ChatSession
```json
{
  "session_id": "session-12345",
  "user_id": "user-67890",
  "created_at": "2025-12-16T10:30:00Z",
  "updated_at": "2025-12-16T10:30:00Z",
  "status": "active|inactive|archived",
  "config": {
    "use_selected_text_only": false,
    "temperature": 0.7,
    "max_tokens": 500
  }
}
```

### SourceReference
```json
{
  "title": "Source title",
  "section": "Section name",
  "similarity_score": 0.87,
  "url": "URL to source",
  "page_numbers": [15, 22],
  "context_before": "Context before the relevant text",
  "context_after": "Context after the relevant text"
}
```

## Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| INVALID_SESSION | 400 | The provided session ID is invalid or expired |
| MISSING_API_KEY | 401 | No API key provided in request header |
| UNAUTHORIZED | 403 | Invalid or expired API key |
| CONTENT_TOO_LONG | 400 | Request content exceeds maximum allowed length |
| INDEXING_ERROR | 500 | Error occurred while indexing content |
| RAG_SERVICE_UNAVAILABLE | 503 | RAG service is temporarily unavailable |
| RATE_LIMIT_EXCEEDED | 429 | Too many requests from this API key |

## Rate Limiting
- Free tier: 100 requests per hour per API key
- Each session can store up to 100 messages
- Session inactivity timeout: 1 hour before archiving

## Versioning
This API follows semantic versioning. The current version is v1 and is specified in the URL path. Future breaking changes will increment the version number (e.g., `/api/v2/chat`).