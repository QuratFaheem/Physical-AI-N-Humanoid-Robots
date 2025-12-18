from typing import List, Optional
from datetime import datetime
import uuid
from ..models.base_models import Chapter, ChapterBase


class ChapterService:
    def __init__(self):
        # In a real implementation, this would connect to a database
        self.chapters = {}
    
    def create_chapter(self, chapter_data: ChapterBase) -> Chapter:
        chapter_id = str(uuid.uuid4())
        chapter = Chapter(
            id=chapter_id,
            title=chapter_data.title,
            content=chapter_data.content,
            order=chapter_data.order,
            part_id=chapter_data.part_id,
            sections=[]
        )
        self.chapters[chapter_id] = chapter
        
        # Add chapter to the part's chapter list
        # In a real implementation, this would be handled by the part service
        return chapter
    
    def get_chapter(self, chapter_id: str) -> Optional[Chapter]:
        return self.chapters.get(chapter_id)
    
    def get_chapters_by_part(self, part_id: str) -> List[Chapter]:
        return [ch for ch in self.chapters.values() if ch.part_id == part_id]
    
    def update_chapter(self, chapter_id: str, chapter_data: ChapterBase) -> Optional[Chapter]:
        if chapter_id in self.chapters:
            updated_chapter = Chapter(
                id=chapter_id,
                title=chapter_data.title,
                content=chapter_data.content,
                order=chapter_data.order,
                part_id=chapter_data.part_id,
                sections=self.chapters[chapter_id].sections  # Preserve existing sections
            )
            self.chapters[chapter_id] = updated_chapter
            return updated_chapter
        return None
    
    def delete_chapter(self, chapter_id: str) -> bool:
        if chapter_id in self.chapters:
            del self.chapters[chapter_id]
            return True
        return False