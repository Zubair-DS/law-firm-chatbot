"""
Chat endpoints for the Law Firm Chatbot
Handles chat interactions, document summarization, and information extraction
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import logging

from app.core.exceptions import ChatServiceError
from app.services.azure_chat import chat_service
from app.core.middleware import verify_api_key

logger = logging.getLogger(__name__)
router = APIRouter()

# Request/Response Models
class ChatMessage(BaseModel):
    """Single chat message"""
    role: str = Field(..., description="Role: 'user' or 'assistant'")
    content: str = Field(..., description="Message content")

class ChatRequest(BaseModel):
    """Chat request model"""
    message: str = Field(..., description="User message", min_length=1)
    conversation_history: Optional[List[ChatMessage]] = Field(
        default=None, 
        description="Previous conversation messages (last 10 will be used)"
    )
    use_documents: bool = Field(
        default=True, 
        description="Whether to search for relevant documents"
    )
    max_tokens: Optional[int] = Field(
        default=None, 
        description="Maximum tokens for response (overrides default)"
    )

class ChatResponse(BaseModel):
    """Chat response model"""
    response: str = Field(..., description="AI assistant response")
    model: str = Field(..., description="Model used for generation")
    tokens_used: int = Field(..., description="Total tokens consumed")
    prompt_tokens: int = Field(..., description="Tokens used for prompt")
    completion_tokens: int = Field(..., description="Tokens used for completion")
    relevant_documents: int = Field(..., description="Number of relevant documents found")
    finish_reason: str = Field(..., description="Reason for completion")

class DocumentSummaryRequest(BaseModel):
    """Document summarization request"""
    content: str = Field(..., description="Document content to summarize", min_length=10)
    document_name: str = Field(..., description="Name of the document")

class DocumentSummaryResponse(BaseModel):
    """Document summary response"""
    summary: str = Field(..., description="Document summary")
    document_name: str = Field(..., description="Original document name")
    tokens_used: int = Field(..., description="Tokens consumed")
    model: str = Field(..., description="Model used")

class InformationExtractionRequest(BaseModel):
    """Information extraction request"""
    content: str = Field(..., description="Document content for extraction", min_length=10)
    extraction_type: str = Field(
        default="general", 
        description="Type of extraction: general, contract, case, correspondence"
    )

class InformationExtractionResponse(BaseModel):
    """Information extraction response"""
    extracted_info: str = Field(..., description="Extracted information")
    extraction_type: str = Field(..., description="Type of extraction performed")
    tokens_used: int = Field(..., description="Tokens consumed")
    model: str = Field(..., description="Model used")

@router.post("/chat", response_model=ChatResponse)
async def chat_with_assistant(
    request: ChatRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Chat with the AI assistant using GPT-4.1-mini
    
    This endpoint allows users to have conversations with the AI assistant.
    The assistant can search through uploaded documents to provide contextual responses.
    """
    try:
        logger.info(f"Processing chat request: {request.message[:100]}...")
        
        # Convert conversation history to the expected format
        conversation_history = None
        if request.conversation_history:
            conversation_history = [
                {"role": msg.role, "content": msg.content}
                for msg in request.conversation_history
            ]
        
        # Generate response
        response_data = await chat_service.generate_chat_response(
            user_message=request.message,
            conversation_history=conversation_history,
            use_documents=request.use_documents,
            max_tokens=request.max_tokens
        )
        
        logger.info(f"Chat response generated successfully. Tokens used: {response_data['tokens_used']}")
        
        return ChatResponse(**response_data)
        
    except ChatServiceError as e:
        logger.error(f"Chat service error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail="An unexpected error occurred while processing your request")

@router.post("/chat/summarize", response_model=DocumentSummaryResponse)
async def summarize_document(
    request: DocumentSummaryRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Generate a summary of a legal document
    
    This endpoint creates comprehensive summaries of legal documents,
    highlighting key points, important clauses, and legal implications.
    """
    try:
        logger.info(f"Processing document summary request for: {request.document_name}")
        
        summary_data = await chat_service.summarize_document(
            document_content=request.content,
            document_name=request.document_name
        )
        
        logger.info(f"Document summary generated successfully for: {request.document_name}")
        
        return DocumentSummaryResponse(**summary_data)
        
    except ChatServiceError as e:
        logger.error(f"Document summarization error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error in summarize endpoint: {e}")
        raise HTTPException(status_code=500, detail="An unexpected error occurred while summarizing the document")

@router.post("/chat/extract", response_model=InformationExtractionResponse)
async def extract_information(
    request: InformationExtractionRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Extract key information from a legal document
    
    This endpoint extracts structured information from legal documents
    based on the specified extraction type (general, contract, case, correspondence).
    """
    try:
        logger.info(f"Processing information extraction request: {request.extraction_type}")
        
        # Validate extraction type
        valid_types = ["general", "contract", "case", "correspondence"]
        if request.extraction_type not in valid_types:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid extraction type. Must be one of: {', '.join(valid_types)}"
            )
        
        extraction_data = await chat_service.extract_key_information(
            document_content=request.content,
            extraction_type=request.extraction_type
        )
        
        logger.info(f"Information extraction completed: {request.extraction_type}")
        
        return InformationExtractionResponse(**extraction_data)
        
    except ChatServiceError as e:
        logger.error(f"Information extraction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error in extract endpoint: {e}")
        raise HTTPException(status_code=500, detail="An unexpected error occurred while extracting information")

@router.get("/chat/health")
async def chat_health_check():
    """
    Health check for chat service
    
    Returns the status of the chat service and available models.
    """
    try:
        # Test basic chat service functionality
        test_response = await chat_service.generate_chat_response(
            user_message="Hello, this is a health check test.",
            use_documents=False,
            max_tokens=50
        )
        
        return {
            "status": "healthy",
            "service": "Azure OpenAI Chat Service",
            "model": test_response["model"],
            "test_tokens_used": test_response["tokens_used"],
            "timestamp": "2024-01-01T00:00:00Z"  # This will be updated by middleware
        }
        
    except Exception as e:
        logger.error(f"Chat health check failed: {e}")
        return {
            "status": "unhealthy",
            "service": "Azure OpenAI Chat Service",
            "error": str(e),
            "timestamp": "2024-01-01T00:00:00Z"
        }

# Add router to the main application
router.tags = ["Chat"]
