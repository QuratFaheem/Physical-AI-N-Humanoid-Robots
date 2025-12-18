from typing import List, Optional
from datetime import datetime
import uuid
from ..models.base_models import Section, SectionBase


class SectionService:
    def __init__(self):
        # In a real implementation, this would connect to a database
        self.sections = {}
    
    def create_section(self, section_data: SectionBase) -> Section:
        section_id = str(uuid.uuid4())
        section = Section(
            id=section_id,
            title=section_data.title,
            content=section_data.content,
            order=section_data.order,
            chapter_id=section_data.chapter_id,
            code_examples=[]
        )
        self.sections[section_id] = section
        
        # Add section to the chapter's section list
        # In a real implementation, this would be handled by the chapter service
        return section
    
    def get_section(self, section_id: str) -> Optional[Section]:
        return self.sections.get(section_id)
    
    def get_sections_by_chapter(self, chapter_id: str) -> List[Section]:
        return [sec for sec in self.sections.values() if sec.chapter_id == chapter_id]
    
    def update_section(self, section_id: str, section_data: SectionBase) -> Optional[Section]:
        if section_id in self.sections:
            updated_section = Section(
                id=section_id,
                title=section_data.title,
                content=section_data.content,
                order=section_data.order,
                chapter_id=section_data.chapter_id,
                code_examples=self.sections[section_id].code_examples  # Preserve existing code examples
            )
            self.sections[section_id] = updated_section
            return updated_section
        return None
    
    def delete_section(self, section_id: str) -> bool:
        if section_id in self.sections:
            del self.sections[section_id]
            return True
        return False