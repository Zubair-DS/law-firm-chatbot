"""
Search API endpoints.
"""

import time
from typing import List

from fastapi import APIRouter, HTTPException, Query

from app.core.exceptions import ValidationError
from app.core.logging import get_logger
from app.models.search import SearchQuery, SearchResponse, SearchResult
from app.services.azure_openai import get_openai_service
from app.services.azure_search import get_search_service

logger = get_logger(__name__)
router = APIRouter(prefix="/search", tags=["search"])


@router.post("", response_model=SearchResponse)
async def search_documents(query: SearchQuery):
    """
    Search documents using text and/or vector search.
    
    Args:
        query: Search query parameters
        
    Returns:
        Search results
    """
    try:
        start_time = time.time()
        
        # Generate embedding for the query if using vector or hybrid search
        if query.search_type in ["vector", "hybrid"]:
            try:
                query_embedding = await get_openai_service().generate_embedding(query.query)
                # Add embedding to query object for search service
                setattr(query, 'vector', query_embedding)
            except Exception as e:
                logger.warning(f"Failed to generate query embedding: {str(e)}")
                # Fall back to text search if embedding generation fails
                if query.search_type == "vector":
                    query.search_type = "keyword"
        
        # Perform search
        results = await get_search_service().search_documents(query)
        
        # Calculate search time
        search_time_ms = (time.time() - start_time) * 1000
        
        # Create response
        response = SearchResponse(
            query=query.query,
            results=results,
            total_results=len(results),
            search_time_ms=search_time_ms,
            search_type=query.search_type,
            filters_applied=query.filters
        )
        
        logger.info(
            f"Search completed: '{query.query}' - {len(results)} results in {search_time_ms:.1f}ms"
        )
        return response
        
    except ValidationError as e:
        logger.error(f"Search validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Search error: {str(e)}")
        raise HTTPException(status_code=500, detail="Search failed")


@router.get("/quick")
async def quick_search(
    q: str = Query(..., description="Search query"),
    limit: int = Query(default=5, ge=1, le=20, description="Number of results"),
    search_type: str = Query(default="hybrid", regex="^(vector|keyword|hybrid)$")
):
    """
    Quick search endpoint for simple queries.
    
    Args:
        q: Search query string
        limit: Maximum number of results
        search_type: Type of search to perform
        
    Returns:
        Search results
    """
    try:
        # Create search query
        search_query = SearchQuery(
            query=q,
            top_k=limit,
            search_type=search_type
        )
        
        # Perform search using the main search endpoint logic
        start_time = time.time()
        
        # Generate embedding if needed
        if search_type in ["vector", "hybrid"]:
            try:
                query_embedding = await get_openai_service().generate_embedding(q)
                setattr(search_query, 'vector', query_embedding)
            except Exception as e:
                logger.warning(f"Failed to generate query embedding: {str(e)}")
                if search_type == "vector":
                    search_query.search_type = "keyword"
        
        # Perform search
        results = await get_search_service().search_documents(search_query)
        
        # Calculate search time
        search_time_ms = (time.time() - start_time) * 1000
        
        # Create simplified response
        response = {
            "query": q,
            "results": [
                {
                    "document_id": result.document_id,
                    "text": result.text[:200] + "..." if len(result.text) > 200 else result.text,
                    "score": result.score,
                    "filename": result.document_metadata.get("filename", ""),
                    "highlights": result.highlights
                }
                for result in results
            ],
            "total": len(results),
            "search_time_ms": search_time_ms
        }
        
        logger.info(f"Quick search completed: '{q}' - {len(results)} results")
        return response
        
    except Exception as e:
        logger.error(f"Quick search error: {str(e)}")
        raise HTTPException(status_code=500, detail="Search failed")
