"""
Azure Blob Storage service for document storage.
"""

import asyncio
from datetime import datetime, timedelta
from io import BytesIO
from typing import List, Optional

from azure.storage.blob import BlobServiceClient, generate_blob_sas, BlobSasPermissions
from azure.storage.blob.aio import BlobServiceClient as AsyncBlobServiceClient

from app.core.config import settings
from app.core.exceptions import ExternalServiceError
from app.core.logging import get_logger

logger = get_logger(__name__)


class AzureBlobService:
    """Service for interacting with Azure Blob Storage."""
    
    def __init__(self):
        """Initialize the Azure Blob Storage service."""
        self.account_name = settings.azure_storage_account_name
        self.account_key = settings.azure_storage_account_key
        self.container_name = settings.azure_blob_container_name
        
        # Create connection string
        self.connection_string = (
            f"DefaultEndpointsProtocol=https;"
            f"AccountName={self.account_name};"
            f"AccountKey={self.account_key};"
            f"EndpointSuffix=core.windows.net"
        )
        
        # Initialize clients
        self.blob_service_client = BlobServiceClient.from_connection_string(
            self.connection_string
        )
        self.async_blob_service_client = AsyncBlobServiceClient.from_connection_string(
            self.connection_string
        )
        
        # Ensure container exists
        asyncio.create_task(self._ensure_container_exists())
    
    async def _ensure_container_exists(self) -> None:
        """Ensure the container exists, create if it doesn't."""
        try:
            async with self.async_blob_service_client:
                container_client = self.async_blob_service_client.get_container_client(
                    self.container_name
                )
                
                # Check if container exists
                try:
                    await container_client.get_container_properties()
                    logger.info(f"Container '{self.container_name}' exists")
                except Exception:
                    # Container doesn't exist, create it
                    await container_client.create_container()
                    logger.info(f"Created container '{self.container_name}'")
                    
        except Exception as e:
            logger.error(f"Failed to ensure container exists: {str(e)}")
            raise ExternalServiceError("Azure Blob Storage", f"Container setup failed: {str(e)}")
    
    async def upload_file(
        self, 
        file_content: bytes, 
        blob_name: str, 
        content_type: Optional[str] = None,
        metadata: Optional[dict] = None
    ) -> str:
        """
        Upload a file to Azure Blob Storage.
        
        Args:
            file_content: File content as bytes
            blob_name: Name for the blob
            content_type: MIME type of the file
            metadata: Optional metadata dictionary
            
        Returns:
            Blob URL
        """
        try:
            async with self.async_blob_service_client:
                blob_client = self.async_blob_service_client.get_blob_client(
                    container=self.container_name,
                    blob=blob_name
                )
                
                # Prepare blob properties
                blob_properties = {}
                if content_type:
                    blob_properties['content_type'] = content_type
                
                # Upload the file
                await blob_client.upload_blob(
                    data=file_content,
                    overwrite=True,
                    metadata=metadata or {},
                    **blob_properties
                )
                
                # Get blob URL
                blob_url = blob_client.url
                
                logger.info(f"Successfully uploaded blob: {blob_name}")
                return blob_url
                
        except Exception as e:
            logger.error(f"Failed to upload blob {blob_name}: {str(e)}")
            raise ExternalServiceError("Azure Blob Storage", f"Upload failed: {str(e)}")
    
    async def download_file(self, blob_name: str) -> bytes:
        """
        Download a file from Azure Blob Storage.
        
        Args:
            blob_name: Name of the blob to download
            
        Returns:
            File content as bytes
        """
        try:
            async with self.async_blob_service_client:
                blob_client = self.async_blob_service_client.get_blob_client(
                    container=self.container_name,
                    blob=blob_name
                )
                
                # Download the blob
                blob_data = await blob_client.download_blob()
                content = await blob_data.readall()
                
                logger.info(f"Successfully downloaded blob: {blob_name}")
                return content
                
        except Exception as e:
            logger.error(f"Failed to download blob {blob_name}: {str(e)}")
            raise ExternalServiceError("Azure Blob Storage", f"Download failed: {str(e)}")
    
    async def delete_file(self, blob_name: str) -> bool:
        """
        Delete a file from Azure Blob Storage.
        
        Args:
            blob_name: Name of the blob to delete
            
        Returns:
            True if deleted successfully
        """
        try:
            async with self.async_blob_service_client:
                blob_client = self.async_blob_service_client.get_blob_client(
                    container=self.container_name,
                    blob=blob_name
                )
                
                # Delete the blob
                await blob_client.delete_blob()
                
                logger.info(f"Successfully deleted blob: {blob_name}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to delete blob {blob_name}: {str(e)}")
            raise ExternalServiceError("Azure Blob Storage", f"Delete failed: {str(e)}")
    
    async def list_files(self, prefix: Optional[str] = None) -> List[dict]:
        """
        List files in the container.
        
        Args:
            prefix: Optional prefix to filter blobs
            
        Returns:
            List of blob information dictionaries
        """
        try:
            async with self.async_blob_service_client:
                container_client = self.async_blob_service_client.get_container_client(
                    self.container_name
                )
                
                blobs = []
                async for blob in container_client.list_blobs(name_starts_with=prefix):
                    blobs.append({
                        'name': blob.name,
                        'size': blob.size,
                        'last_modified': blob.last_modified,
                        'content_type': blob.content_settings.content_type if blob.content_settings else None,
                        'metadata': blob.metadata or {}
                    })
                
                logger.info(f"Listed {len(blobs)} blobs with prefix: {prefix}")
                return blobs
                
        except Exception as e:
            logger.error(f"Failed to list blobs: {str(e)}")
            raise ExternalServiceError("Azure Blob Storage", f"List failed: {str(e)}")
    
    def generate_download_url(
        self, 
        blob_name: str, 
        expiry_hours: int = 24
    ) -> str:
        """
        Generate a SAS URL for temporary access to a blob.
        
        Args:
            blob_name: Name of the blob
            expiry_hours: Hours until the URL expires
            
        Returns:
            SAS URL for the blob
        """
        try:
            # Generate SAS token
            sas_token = generate_blob_sas(
                account_name=self.account_name,
                container_name=self.container_name,
                blob_name=blob_name,
                account_key=self.account_key,
                permission=BlobSasPermissions(read=True),
                expiry=datetime.utcnow() + timedelta(hours=expiry_hours)
            )
            
            # Construct the full URL
            blob_url = f"https://{self.account_name}.blob.core.windows.net/{self.container_name}/{blob_name}?{sas_token}"
            
            logger.info(f"Generated SAS URL for blob: {blob_name}")
            return blob_url
            
        except Exception as e:
            logger.error(f"Failed to generate SAS URL for {blob_name}: {str(e)}")
            raise ExternalServiceError("Azure Blob Storage", f"SAS URL generation failed: {str(e)}")
    
    async def get_file_info(self, blob_name: str) -> dict:
        """
        Get information about a specific blob.
        
        Args:
            blob_name: Name of the blob
            
        Returns:
            Blob information dictionary
        """
        try:
            async with self.async_blob_service_client:
                blob_client = self.async_blob_service_client.get_blob_client(
                    container=self.container_name,
                    blob=blob_name
                )
                
                # Get blob properties
                properties = await blob_client.get_blob_properties()
                
                return {
                    'name': blob_name,
                    'size': properties.size,
                    'last_modified': properties.last_modified,
                    'content_type': properties.content_settings.content_type if properties.content_settings else None,
                    'metadata': properties.metadata or {},
                    'etag': properties.etag,
                    'creation_time': properties.creation_time
                }
                
        except Exception as e:
            logger.error(f"Failed to get blob info for {blob_name}: {str(e)}")
            raise ExternalServiceError("Azure Blob Storage", f"Get blob info failed: {str(e)}")


# Global service instance (lazy initialization)
_blob_service = None

def get_blob_service() -> AzureBlobService:
    """Get the global Azure Blob service instance."""
    global _blob_service
    if _blob_service is None:
        _blob_service = AzureBlobService()
    return _blob_service
