from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any
import uuid
from datetime import datetime
from ..models.rag_models import Document, DocumentBase
from ..services.document_service import DocumentService
from ..services.rag_service import RAGService

router = APIRouter()


@router.post("/content")
async def index_content(
    content_id: str,
    title: str,
    content: str,
    metadata: Dict[str, Any],
    document_service: DocumentService = Depends(lambda: DocumentService()),
    rag_service: RAGService = Depends(lambda: RAGService())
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


@router.get("/content/{content_id}")
async def get_content(
    content_id: str,
    document_service: DocumentService = Depends(lambda: DocumentService())
):
    """
    Retrieves indexed content by ID.
    """
    # In a real implementation, this would fetch from the document database
    # For now, we'll return placeholder data
    return {
        "content_id": content_id,
        "title": f"Placeholder title for {content_id}",
        "content": f"Placeholder content for {content_id}",
        "metadata": {},
        "indexed_at": datetime.now().isoformat()
    }


@router.delete("/content/{content_id}")
async def delete_content(
    content_id: str,
    document_service: DocumentService = Depends(lambda: DocumentService())
):
    """
    Removes content from the index.
    """
    # In a real implementation, this would remove from the document database
    # For now, we'll return placeholder response
    return {
        "status": "deleted",
        "content_id": content_id,
        "deleted_at": datetime.now().isoformat()
    }