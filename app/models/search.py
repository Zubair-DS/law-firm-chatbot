"""
Pydantic models for search-related operations.
"""

from typing import Dict, List, Optional, Union

from pydantic import BaseModel, Field, field_validator


class SearchQuery(BaseModel):
    """Search query model."""
    query: str = Field(..., min_length=1, max_length=1000)
    filters: Optional[Dict[str, Union[str, List[str]]]] = Field(default_factory=dict)
    top_k: int = Field(default=10, ge=1, le=100)
    include_embeddings: bool = Field(default=False)
    search_type: str = Field(default="hybrid", pattern="^(vector|keyword|hybrid)$")
    
    @field_validator('query')
    @classmethod
    def validate_query_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Query cannot be empty')
        return v.strip()
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "query": "contract termination clauses",
                "filters": {
                    "document_type": ["pdf", "docx"],
                    "category": "contract"
                },
                "top_k": 5,
                "search_type": "hybrid"
            }
        }
    }


class SearchResult(BaseModel):
    """Individual search result model."""
    document_id: str
    chunk_id: str
    chunk_index: int
    text: str
    score: float
    metadata: Dict[str, Union[str, int, float]] = Field(default_factory=dict)
    document_metadata: Dict[str, Union[str, int, float]] = Field(default_factory=dict)
    highlights: List[str] = Field(default_factory=list)


class SearchResponse(BaseModel):
    """Search response model."""
    query: str
    results: List[SearchResult]
    total_results: int
    search_time_ms: float
    search_type: str
    filters_applied: Dict[str, Union[str, List[str]]] = Field(default_factory=dict)
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "query": "contract termination clauses",
                "results": [
                    {
                        "document_id": "doc_123",
                        "chunk_id": "chunk_456",
                        "chunk_index": 2,
                        "text": "This contract may be terminated...",
                        "score": 0.85,
                        "metadata": {"page": 3},
                        "document_metadata": {"filename": "contract.pdf"},
                        "highlights": ["terminated"]
                    }
                ],
                "total_results": 15,
                "search_time_ms": 45.2,
                "search_type": "hybrid"
            }
        }
    }


class SimilaritySearchQuery(BaseModel):
    """Similarity search query model."""
    document_id: str
    chunk_id: Optional[str] = None
    top_k: int = Field(default=10, ge=1, le=50)
    threshold: float = Field(default=0.7, ge=0.0, le=1.0)
    exclude_same_document: bool = Field(default=True)
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "document_id": "doc_123",
                "chunk_id": "chunk_456",
                "top_k": 5,
                "threshold": 0.75,
                "exclude_same_document": True
            }
        }
    }


class SearchSuggestion(BaseModel):
    """Search suggestion model."""
    text: str
    score: float
    category: Optional[str] = None


class SearchSuggestionsResponse(BaseModel):
    """Search suggestions response model."""
    query: str
    suggestions: List[SearchSuggestion]
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "query": "contract",
                "suggestions": [
                    {"text": "contract termination", "score": 0.9},
                    {"text": "contract renewal", "score": 0.8},
                    {"text": "contract clauses", "score": 0.7}
                ]
            }
        }
    }
