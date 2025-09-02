"""
Azure OpenAI service for embeddings generation.
"""

import asyncio
from typing import List

import tiktoken
from openai import AzureOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings
from app.core.exceptions import ExternalServiceError
from app.core.logging import get_logger

logger = get_logger(__name__)


class AzureOpenAIService:
    """Service for interacting with Azure OpenAI."""
    
    def __init__(self):
        """Initialize the Azure OpenAI service."""
        self.embedding_model = settings.azure_openai_embedding_model
        self._client = None
        self._tokenizer = None
        
        logger.info(f"Initialized Azure OpenAI service with model: {self.embedding_model}, deployment: {settings.azure_openai_embedding_deployment}")
    
    @property
    def client(self):
        """Get the Azure OpenAI client, initializing it if needed."""
        if self._client is None:
            self._client = AzureOpenAI(
                azure_endpoint=settings.azure_openai_endpoint,
                api_key=settings.azure_openai_api_key,
                api_version=settings.azure_openai_api_version
            )
        return self._client
    
    @property
    def tokenizer(self):
        """Get the tokenizer, initializing it if needed."""
        if self._tokenizer is None:
            try:
                self._tokenizer = tiktoken.encoding_for_model("text-embedding-3-small")
            except KeyError:
                self._tokenizer = tiktoken.get_encoding("cl100k_base")
        return self._tokenizer
    
    def count_tokens(self, text: str) -> int:
        """Count the number of tokens in a text string."""
        try:
            return len(self.tokenizer.encode(text))
        except Exception as e:
            logger.warning(f"Failed to count tokens: {str(e)}")
            return len(text) // 4
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for a single text."""
        try:
            response = self.client.embeddings.create(
                input=text,
                model=settings.azure_openai_embedding_deployment
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"Failed to generate embedding: {str(e)}")
            raise ExternalServiceError("Azure OpenAI", f"Embedding generation failed: {str(e)}")
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts."""
        try:
            batch_size = 16
            all_embeddings = []
            
            for i in range(0, len(texts), batch_size):
                batch = texts[i:i + batch_size]
                response = self.client.embeddings.create(
                    input=batch,
                    model=settings.azure_openai_embedding_deployment
                )
                batch_embeddings = [item.embedding for item in response.data]
                all_embeddings.extend(batch_embeddings)
                
                if i + batch_size < len(texts):
                    await asyncio.sleep(0.1)
            
            return all_embeddings
        except Exception as e:
            logger.error(f"Failed to generate embeddings batch: {str(e)}")
            raise ExternalServiceError("Azure OpenAI", f"Batch embedding generation failed: {str(e)}")
    
    async def get_embedding_dimensions(self) -> int:
        """Get the dimensions of embeddings produced by the model."""
        try:
            test_response = self.client.embeddings.create(
                input="test",
                model=settings.azure_openai_embedding_deployment
            )
            return len(test_response.data[0].embedding)
        except Exception as e:
            logger.warning(f"Failed to get embedding dimensions: {str(e)}")
            # text-embedding-3-small has 1536 dimensions
            return 1536


# Global service instance (lazy initialization)
_openai_service = None

def get_openai_service() -> AzureOpenAIService:
    """Get the global Azure OpenAI service instance."""
    global _openai_service
    if _openai_service is None:
        _openai_service = AzureOpenAIService()
    return _openai_service
