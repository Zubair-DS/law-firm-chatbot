"""
Integration tests for API endpoints.
"""

import json
from unittest.mock import AsyncMock, patch

import pytest
from fastapi import status
from httpx import AsyncClient


class TestHealthEndpoints:
    """Test cases for health check endpoints."""
    
    async def test_basic_health_check(self, async_client: AsyncClient):
        """Test basic health check endpoint."""
        response = await async_client.get("/api/v1/health")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "version" in data
    
    async def test_liveness_check(self, async_client: AsyncClient):
        """Test liveness check endpoint."""
        response = await async_client.get("/api/v1/health/live")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "alive"


class TestDocumentEndpoints:
    """Test cases for document management endpoints."""
    
    async def test_upload_document_no_auth(self, async_client: AsyncClient):
        """Test document upload without authentication."""
        files = {"file": ("test.pdf", b"fake pdf content", "application/pdf")}
        response = await async_client.post("/api/v1/documents/upload", files=files)
        
        # Should fail due to missing API key
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    async def test_upload_document_with_auth(self, async_client: AsyncClient, mock_env_vars):
        """Test document upload with authentication."""
        headers = {"X-API-Key": "testapi"}
        files = {"file": ("test.pdf", b"fake pdf content", "application/pdf")}
        
        with patch("app.services.document_processor.document_processor.process_uploaded_file") as mock_process:
            # Mock the document processing
            from app.models.document import Document, DocumentMetadata, DocumentType, ProcessingStatus
            from datetime import datetime
            
            mock_doc = Document(
                id="test-doc-id",
                metadata=DocumentMetadata(
                    filename="test.pdf",
                    file_type=DocumentType.PDF,
                    file_size=100,
                    upload_date=datetime.utcnow(),
                    chunk_count=5,
                    total_tokens=1000
                ),
                status=ProcessingStatus.COMPLETED
            )
            mock_process.return_value = mock_doc
            
            response = await async_client.post(
                "/api/v1/documents/upload",
                files=files,
                headers=headers
            )
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["id"] == "test-doc-id"
            assert data["filename"] == "test.pdf"
            assert data["status"] == "completed"
    
    async def test_process_url(self, async_client: AsyncClient, mock_env_vars):
        """Test URL processing endpoint."""
        headers = {"X-API-Key": "testapi"}
        payload = {
            "url": "https://example.com/document.html",
            "metadata": {"category": "test"}
        }
        
        with patch("app.services.document_processor.document_processor.process_url") as mock_process:
            # Mock the URL processing
            from app.models.document import Document, DocumentMetadata, DocumentType, ProcessingStatus
            from datetime import datetime
            
            mock_doc = Document(
                id="test-url-id",
                metadata=DocumentMetadata(
                    filename="url_test-url-id.html",
                    file_type=DocumentType.URL,
                    source_url="https://example.com/document.html",
                    upload_date=datetime.utcnow(),
                    chunk_count=3,
                    total_tokens=500
                ),
                status=ProcessingStatus.COMPLETED
            )
            mock_process.return_value = mock_doc
            
            response = await async_client.post(
                "/api/v1/documents/process-url",
                json=payload,
                headers=headers
            )
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["id"] == "test-url-id"
            assert data["file_type"] == "url"
    
    async def test_list_documents(self, async_client: AsyncClient, mock_env_vars):
        """Test document listing endpoint."""
        headers = {"X-API-Key": "testapi"}
        
        with patch("app.services.azure_search.search_service.get_index_statistics") as mock_stats:
            mock_stats.return_value = {"total_chunks": 10}
            
            response = await async_client.get(
                "/api/v1/documents",
                headers=headers
            )
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert "documents" in data
            assert "total" in data
            assert "page" in data
    
    async def test_get_document_not_found(self, async_client: AsyncClient, mock_env_vars):
        """Test getting non-existent document."""
        headers = {"X-API-Key": "testapi"}
        
        with patch("app.services.document_processor.document_processor.get_document_chunks") as mock_chunks:
            mock_chunks.return_value = []
            
            response = await async_client.get(
                "/api/v1/documents/nonexistent-id",
                headers=headers
            )
            
            assert response.status_code == status.HTTP_404_NOT_FOUND


class TestSearchEndpoints:
    """Test cases for search endpoints."""
    
    async def test_search_documents(self, async_client: AsyncClient, mock_env_vars):
        """Test document search endpoint."""
        headers = {"X-API-Key": "testapi"}
        payload = {
            "query": "contract terms",
            "top_k": 5,
            "search_type": "hybrid"
        }
        
        with patch("app.services.azure_search.search_service.search_documents") as mock_search:
            with patch("app.services.azure_openai.openai_service.generate_embedding") as mock_embedding:
                mock_embedding.return_value = [0.1] * 1536
                mock_search.return_value = []
                
                response = await async_client.post(
                    "/api/v1/search",
                    json=payload,
                    headers=headers
                )
                
                assert response.status_code == status.HTTP_200_OK
                data = response.json()
                assert data["query"] == "contract terms"
                assert "results" in data
                assert "search_time_ms" in data
    
    async def test_quick_search(self, async_client: AsyncClient, mock_env_vars):
        """Test quick search endpoint."""
        headers = {"X-API-Key": "testapi"}
        
        with patch("app.services.azure_search.search_service.search_documents") as mock_search:
            with patch("app.services.azure_openai.openai_service.generate_embedding") as mock_embedding:
                mock_embedding.return_value = [0.1] * 1536
                mock_search.return_value = []
                
                response = await async_client.get(
                    "/api/v1/search/quick?q=test&limit=3",
                    headers=headers
                )
                
                assert response.status_code == status.HTTP_200_OK
                data = response.json()
                assert data["query"] == "test"
                assert "results" in data
    
    async def test_search_without_query(self, async_client: AsyncClient, mock_env_vars):
        """Test search without query parameter."""
        headers = {"X-API-Key": "testapi"}
        payload = {
            "top_k": 5
        }
        
        response = await async_client.post(
            "/api/v1/search",
            json=payload,
            headers=headers
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
