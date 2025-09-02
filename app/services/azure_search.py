"""
Azure Cognitive Search service for vector storage and search.
"""

import json
from typing import Dict, List, Optional, Union

from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.aio import SearchClient as AsyncSearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SearchField,
    SearchFieldDataType,
    SimpleField,
    SearchableField,
    VectorSearch,
    VectorSearchProfile,
    HnswAlgorithmConfiguration,
)

from app.core.config import settings
from app.core.exceptions import ExternalServiceError
from app.core.logging import get_logger
from app.models.document import DocumentChunk
from app.models.search import SearchQuery, SearchResult

logger = get_logger(__name__)


class AzureSearchService:
    """Service for interacting with Azure Cognitive Search."""
    
    def __init__(self):
        """Initialize the Azure Cognitive Search service."""
        self.endpoint = settings.azure_search_endpoint
        self.admin_key = settings.azure_search_admin_key
        self.index_name = settings.azure_search_index_name
        
        # Initialize clients
        self.credential = AzureKeyCredential(self.admin_key)
        self.index_client = SearchIndexClient(
            endpoint=self.endpoint,
            credential=self.credential
        )
        self.search_client = SearchClient(
            endpoint=self.endpoint,
            index_name=self.index_name,
            credential=self.credential
        )
        self.async_search_client = AsyncSearchClient(
            endpoint=self.endpoint,
            index_name=self.index_name,
            credential=self.credential
        )
        
        logger.info(f"Initialized Azure Search service with index: {self.index_name}")
    
    async def ensure_index_exists(self, embedding_dimensions: int = 1536) -> None:
        """
        Ensure the search index exists with proper schema.
        
        Args:
            embedding_dimensions: Number of dimensions in embedding vectors
        """
        try:
            # Check if index exists
            try:
                existing_index = self.index_client.get_index(self.index_name)
                logger.info(f"Index '{self.index_name}' already exists")
                return
            except Exception:
                logger.info(f"Index '{self.index_name}' does not exist, creating...")
            
            # Define the index schema
            fields = [
                SimpleField(name="id", type=SearchFieldDataType.String, key=True),
                SimpleField(name="document_id", type=SearchFieldDataType.String, filterable=True),
                SimpleField(name="chunk_index", type=SearchFieldDataType.Int32, filterable=True),
                SearchableField(name="content", type=SearchFieldDataType.String, analyzer_name="en.microsoft"),
                SimpleField(name="token_count", type=SearchFieldDataType.Int32, filterable=True),
                SearchField(
                    name="content_vector",
                    type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                    vector_search_dimensions=embedding_dimensions,
                    vector_search_profile_name="default-vector-profile"
                ),
                SimpleField(name="filename", type=SearchFieldDataType.String, filterable=True, searchable=True),
                SimpleField(name="file_type", type=SearchFieldDataType.String, filterable=True),
                SimpleField(name="upload_date", type=SearchFieldDataType.DateTimeOffset, filterable=True, sortable=True),
                SearchableField(name="metadata", type=SearchFieldDataType.String),
            ]
            
            # Configure vector search
            vector_search = VectorSearch(
                profiles=[
                    VectorSearchProfile(
                        name="default-vector-profile",
                        algorithm_configuration_name="default-hnsw-config"
                    )
                ],
                algorithms=[
                    HnswAlgorithmConfiguration(
                        name="default-hnsw-config",
                        parameters={
                            "m": 4,
                            "efConstruction": 400,
                            "efSearch": 500,
                            "metric": "cosine"
                        }
                    )
                ]
            )
            
            # Create the index
            index = SearchIndex(
                name=self.index_name,
                fields=fields,
                vector_search=vector_search
            )
            
            self.index_client.create_index(index)
            logger.info(f"Successfully created index '{self.index_name}'")
            
        except Exception as e:
            logger.error(f"Failed to ensure index exists: {str(e)}")
            raise ExternalServiceError("Azure Cognitive Search", f"Index creation failed: {str(e)}")
    
    async def index_document_chunks(self, chunks: List[DocumentChunk]) -> None:
        """
        Index document chunks in Azure Cognitive Search.
        
        Args:
            chunks: List of document chunks to index
        """
        if not chunks:
            return
        
        try:
            # Prepare documents for indexing
            documents = []
            for chunk in chunks:
                doc = {
                    "id": chunk.id,
                    "document_id": chunk.document_id,
                    "chunk_index": chunk.chunk_index,
                    "content": chunk.text,
                    "token_count": chunk.token_count,
                    "content_vector": chunk.embedding,
                    "metadata": json.dumps(chunk.metadata)
                }
                
                # Add document metadata if available
                if "filename" in chunk.metadata:
                    doc["filename"] = chunk.metadata["filename"]
                if "file_type" in chunk.metadata:
                    doc["file_type"] = chunk.metadata["file_type"]
                if "upload_date" in chunk.metadata:
                    doc["upload_date"] = chunk.metadata["upload_date"]
                
                documents.append(doc)
            
            # Index documents
            async with self.async_search_client:
                result = await self.async_search_client.upload_documents(documents)
            
            # Check for any failures
            failed_count = sum(1 for r in result if not r.succeeded)
            if failed_count > 0:
                logger.warning(f"Failed to index {failed_count} out of {len(documents)} chunks")
            else:
                logger.info(f"Successfully indexed {len(documents)} chunks")
                
        except Exception as e:
            logger.error(f"Failed to index document chunks: {str(e)}")
            raise ExternalServiceError("Azure Cognitive Search", f"Indexing failed: {str(e)}")
    
    async def search_documents(self, query: SearchQuery) -> List[SearchResult]:
        """
        Search documents using the specified query.
        
        Args:
            query: Search query parameters
            
        Returns:
            List of search results
        """
        try:
            search_params = {
                "search_text": query.query if query.search_type != "vector" else None,
                "top": query.top_k,
                "include_total_count": True,
                "highlight_fields": "content",
                "select": ["id", "document_id", "chunk_index", "content", "token_count", "filename", "file_type", "metadata"]
            }
            
            # Add filters if specified
            if query.filters:
                filter_expressions = []
                for field, value in query.filters.items():
                    if isinstance(value, list):
                        # Multiple values - use 'or' logic
                        or_conditions = [f"{field} eq '{v}'" for v in value]
                        filter_expressions.append(f"({' or '.join(or_conditions)})")
                    else:
                        # Single value
                        filter_expressions.append(f"{field} eq '{value}'")
                
                if filter_expressions:
                    search_params["filter"] = " and ".join(filter_expressions)
            
            # Perform search
            async with self.async_search_client:
                if query.search_type == "vector" and hasattr(query, 'vector'):
                    # Vector search
                    search_params["vector_queries"] = [{
                        "vector": query.vector,
                        "k_nearest_neighbors": query.top_k,
                        "fields": "content_vector"
                    }]
                    results = await self.async_search_client.search(**search_params)
                elif query.search_type == "hybrid":
                    # Hybrid search (both text and vector if available)
                    search_params["vector_queries"] = [{
                        "vector": getattr(query, 'vector', []),
                        "k_nearest_neighbors": query.top_k,
                        "fields": "content_vector"
                    }] if hasattr(query, 'vector') and query.vector else []
                    results = await self.async_search_client.search(**search_params)
                else:
                    # Text search only
                    results = await self.async_search_client.search(**search_params)
            
            # Process results
            search_results = []
            async for result in results:
                search_result = SearchResult(
                    document_id=result["document_id"],
                    chunk_id=result["id"],
                    chunk_index=result["chunk_index"],
                    text=result["content"],
                    score=result.get("@search.score", 0.0),
                    metadata=json.loads(result.get("metadata", "{}")),
                    document_metadata={
                        "filename": result.get("filename", ""),
                        "file_type": result.get("file_type", "")
                    },
                    highlights=result.get("@search.highlights", {}).get("content", [])
                )
                search_results.append(search_result)
            
            logger.info(f"Found {len(search_results)} results for query: {query.query}")
            return search_results
            
        except Exception as e:
            logger.error(f"Search failed: {str(e)}")
            raise ExternalServiceError("Azure Cognitive Search", f"Search failed: {str(e)}")
    
    async def delete_document_chunks(self, document_id: str) -> None:
        """
        Delete all chunks for a specific document.
        
        Args:
            document_id: ID of the document whose chunks to delete
        """
        try:
            # Search for all chunks of the document
            async with self.async_search_client:
                results = await self.async_search_client.search(
                    search_text="*",
                    filter=f"document_id eq '{document_id}'",
                    select=["id"]
                )
                
                # Collect chunk IDs
                chunk_ids = [result["id"] async for result in results]
                
                if chunk_ids:
                    # Delete chunks
                    delete_docs = [{"id": chunk_id} for chunk_id in chunk_ids]
                    await self.async_search_client.delete_documents(delete_docs)
                    logger.info(f"Deleted {len(chunk_ids)} chunks for document {document_id}")
                else:
                    logger.info(f"No chunks found for document {document_id}")
                    
        except Exception as e:
            logger.error(f"Failed to delete chunks for document {document_id}: {str(e)}")
            raise ExternalServiceError("Azure Cognitive Search", f"Delete failed: {str(e)}")
    
    async def get_document_chunks(self, document_id: str) -> List[dict]:
        """
        Get all chunks for a specific document.
        
        Args:
            document_id: ID of the document
            
        Returns:
            List of document chunks
        """
        try:
            async with self.async_search_client:
                results = await self.async_search_client.search(
                    search_text="*",
                    filter=f"document_id eq '{document_id}'",
                    order_by=["chunk_index asc"],
                    select=["id", "chunk_index", "content", "token_count", "metadata"]
                )
                
                chunks = []
                async for result in results:
                    chunk = {
                        "id": result["id"],
                        "chunk_index": result["chunk_index"],
                        "text": result["content"],
                        "token_count": result["token_count"],
                        "metadata": json.loads(result.get("metadata", "{}"))
                    }
                    chunks.append(chunk)
                
                logger.info(f"Retrieved {len(chunks)} chunks for document {document_id}")
                return chunks
                
        except Exception as e:
            logger.error(f"Failed to get chunks for document {document_id}: {str(e)}")
            raise ExternalServiceError("Azure Cognitive Search", f"Get chunks failed: {str(e)}")
    
    async def get_index_statistics(self) -> dict:
        """
        Get statistics about the search index.
        
        Returns:
            Dictionary with index statistics
        """
        try:
            async with self.async_search_client:
                # Get document count
                results = await self.async_search_client.search(
                    search_text="*",
                    include_total_count=True,
                    top=0
                )
                
                total_documents = 0
                async for _ in results:
                    total_documents = results.get_count()
                    break
                
                return {
                    "total_chunks": total_documents,
                    "index_name": self.index_name
                }
                
        except Exception as e:
            logger.error(f"Failed to get index statistics: {str(e)}")
            return {"total_chunks": 0, "index_name": self.index_name}


# Global service instance (lazy initialization)
_search_service = None

def get_search_service() -> AzureSearchService:
    """Get the global Azure Search service instance."""
    global _search_service
    if _search_service is None:
        _search_service = AzureSearchService()
    return _search_service
