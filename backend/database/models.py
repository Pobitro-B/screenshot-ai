from typing import Optional, List
from sqlmodel import Field, SQLModel, Relationship
from datetime import datetime

class Screenshot(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    filename: str
    file_path: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Metadata
    ocr_text: Optional[str] = None
    category: Optional[str] = None # e.g., "Study Notes", "Event"
    source_app: Optional[str] = None
    
    # Processing Status
    is_processed: bool = Field(default=False)
    processing_error: Optional[str] = None

class Tag(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str

class ScreenshotTagLink(SQLModel, table=True):
    screenshot_id: Optional[int] = Field(default=None, foreign_key="screenshot.id", primary_key=True)
    tag_id: Optional[int] = Field(default=None, foreign_key="tag.id", primary_key=True)
