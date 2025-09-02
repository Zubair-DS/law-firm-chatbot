"""
Pydantic models for document-related operations.
"""

from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Union

from pydantic import BaseModel, Field, HttpUrl, field_validator


class DocumentType(str, Enum):
    """Supported document types."""
    PDF = "pdf"
    DOC = "doc"
    DOCX = "docx"
    URL = "url"


class ProcessingStatus(str, Enum):
    """Document processing status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class DocumentMetadata(BaseModel):
    """Document metadata model."""
    filename: str
    file_type: DocumentType
    file_size: Optional[int] = None
    source_url: Optional[HttpUrl] = None
    upload_date: datetime
    processed_date: Optional[datetime] = None
    chunk_count: int = 0
    total_tokens: int = 0
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class DocumentChunk(BaseModel):
    """Document chunk model."""
    id: str
    document_id: str
    chunk_index: int
    text: str
    token_count: int
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Union[str, int, float]] = Field(default_factory=dict)
    
    @field_validator('text')
    @classmethod
    def validate_text_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Text cannot be empty')
        return v.strip()


class Document(BaseModel):
    """Complete document model."""
    id: str
    metadata: DocumentMetadata
    status: ProcessingStatus
    chunks: List[DocumentChunk] = Field(default_factory=list)
    error_message: Optional[str] = None
    blob_url: Optional[str] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class DocumentUploadRequest(BaseModel):
    """Request model for document upload."""
    metadata: Optional[Dict[str, Union[str, int, float]]] = Field(default_factory=dict)
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "metadata": {
                    "category": "contract",
                    "department": "legal",
                    "priority": "high"
                }
            }
        }
    }


class DocumentUrlRequest(BaseModel):
    """Request model for processing a URL."""
    url: HttpUrl
    metadata: Optional[Dict[str, Union[str, int, float]]] = Field(default_factory=dict)
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "url": "https://example.com/legal-document.html",
                "metadata": {
                    "category": "policy",
                    "source": "company_website"
                }
            }
        }
    }


class DocumentResponse(BaseModel):
    """Response model for document operations."""
    id: str
    filename: str
    file_type: DocumentType
    status: ProcessingStatus
    upload_date: datetime
    processed_date: Optional[datetime] = None
    chunk_count: int = 0
    total_tokens: int = 0
    metadata: Dict[str, Union[str, int, float]] = Field(default_factory=dict)
    error_message: Optional[str] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class DocumentListResponse(BaseModel):
    """Response model for listing documents."""
    documents: List[DocumentResponse]
    total: int
    page: int = 1
    page_size: int = 10
    total_pages: int
    
    @field_validator('total_pages', mode='before')
    @classmethod
    def calculate_total_pages(cls, v, info):
        if v is not None:
            return v
        data = info.data if hasattr(info, 'data') else {}
        total = data.get('total', 0)
        page_size = data.get('page_size', 10)
        return (total + page_size - 1) // page_size if total > 0 else 0


class DocumentChunkResponse(BaseModel):
    """Response model for document chunks."""
    chunks: List[DocumentChunk]
    total: int
    document_id: str


class DeleteDocumentResponse(BaseModel):
    """Response model for document deletion."""
    id: str
    message: str
    deleted_at: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
