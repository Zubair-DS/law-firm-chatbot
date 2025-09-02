"""
Voice processing service for legal conversation management.
Handles voice interaction flow, conversation state, and legal-specific processing.
"""

import asyncio
import io
import logging
import time
import uuid
from datetime import datetime
from enum import Enum
from typing import Dict, Any, List, Optional, AsyncGenerator
from pathlib import Path

from app.core.config import settings
from app.services.azure_speech import get_azure_speech_service
from app.services.azure_chat import chat_service
from app.services.azure_search import get_search_service
from app.models.search import SearchQuery

logger = logging.getLogger(__name__)


class VoiceConversationState(Enum):
    """Voice conversation states."""
    IDLE = "idle"
    LISTENING = "listening"
    PROCESSING = "processing"
    SPEAKING = "speaking"
    WAITING = "waiting"
    ERROR = "error"


class VoiceConversation:
    """Manages a voice conversation session."""
    
    def __init__(self, conversation_id: str = None):
        """Initialize voice conversation."""
        self.conversation_id = conversation_id or str(uuid.uuid4())
        self.state = VoiceConversationState.IDLE
        self.created_at = datetime.utcnow()
        self.last_activity = datetime.utcnow()
        self.message_history: List[Dict[str, Any]] = []
        self.context_documents: List[Dict[str, Any]] = []
        
        # Services
        self.speech_service = get_azure_speech_service()
        self.chat_service = chat_service
        self.search_service = get_search_service()
        
        logger.info(f"Created voice conversation: {self.conversation_id}")
    
    async def process_voice_input(self, audio_data: bytes, audio_format: str = "wav") -> Dict[str, Any]:
        """
        Process voice input through the complete pipeline.
        """
        try:
            self.state = VoiceConversationState.PROCESSING
            self.last_activity = datetime.utcnow()
            
            # Step 1: Speech to Text
            stt_result = await self._speech_to_text(audio_data, audio_format)
            if not stt_result["success"]:
                return self._create_error_response("Speech recognition failed", stt_result)
            
            recognized_text = stt_result["text"]
            legal_terms = stt_result.get("legal_terms_detected", [])
            
            logger.info(f"Recognized speech: {recognized_text}")
            logger.info(f"Legal terms detected: {legal_terms}")
            
            # Step 2: Process legal query and search documents
            query_result = await self._process_legal_query(recognized_text)
            if not query_result["success"]:
                return self._create_error_response("Query processing failed", query_result)
            
            # Step 3: Generate AI response
            response_result = await self._generate_ai_response(
                recognized_text, 
                query_result["documents"],
                legal_terms
            )
            if not response_result["success"]:
                return self._create_error_response("Response generation failed", response_result)
            
            # Step 4: Convert response to speech
            tts_result = await self._text_to_speech(response_result["response_text"])
            if not tts_result["success"]:
                return self._create_error_response("Speech synthesis failed", tts_result)
            
            # Step 5: Update conversation history
            self._update_conversation_history(recognized_text, response_result["response_text"], legal_terms)
            
            self.state = VoiceConversationState.WAITING
            
            return {
                "success": True,
                "conversation_id": self.conversation_id,
                "user_speech": {
                    "text": recognized_text,
                    "confidence": stt_result["confidence"],
                    "legal_terms": legal_terms,
                    "processing_time": stt_result["processing_time"]
                },
                "ai_response": {
                    "text": response_result["response_text"],
                    "audio_data": tts_result.get("audio_data"),
                    "audio_file": tts_result.get("audio_file"),
                    "processing_time": tts_result["processing_time"],
                    "sources": response_result.get("sources", [])
                },
                "documents_found": len(query_result["documents"]),
                "total_processing_time": time.time() - stt_result.get("start_time", time.time())
            }
            
        except Exception as e:
            logger.error(f"Voice processing error: {e}")
            self.state = VoiceConversationState.ERROR
            return self._create_error_response("Voice processing failed", {"error": str(e)})
    
    async def _speech_to_text(self, audio_data: bytes, audio_format: str) -> Dict[str, Any]:
        """Convert speech to text with legal terminology enhancement."""
        try:
            # Create audio stream
            audio_stream = io.BytesIO(audio_data)
            
            # Process with Azure Speech Service
            result = await self.speech_service.speech_to_text_from_stream(audio_stream)
            
            # Validate result
            if not result["success"] or not result["text"].strip():
                return {
                    "success": False,
                    "error": "No speech recognized or empty result",
                    "text": "",
                    "confidence": 0.0
                }
            
            return result
            
        except Exception as e:
            logger.error(f"Speech-to-text error: {e}")
            return {
                "success": False,
                "error": str(e),
                "text": "",
                "confidence": 0.0
            }
    
    async def _process_legal_query(self, query_text: str) -> Dict[str, Any]:
        """Process legal query and search relevant documents."""
        try:
            # Search for relevant legal documents
            search_query = SearchQuery(
                query=query_text,
                search_type="hybrid",  # Use both semantic and text search
                top_k=5
            )
            
            search_results = await self.search_service.search_documents(search_query)
            
            # Convert search results to documents format
            documents = []
            for result in search_results:
                documents.append({
                    "title": result.filename or "Unknown Document",
                    "content": result.content,
                    "score": result.score,
                    "document_id": result.document_id
                })
            
            # Store context documents for this conversation
            self.context_documents = documents
            
            logger.info(f"Found {len(documents)} relevant documents for query: {query_text}")
            
            return {
                "success": True,
                "documents": documents,
                "query": query_text,
                "search_score": sum(doc.get("score", 0) for doc in documents) / max(len(documents), 1)
            }
            
        except Exception as e:
            logger.error(f"Legal query processing error: {e}")
            return {
                "success": False,
                "error": str(e),
                "documents": [],
                "query": query_text
            }
    
    async def _generate_ai_response(self, user_query: str, documents: List[Dict], legal_terms: List[str]) -> Dict[str, Any]:
        """Generate AI response with legal context."""
        try:
            # Build context from relevant documents
            context_text = self._build_document_context(documents)
            
            # Create legal-focused prompt
            legal_prompt = self._create_legal_prompt(user_query, context_text, legal_terms)
            
            # Generate response using Azure OpenAI
            chat_result = await self.chat_service.generate_chat_response(
                user_message=legal_prompt,
                conversation_history=None,  # Could be enhanced with conversation history
                use_documents=True,
                max_tokens=500   # Reasonable length for voice responses
            )
            
            if not chat_result.get("response"):
                return {
                    "success": False,
                    "error": "No response generated from chat service",
                    "response_text": ""
                }
            
            response_text = chat_result["response"]
            
            # Post-process response for voice delivery
            voice_optimized_response = self._optimize_for_voice(response_text)
            
            return {
                "success": True,
                "response_text": voice_optimized_response,
                "original_response": response_text,
                "sources": [doc.get("title", "Unknown") for doc in documents[:3]],
                "tokens_used": chat_result.get("tokens_used", 0)
            }
            
        except Exception as e:
            logger.error(f"AI response generation error: {e}")
            return {
                "success": False,
                "error": str(e),
                "response_text": ""
            }
    
    async def _text_to_speech(self, text: str) -> Dict[str, Any]:
        """Convert text to speech with professional legal voice."""
        try:
            # Generate unique filename for audio output
            audio_filename = f"voice_response_{self.conversation_id}_{int(time.time())}.wav"
            audio_path = Path("temp") / audio_filename
            audio_path.parent.mkdir(exist_ok=True)
            
            # Convert to speech
            result = await self.speech_service.text_to_speech(
                text=text,
                output_file=str(audio_path)
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Text-to-speech error: {e}")
            return {
                "success": False,
                "error": str(e),
                "audio_data": None,
                "audio_file": None
            }
    
    def _build_document_context(self, documents: List[Dict]) -> str:
        """Build context string from relevant documents."""
        if not documents:
            return "No specific legal documents found for this query."
        
        context_parts = []
        for i, doc in enumerate(documents[:3], 1):  # Limit to top 3 documents
            title = doc.get("title", f"Document {i}")
            content = doc.get("content", "")[:500]  # Limit content length
            context_parts.append(f"Document {i} - {title}:\n{content}")
        
        return "\n\n".join(context_parts)
    
    def _create_legal_prompt(self, user_query: str, context: str, legal_terms: List[str]) -> str:
        """Create a legal-focused prompt for AI response generation."""
        legal_terms_text = ", ".join(legal_terms) if legal_terms else "general legal inquiry"
        
        prompt = f"""You are a professional legal assistant AI helping with legal research and information.

USER QUERY: {user_query}

LEGAL TERMS DETECTED: {legal_terms_text}

RELEVANT LEGAL DOCUMENTS:
{context}

Please provide a helpful, accurate response that:
1. Addresses the user's legal question professionally
2. References relevant information from the provided documents
3. Uses appropriate legal terminology
4. Includes necessary disclaimers about legal advice
5. Is concise and suitable for voice delivery (under 200 words)
6. Maintains a professional, authoritative tone

Remember: This is informational content only and does not constitute legal advice. Users should consult with qualified legal professionals for specific legal matters.

Response:"""
        
        return prompt
    
    def _optimize_for_voice(self, text: str) -> str:
        """Optimize text response for voice delivery."""
        # Remove markdown formatting
        import re
        text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # Remove bold
        text = re.sub(r'\*(.*?)\*', r'\1', text)      # Remove italic
        text = re.sub(r'`(.*?)`', r'\1', text)        # Remove code formatting
        
        # Replace common symbols with spoken equivalents
        text = text.replace('&', 'and')
        text = text.replace('%', 'percent')
        text = text.replace('@', 'at')
        text = text.replace('#', 'number')
        
        # Ensure proper sentence endings for natural speech flow
        if not text.endswith(('.', '!', '?')):
            text += '.'
        
        return text
    
    def _update_conversation_history(self, user_text: str, ai_response: str, legal_terms: List[str]):
        """Update conversation history with voice interaction."""
        message = {
            "timestamp": datetime.utcnow().isoformat(),
            "user_input": user_text,
            "ai_response": ai_response,
            "legal_terms": legal_terms,
            "type": "voice",
            "context_documents": len(self.context_documents)
        }
        
        self.message_history.append(message)
        
        # Keep only last 10 messages to manage memory
        if len(self.message_history) > 10:
            self.message_history = self.message_history[-10:]
    
    def _create_error_response(self, error_message: str, details: Dict[str, Any]) -> Dict[str, Any]:
        """Create standardized error response."""
        self.state = VoiceConversationState.ERROR
        
        return {
            "success": False,
            "error": error_message,
            "details": details,
            "conversation_id": self.conversation_id,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get conversation summary and statistics."""
        return {
            "conversation_id": self.conversation_id,
            "state": self.state.value,
            "created_at": self.created_at.isoformat(),
            "last_activity": self.last_activity.isoformat(),
            "message_count": len(self.message_history),
            "context_documents": len(self.context_documents),
            "duration_minutes": (datetime.utcnow() - self.created_at).total_seconds() / 60
        }


class VoiceConversationManager:
    """Manages multiple voice conversations."""
    
    def __init__(self):
        """Initialize conversation manager."""
        self.conversations: Dict[str, VoiceConversation] = {}
        logger.info("Voice conversation manager initialized")
    
    def create_conversation(self, conversation_id: str = None) -> VoiceConversation:
        """Create a new voice conversation."""
        conversation = VoiceConversation(conversation_id)
        self.conversations[conversation.conversation_id] = conversation
        return conversation
    
    def get_conversation(self, conversation_id: str) -> Optional[VoiceConversation]:
        """Get existing conversation by ID."""
        return self.conversations.get(conversation_id)
    
    def end_conversation(self, conversation_id: str) -> bool:
        """End and remove a conversation."""
        if conversation_id in self.conversations:
            del self.conversations[conversation_id]
            logger.info(f"Ended voice conversation: {conversation_id}")
            return True
        return False
    
    def get_active_conversations(self) -> List[Dict[str, Any]]:
        """Get list of active conversations."""
        return [conv.get_conversation_summary() for conv in self.conversations.values()]
    
    def cleanup_old_conversations(self, max_age_hours: int = 24):
        """Clean up old conversations."""
        from datetime import timedelta
        cutoff_time = datetime.utcnow() - timedelta(hours=max_age_hours)
        
        to_remove = []
        for conv_id, conversation in self.conversations.items():
            if conversation.last_activity < cutoff_time:
                to_remove.append(conv_id)
        
        for conv_id in to_remove:
            del self.conversations[conv_id]
            logger.info(f"Cleaned up old conversation: {conv_id}")
        
        return len(to_remove)


# Global instance
voice_conversation_manager = VoiceConversationManager()


def get_voice_conversation_manager() -> VoiceConversationManager:
    """Get voice conversation manager instance."""
    return voice_conversation_manager
