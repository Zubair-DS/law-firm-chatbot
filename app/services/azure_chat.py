"""
Azure OpenAI Chat Service for Law Firm Chatbot
Handles chat interactions using GPT-4.1-mini model
"""

import asyncio
from typing import List, Dict, Any, Optional
import logging
from openai import AsyncAzureOpenAI
from app.core.config import get_settings
from app.core.exceptions import ChatServiceError
from app.services.azure_search import AzureSearchService

logger = logging.getLogger(__name__)

class AzureChatService:
    """Service for handling chat interactions with Azure OpenAI GPT-4.1-mini"""
    
    def __init__(self):
        self.settings = get_settings()
        self.client = AsyncAzureOpenAI(
            api_key=self.settings.azure_openai_api_key,
            api_version=self.settings.azure_openai_api_version,
            azure_endpoint=self.settings.azure_openai_endpoint
        )
        self.search_service = AzureSearchService()
        
    async def generate_chat_response(
        self,
        user_message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        use_documents: bool = True,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Generate a chat response using GPT-4.1-mini with optional document context
        
        Args:
            user_message: The user's message
            conversation_history: Previous conversation messages
            use_documents: Whether to search for relevant documents
            max_tokens: Maximum tokens for the response
            
        Returns:
            Dict containing the response and metadata
        """
        try:
            # Build the conversation messages
            messages = []
            
            # System message with law firm context
            system_message = self._build_system_message()
            messages.append({"role": "system", "content": system_message})
            
            # Add conversation history if provided
            if conversation_history:
                messages.extend(conversation_history[-10:])  # Keep last 10 messages
            
            # Search for relevant documents if requested
            relevant_docs = []
            if use_documents:
                try:
                    search_results = await self.search_service.search_documents(
                        query=user_message,
                        top_k=5
                    )
                    relevant_docs = [doc.get("content", "") for doc in search_results.get("documents", [])]
                except Exception as e:
                    logger.warning(f"Document search failed: {e}")
            
            # Add document context to user message if available
            enhanced_message = self._enhance_message_with_context(user_message, relevant_docs)
            messages.append({"role": "user", "content": enhanced_message})
            
            # Generate response using GPT-4.1-mini
            response = await self.client.chat.completions.create(
                model=self.settings.azure_openai_chat_deployment,
                messages=messages,
                max_tokens=max_tokens or self.settings.chat_max_response_tokens,
                temperature=self.settings.chat_temperature,
                top_p=self.settings.chat_top_p,
                frequency_penalty=self.settings.chat_frequency_penalty,
                presence_penalty=self.settings.chat_presence_penalty
            )
            
            # Extract response content
            response_content = response.choices[0].message.content
            
            return {
                "response": response_content,
                "model": self.settings.azure_openai_chat_deployment,
                "tokens_used": response.usage.total_tokens,
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "relevant_documents": len(relevant_docs),
                "finish_reason": response.choices[0].finish_reason
            }
            
        except Exception as e:
            logger.error(f"Chat generation failed: {e}")
            raise ChatServiceError(f"Failed to generate chat response: {str(e)}")
    
    def _build_system_message(self) -> str:
        """Build the system message for the law firm chatbot"""
        return """You are an AI assistant for a law firm. Your role is to help with:

1. **Document Analysis**: Analyze legal documents, contracts, case files, and research materials
2. **Legal Research**: Provide insights based on uploaded legal documents and precedents
3. **Case Preparation**: Help organize and summarize case-related information
4. **Client Communication**: Draft professional correspondence and summaries
5. **Legal Writing**: Assist with legal memos, briefs, and documentation

**Guidelines:**
- Always maintain professional, accurate, and helpful responses
- Base your answers on the provided documents when available
- If information is not in the documents, clearly state that limitation
- Never provide specific legal advice - always recommend consulting with qualified attorneys
- Maintain client confidentiality and data security
- Use clear, professional language appropriate for legal professionals

**Important:** You are an AI assistant tool for legal professionals. All responses should be reviewed by qualified attorneys before use in any legal proceedings or client communications."""

    def _enhance_message_with_context(self, user_message: str, relevant_docs: List[str]) -> str:
        """Enhance user message with relevant document context"""
        if not relevant_docs:
            return user_message
        
        context = "\n\n".join([f"Document {i+1}:\n{doc[:1000]}..." for i, doc in enumerate(relevant_docs[:3])])
        
        enhanced_message = f"""Based on the following relevant documents from our knowledge base, please answer this question:

QUESTION: {user_message}

RELEVANT DOCUMENTS:
{context}

Please provide a comprehensive answer based on the documents above. If the documents don't contain sufficient information to answer the question, please indicate that clearly."""

        return enhanced_message

    async def summarize_document(self, document_content: str, document_name: str) -> Dict[str, Any]:
        """
        Generate a summary of a legal document
        
        Args:
            document_content: The content of the document to summarize
            document_name: Name of the document
            
        Returns:
            Dict containing the summary and metadata
        """
        try:
            # Truncate document if too long
            max_content_length = 8000  # Leave room for system message
            if len(document_content) > max_content_length:
                document_content = document_content[:max_content_length] + "..."
            
            messages = [
                {
                    "role": "system",
                    "content": "You are a legal document summarization assistant. Provide clear, concise summaries of legal documents highlighting key points, important clauses, dates, parties involved, and significant legal implications."
                },
                {
                    "role": "user",
                    "content": f"Please provide a comprehensive summary of this legal document named '{document_name}':\n\n{document_content}"
                }
            ]
            
            response = await self.client.chat.completions.create(
                model=self.settings.azure_openai_chat_deployment,
                messages=messages,
                max_tokens=1000,
                temperature=0.3  # Lower temperature for more factual summaries
            )
            
            return {
                "summary": response.choices[0].message.content,
                "document_name": document_name,
                "tokens_used": response.usage.total_tokens,
                "model": self.settings.azure_openai_chat_deployment
            }
            
        except Exception as e:
            logger.error(f"Document summarization failed: {e}")
            raise ChatServiceError(f"Failed to summarize document: {str(e)}")

    async def extract_key_information(self, document_content: str, extraction_type: str = "general") -> Dict[str, Any]:
        """
        Extract key information from a legal document
        
        Args:
            document_content: The content of the document
            extraction_type: Type of information to extract (general, contract, case, etc.)
            
        Returns:
            Dict containing extracted information
        """
        try:
            extraction_prompts = {
                "general": "Extract key information including: parties involved, important dates, monetary amounts, key terms, and main obligations.",
                "contract": "Extract contract-specific information: parties, contract type, effective dates, termination dates, payment terms, key obligations, and important clauses.",
                "case": "Extract case-specific information: case name, court, judges, parties, case type, key dates, current status, and important rulings or decisions.",
                "correspondence": "Extract communication details: sender, recipient, date, subject matter, key points, action items, and deadlines."
            }
            
            prompt = extraction_prompts.get(extraction_type, extraction_prompts["general"])
            
            # Truncate document if too long
            max_content_length = 8000
            if len(document_content) > max_content_length:
                document_content = document_content[:max_content_length] + "..."
            
            messages = [
                {
                    "role": "system",
                    "content": f"You are a legal information extraction assistant. {prompt} Format the response as a structured list with clear categories."
                },
                {
                    "role": "user",
                    "content": f"Extract key information from this legal document:\n\n{document_content}"
                }
            ]
            
            response = await self.client.chat.completions.create(
                model=self.settings.azure_openai_chat_deployment,
                messages=messages,
                max_tokens=800,
                temperature=0.2  # Very low temperature for factual extraction
            )
            
            return {
                "extracted_info": response.choices[0].message.content,
                "extraction_type": extraction_type,
                "tokens_used": response.usage.total_tokens,
                "model": self.settings.azure_openai_chat_deployment
            }
            
        except Exception as e:
            logger.error(f"Information extraction failed: {e}")
            raise ChatServiceError(f"Failed to extract information: {str(e)}")

# Create a singleton instance
chat_service = AzureChatService()
