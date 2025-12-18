from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
from ..models.base_models import BookPart, BookPartBase


class BookPartService:
    def __init__(self):
        # In a real implementation, this would connect to a database
        self.book_parts = {}
    
    def create_book_part(self, part_data: BookPartBase) -> BookPart:
        part_id = str(uuid.uuid4())
        part = BookPart(
            id=part_id,
            title=part_data.title,
            description=part_data.description,
            order=part_data.order,
            chapters=[]
        )
        self.book_parts[part_id] = part
        return part
    
    def get_book_part(self, part_id: str) -> Optional[BookPart]:
        return self.book_parts.get(part_id)
    
    def get_all_book_parts(self) -> List[BookPart]:
        return list(self.book_parts.values())
    
    def update_book_part(self, part_id: str, part_data: BookPartBase) -> Optional[BookPart]:
        if part_id in self.book_parts:
            updated_part = BookPart(
                id=part_id,
                title=part_data.title,
                description=part_data.description,
                order=part_data.order,
                chapters=self.book_parts[part_id].chapters  # Preserve existing chapters
            )
            self.book_parts[part_id] = updated_part
            return updated_part
        return None
    
    def delete_book_part(self, part_id: str) -> bool:
        if part_id in self.book_parts:
            del self.book_parts[part_id]
            return True
        return False