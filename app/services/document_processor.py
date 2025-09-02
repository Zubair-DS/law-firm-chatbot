"""
Document processing service for handling various document types.
"""

import uuid
from datetime import datetime
from typing import Dict, List, Optional, Union

from app.core.config import settings
from app.core.exceptions import ProcessingError, ValidationError
from app.core.logging import get_logger
from app.models.document import Document, DocumentChunk, DocumentMetadata, DocumentType, ProcessingStatus
from app.services.azure_blob import get_blob_service
from app.services.azure_openai import get_openai_service
from app.services.azure_search import get_search_service
from app.utils.text_extraction import extract_text_from_file, extract_text_from_url
from app.utils.chunking import chunk_text

logger = get_logger(__name__)


class DocumentProcessingService:
    """Service for processing documents and managing their lifecycle."""
    
    def __init__(self):
        """Initialize the document processing service."""
        self.max_file_size = settings.max_file_size_bytes
        self.allowed_file_types = settings.allowed_file_types
        self.chunk_size = settings.chunk_size
        self.chunk_overlap = settings.chunk_overlap
        
        logger.info("Initialized Document Processing Service")
    
    def _validate_file(self, filename: str, file_size: int, file_type: str) -> None:
        """
        Validate file properties.
        
        Args:
            filename: Name of the file
            file_size: Size of the file in bytes
            file_type: Type/extension of the file
        """
        # Check file size
        if file_size > self.max_file_size:
            raise ValidationError(
                f"File size ({file_size} bytes) exceeds maximum allowed size ({self.max_file_size} bytes)"
            )
        
        # Check file type
        if file_type.lower() not in self.allowed_file_types:
            raise ValidationError(
                f"File type '{file_type}' is not allowed. Supported types: {', '.join(self.allowed_file_types)}"
            )
        
        # Check filename
        if not filename or len(filename.strip()) == 0:
            raise ValidationError("Filename cannot be empty")
    
    async def process_uploaded_file(
        self, 
        file_content: bytes, 
        filename: str, 
        content_type: str,
        metadata: Optional[Dict[str, Union[str, int, float]]] = None
    ) -> Document:
        """
        Process an uploaded file.
        
        Args:
            file_content: Content of the uploaded file
            filename: Name of the file
            content_type: MIME type of the file
            metadata: Additional metadata
            
        Returns:
            Processed document object
        """
        try:
            # Generate document ID
            document_id = str(uuid.uuid4())
            
            # Determine file type from filename
            file_extension = filename.split('.')[-1].lower() if '.' in filename else ''
            if not file_extension:
                raise ValidationError("File must have an extension")
            
            # Validate file
            self._validate_file(filename, len(file_content), file_extension)
            
            # Create document metadata
            doc_metadata = DocumentMetadata(
                filename=filename,
                file_type=DocumentType(file_extension),
                file_size=len(file_content),
                upload_date=datetime.utcnow(),
                chunk_count=0,
                total_tokens=0
            )
            
            # Create document object
            document = Document(
                id=document_id,
                metadata=doc_metadata,
                status=ProcessingStatus.PENDING
            )
            
            logger.info(f"Starting processing for document: {filename} (ID: {document_id})")
            
            # Update status to processing
            document.status = ProcessingStatus.PROCESSING
            
            try:
                # Upload file to blob storage
                blob_name = f"documents/{document_id}/{filename}"
                blob_url = await get_blob_service().upload_file(
                    file_content=file_content,
                    blob_name=blob_name,
                    content_type=content_type,
                    metadata={
                        "document_id": document_id,
                        "original_filename": filename,
                        **(metadata or {})
                    }
                )
                document.blob_url = blob_url
                
                # Extract text from file
                extracted_text = extract_text_from_file(file_content, file_extension)
                if not extracted_text or not extracted_text.strip():
                    raise ProcessingError("No text could be extracted from the file")
                
                # Create text chunks
                text_chunks = chunk_text(
                    text=extracted_text,
                    chunk_size=self.chunk_size,
                    overlap_size=self.chunk_overlap
                )
                
                if not text_chunks:
                    raise ProcessingError("No text chunks could be created")
                
                # Create document chunks
                document_chunks = []
                total_tokens = 0
                
                for i, chunk_text in enumerate(text_chunks):
                    chunk_id = f"{document_id}_chunk_{i}"
                    token_count = get_openai_service().count_tokens(chunk_text)
                    total_tokens += token_count
                    
                    chunk = DocumentChunk(
                        id=chunk_id,
                        document_id=document_id,
                        chunk_index=i,
                        text=chunk_text,
                        token_count=token_count,
                        metadata={
                            "filename": filename,
                            "file_type": file_extension,
                            "upload_date": doc_metadata.upload_date.isoformat(),
                            **(metadata or {})
                        }
                    )
                    document_chunks.append(chunk)
                
                # Generate embeddings for chunks
                chunk_texts = [chunk.text for chunk in document_chunks]
                embeddings = await get_openai_service().generate_embeddings_batch(chunk_texts)
                
                # Add embeddings to chunks
                for chunk, embedding in zip(document_chunks, embeddings):
                    if embedding:  # Only add if embedding generation was successful
                        chunk.embedding = embedding
                
                # Index chunks in Azure Cognitive Search
                valid_chunks = [chunk for chunk in document_chunks if chunk.embedding]
                if valid_chunks:
                    await get_search_service().index_document_chunks(valid_chunks)
                else:
                    raise ProcessingError("No valid embeddings were generated for document chunks")
                
                # Update document with chunks and metadata
                document.chunks = document_chunks
                document.metadata.chunk_count = len(document_chunks)
                document.metadata.total_tokens = total_tokens
                document.metadata.processed_date = datetime.utcnow()
                document.status = ProcessingStatus.COMPLETED
                
                logger.info(
                    f"Successfully processed document: {filename} "
                    f"({len(document_chunks)} chunks, {total_tokens} tokens)"
                )
                
                return document
                
            except Exception as e:
                # Update document status to failed
                document.status = ProcessingStatus.FAILED
                document.error_message = str(e)
                
                # Try to clean up blob if it was uploaded
                if document.blob_url:
                    try:
                        blob_name = f"documents/{document_id}/{filename}"
                        await get_blob_service().delete_file(blob_name)
                    except Exception as cleanup_error:
                        logger.warning(f"Failed to cleanup blob: {str(cleanup_error)}")
                
                raise ProcessingError(f"Document processing failed: {str(e)}")
                
        except Exception as e:
            logger.error(f"Failed to process uploaded file {filename}: {str(e)}")
            raise
    
    async def process_url(
        self, 
        url: str, 
        metadata: Optional[Dict[str, Union[str, int, float]]] = None
    ) -> Document:
        """
        Process a URL by extracting its content.
        
        Args:
            url: URL to process
            metadata: Additional metadata
            
        Returns:
            Processed document object
        """
        try:
            # Generate document ID
            document_id = str(uuid.uuid4())
            
            # Create document metadata
            doc_metadata = DocumentMetadata(
                filename=f"url_{document_id}.html",
                file_type=DocumentType.URL,
                source_url=url,
                upload_date=datetime.utcnow(),
                chunk_count=0,
                total_tokens=0
            )
            
            # Create document object
            document = Document(
                id=document_id,
                metadata=doc_metadata,
                status=ProcessingStatus.PENDING
            )
            
            logger.info(f"Starting processing for URL: {url} (ID: {document_id})")
            
            # Update status to processing
            document.status = ProcessingStatus.PROCESSING
            
            try:
                # Extract text from URL
                extracted_text = await extract_text_from_url(url)
                if not extracted_text or not extracted_text.strip():
                    raise ProcessingError("No text could be extracted from the URL")
                
                # Store extracted content in blob storage
                blob_name = f"documents/{document_id}/content.html"
                blob_url = await get_blob_service().upload_file(
                    file_content=extracted_text.encode('utf-8'),
                    blob_name=blob_name,
                    content_type="text/html",
                    metadata={
                        "document_id": document_id,
                        "source_url": url,
                        **(metadata or {})
                    }
                )
                document.blob_url = blob_url
                
                # Create text chunks
                text_chunks = chunk_text(
                    text=extracted_text,
                    chunk_size=self.chunk_size,
                    overlap_size=self.chunk_overlap
                )
                
                if not text_chunks:
                    raise ProcessingError("No text chunks could be created")
                
                # Create document chunks
                document_chunks = []
                total_tokens = 0
                
                for i, chunk_text in enumerate(text_chunks):
                    chunk_id = f"{document_id}_chunk_{i}"
                    token_count = get_openai_service().count_tokens(chunk_text)
                    total_tokens += token_count
                    
                    chunk = DocumentChunk(
                        id=chunk_id,
                        document_id=document_id,
                        chunk_index=i,
                        text=chunk_text,
                        token_count=token_count,
                        metadata={
                            "filename": doc_metadata.filename,
                            "file_type": "url",
                            "source_url": url,
                            "upload_date": doc_metadata.upload_date.isoformat(),
                            **(metadata or {})
                        }
                    )
                    document_chunks.append(chunk)
                
                # Generate embeddings for chunks
                chunk_texts = [chunk.text for chunk in document_chunks]
                embeddings = await get_openai_service().generate_embeddings_batch(chunk_texts)
                
                # Add embeddings to chunks
                for chunk, embedding in zip(document_chunks, embeddings):
                    if embedding:  # Only add if embedding generation was successful
                        chunk.embedding = embedding
                
                # Index chunks in Azure Cognitive Search
                valid_chunks = [chunk for chunk in document_chunks if chunk.embedding]
                if valid_chunks:
                    await get_search_service().index_document_chunks(valid_chunks)
                else:
                    raise ProcessingError("No valid embeddings were generated for document chunks")
                
                # Update document with chunks and metadata
                document.chunks = document_chunks
                document.metadata.chunk_count = len(document_chunks)
                document.metadata.total_tokens = total_tokens
                document.metadata.processed_date = datetime.utcnow()
                document.status = ProcessingStatus.COMPLETED
                
                logger.info(
                    f"Successfully processed URL: {url} "
                    f"({len(document_chunks)} chunks, {total_tokens} tokens)"
                )
                
                return document
                
            except Exception as e:
                # Update document status to failed
                document.status = ProcessingStatus.FAILED
                document.error_message = str(e)
                
                # Try to clean up blob if it was uploaded
                if document.blob_url:
                    try:
                        blob_name = f"documents/{document_id}/content.html"
                        await get_blob_service().delete_file(blob_name)
                    except Exception as cleanup_error:
                        logger.warning(f"Failed to cleanup blob: {str(cleanup_error)}")
                
                raise ProcessingError(f"URL processing failed: {str(e)}")
                
        except Exception as e:
            logger.error(f"Failed to process URL {url}: {str(e)}")
            raise
    
    async def delete_document(self, document_id: str) -> bool:
        """
        Delete a document and all its associated data.
        
        Args:
            document_id: ID of the document to delete
            
        Returns:
            True if deletion was successful
        """
        try:
            logger.info(f"Starting deletion for document: {document_id}")
            
            # Delete from search index
            await get_search_service().delete_document_chunks(document_id)
            
            # Delete from blob storage
            try:
                # List all blobs for this document
                blobs = await get_blob_service().list_files(prefix=f"documents/{document_id}/")
                
                # Delete each blob
                for blob in blobs:
                    await get_blob_service().delete_file(blob['name'])
                
                logger.info(f"Deleted {len(blobs)} blobs for document {document_id}")
                
            except Exception as e:
                logger.warning(f"Failed to delete some blobs for document {document_id}: {str(e)}")
            
            logger.info(f"Successfully deleted document: {document_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete document {document_id}: {str(e)}")
            raise ProcessingError(f"Document deletion failed: {str(e)}")
    
    async def get_document_chunks(self, document_id: str) -> List[dict]:
        """
        Get all chunks for a specific document.
        
        Args:
            document_id: ID of the document
            
        Returns:
            List of document chunks
        """
        try:
            chunks = await get_search_service().get_document_chunks(document_id)
            logger.info(f"Retrieved {len(chunks)} chunks for document {document_id}")
            return chunks
        except Exception as e:
            logger.error(f"Failed to get chunks for document {document_id}: {str(e)}")
            raise


# Global service instance (lazy initialization)
_document_processor = None

def get_document_processor() -> DocumentProcessingService:
    """Get the global Document Processing service instance."""
    global _document_processor
    if _document_processor is None:
        _document_processor = DocumentProcessingService()
    return _document_processor
