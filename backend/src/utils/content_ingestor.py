"""
Utilities for ingesting book content into the RAG system
"""
import asyncio
from typing import List, Dict, Any
from pathlib import Path
import yaml
import markdown
from backend.src.models.rag_models import DocumentBase
from backend.src.services.document_service import DocumentService
from backend.src.services.rag_service import RAGService


class BookContentIngestor:
    """
    Utility class for ingesting book content into the RAG system
    """
    def __init__(self, document_service: DocumentService, rag_service: RAGService):
        self.document_service = document_service
        self.rag_service = rag_service

    async def ingest_from_directory(self, directory_path: str):
        """
        Ingest all markdown files from a directory into the RAG system
        """
        path = Path(directory_path)
        markdown_files = list(path.rglob("*.mdx")) + list(path.rglob("*.md"))
        
        for file_path in markdown_files:
            await self.ingest_file(file_path)

    async def ingest_file(self, file_path: Path):
        """
        Ingest a single markdown file into the RAG system
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract title from the first heading or filename
        title = self._extract_title(content, file_path.name)
        
        # Convert markdown to plain text for better processing
        plain_content = self._convert_md_to_text(content)
        
        # Create metadata
        metadata = {
            "source_file": str(file_path),
            "file_type": "markdown",
            "last_modified": file_path.stat().st_mtime
        }
        
        # Create document
        document_data = DocumentBase(
            title=title,
            content=plain_content,
            source=str(file_path),
            metadata=metadata
        )
        
        # Add to document service
        document = self.document_service.create_document(document_data)
        
        # Process and embed the document
        await self.rag_service.process_document(document)
        
        print(f"Ingested document: {title} from {file_path}")

    def _extract_title(self, content: str, default: str) -> str:
        """
        Extract title from markdown content or use default
        """
        lines = content.split('\n')
        for line in lines[:10]:  # Check first 10 lines
            if line.strip().startswith('# '):
                return line.strip()[2:]  # Remove '# ' prefix
        return default.replace('.mdx', '').replace('.md', '')

    def _convert_md_to_text(self, content: str) -> str:
        """
        Convert markdown to plain text for better embedding
        """
        # This is a simple conversion - in practice you might want a more robust solution
        # Remove markdown formatting like **, *, etc., but keep the text
        import re
        
        # Remove headers but keep the text
        content = re.sub(r'^#+\s*', '', content, flags=re.MULTILINE)
        
        # Remove bold and italic formatting
        content = re.sub(r'\*\*(.*?)\*\*', r'\1', content)
        content = re.sub(r'\*(.*?)\*', r'\1', content)
        
        # Remove links but keep the text: [text](url) -> text
        content = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', content)
        
        # Remove images
        content = re.sub(r'!\[([^\]]*)\]\([^)]+\)', r'\1', content)
        
        return content


# Example usage
async def main():
    """
    Example of how to use the BookContentIngestor
    """
    # Create services (in a real app, these would be properly instantiated)
    document_service = DocumentService()
    rag_service = RAGService()
    
    ingestor = BookContentIngestor(document_service, rag_service)
    
    # Ingest all book content
    await ingestor.ingest_from_directory("docs/docs")
    
    print("Book content ingestion completed!")


if __name__ == "__main__":
    asyncio.run(main())