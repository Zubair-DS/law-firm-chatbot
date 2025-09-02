"""
Document management API endpoints.
"""

from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import JSONResponse

from app.core.exceptions import NotFoundError, ProcessingError, ValidationError
from app.core.logging import get_logger
from app.models.document import (
    DocumentListResponse,
    DocumentResponse,
    DocumentUrlRequest,
    DocumentUploadRequest,
    DocumentChunkResponse,
    DeleteDocumentResponse
)
from app.services.document_processor import get_document_processor
from app.services.azure_search import get_search_service

logger = get_logger(__name__)
router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    metadata: str = Form(default="{}")
):
    """
    Upload and process a document.
    
    Args:
        file: Uploaded file (PDF, DOC, DOCX)
        metadata: Optional metadata as JSON string
        
    Returns:
        Document processing result
    """
    try:
        # Validate file
        if not file.filename:
            raise ValidationError("No file provided")
        
        # Read file content
        file_content = await file.read()
        if not file_content:
            raise ValidationError("File is empty")
        
        # Parse metadata
        import json
        try:
            metadata_dict = json.loads(metadata) if metadata != "{}" else {}
        except json.JSONDecodeError:
            raise ValidationError("Invalid metadata JSON format")
        
        # Process the document
        document = await get_document_processor().process_uploaded_file(
            file_content=file_content,
            filename=file.filename,
            content_type=file.content_type or "application/octet-stream",
            metadata=metadata_dict
        )
        
        # Convert to response model
        response = DocumentResponse(
            id=document.id,
            filename=document.metadata.filename,
            file_type=document.metadata.file_type,
            status=document.status,
            upload_date=document.metadata.upload_date,
            processed_date=document.metadata.processed_date,
            chunk_count=document.metadata.chunk_count,
            total_tokens=document.metadata.total_tokens,
            metadata=metadata_dict,
            error_message=document.error_message
        )
        
        logger.info(f"Successfully uploaded and processed document: {file.filename}")
        return response
        
    except (ValidationError, ProcessingError) as e:
        logger.error(f"Document upload failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error during document upload: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/process-url", response_model=DocumentResponse)
async def process_url(request: DocumentUrlRequest):
    """
    Process a URL by extracting its content.
    
    Args:
        request: URL processing request
        
    Returns:
        Document processing result
    """
    try:
        # Process the URL
        document = await get_document_processor().process_url(
            url=str(request.url),
            metadata=request.metadata
        )
        
        # Convert to response model
        response = DocumentResponse(
            id=document.id,
            filename=document.metadata.filename,
            file_type=document.metadata.file_type,
            status=document.status,
            upload_date=document.metadata.upload_date,
            processed_date=document.metadata.processed_date,
            chunk_count=document.metadata.chunk_count,
            total_tokens=document.metadata.total_tokens,
            metadata=request.metadata,
            error_message=document.error_message
        )
        
        logger.info(f"Successfully processed URL: {request.url}")
        return response
        
    except (ValidationError, ProcessingError) as e:
        logger.error(f"URL processing failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error during URL processing: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    page: int = 1,
    page_size: int = 10,
    file_type: Optional[str] = None
):
    """
    List all documents with pagination.
    
    Args:
        page: Page number (1-based)
        page_size: Number of documents per page
        file_type: Optional filter by file type
        
    Returns:
        Paginated list of documents
    """
    try:
        # Validate pagination parameters
        if page < 1:
            raise ValidationError("Page number must be >= 1")
        if page_size < 1 or page_size > 100:
            raise ValidationError("Page size must be between 1 and 100")
        
        # This is a simplified implementation
        # In a real application, you would store document metadata in a database
        # For now, we'll return mock data or implement basic search-based listing
        
        # Get index statistics
        stats = await get_search_service().get_index_statistics()
        
        # For demo purposes, return empty list with correct pagination structure
        documents = []  # This would be populated from actual document storage
        total = 0
        
        response = DocumentListResponse(
            documents=documents,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=0
        )
        
        logger.info(f"Listed documents: page {page}, size {page_size}")
        return response
        
    except ValidationError as e:
        logger.error(f"Document listing validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error during document listing: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: str):
    """
    Get details of a specific document.
    
    Args:
        document_id: ID of the document
        
    Returns:
        Document details
    """
    try:
        # Get document chunks to verify document exists
        chunks = await get_document_processor().get_document_chunks(document_id)
        
        if not chunks:
            raise NotFoundError(f"Document with ID {document_id} not found")
        
        # Extract document metadata from first chunk
        first_chunk = chunks[0]
        metadata = first_chunk.get("metadata", {})
        
        # Create response from available data
        response = DocumentResponse(
            id=document_id,
            filename=metadata.get("filename", "unknown"),
            file_type=metadata.get("file_type", "unknown"),
            status="completed",  # If chunks exist, processing was completed
            upload_date=datetime.fromisoformat(metadata.get("upload_date", datetime.utcnow().isoformat())),
            chunk_count=len(chunks),
            total_tokens=sum(chunk.get("token_count", 0) for chunk in chunks),
            metadata=metadata
        )
        
        logger.info(f"Retrieved document details: {document_id}")
        return response
        
    except NotFoundError as e:
        logger.error(f"Document not found: {str(e)}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error retrieving document {document_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.delete("/{document_id}", response_model=DeleteDocumentResponse)
async def delete_document(document_id: str):
    """
    Delete a document and all its associated data.
    
    Args:
        document_id: ID of the document to delete
        
    Returns:
        Deletion confirmation
    """
    try:
        # Verify document exists by checking for chunks
        chunks = await get_document_processor().get_document_chunks(document_id)
        if not chunks:
            raise NotFoundError(f"Document with ID {document_id} not found")
        
        # Delete the document
        success = await get_document_processor().delete_document(document_id)
        
        if not success:
            raise ProcessingError("Failed to delete document")
        
        response = DeleteDocumentResponse(
            id=document_id,
            message="Document successfully deleted",
            deleted_at=datetime.utcnow()
        )
        
        logger.info(f"Successfully deleted document: {document_id}")
        return response
        
    except NotFoundError as e:
        logger.error(f"Document not found for deletion: {str(e)}")
        raise HTTPException(status_code=404, detail=str(e))
    except ProcessingError as e:
        logger.error(f"Document deletion failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error deleting document {document_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{document_id}/chunks", response_model=DocumentChunkResponse)
async def get_document_chunks(document_id: str):
    """
    Get all chunks for a specific document.
    
    Args:
        document_id: ID of the document
        
    Returns:
        Document chunks
    """
    try:
        chunks = await get_document_processor().get_document_chunks(document_id)
        
        if not chunks:
            raise NotFoundError(f"No chunks found for document {document_id}")
        
        response = DocumentChunkResponse(
            chunks=[
                {
                    "id": chunk["id"],
                    "document_id": document_id,
                    "chunk_index": chunk["chunk_index"],
                    "text": chunk["text"],
                    "token_count": chunk["token_count"],
                    "metadata": chunk["metadata"]
                }
                for chunk in chunks
            ],
            total=len(chunks),
            document_id=document_id
        )
        
        logger.info(f"Retrieved {len(chunks)} chunks for document: {document_id}")
        return response
        
    except NotFoundError as e:
        logger.error(f"Document chunks not found: {str(e)}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error retrieving chunks for document {document_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")
