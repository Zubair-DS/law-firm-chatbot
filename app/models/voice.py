"""
Pydantic models for voice interaction endpoints.
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum

from pydantic import BaseModel, Field


class AudioFormat(str, Enum):
    """Supported audio formats."""
    WAV = "wav"
    MP3 = "mp3"
    WEBM = "webm"
    OGG = "ogg"


class VoiceLanguage(str, Enum):
    """Supported voice languages."""
    EN_US = "en-US"
    EN_GB = "en-GB"
    EN_CA = "en-CA"
    EN_AU = "en-AU"


class ProfessionalVoice(str, Enum):
    """Professional voices for legal practice."""
    JENNY_NEURAL = "en-US-JennyNeural"    # Female, Professional
    GUY_NEURAL = "en-US-GuyNeural"        # Male, Professional
    SARA_NEURAL = "en-US-SaraNeural"      # Female, Warm
    DAVIS_NEURAL = "en-US-DavisNeural"    # Male, Confident


class VoiceUploadRequest(BaseModel):
    """Request model for voice file upload."""
    conversation_id: Optional[str] = Field(None, description="Conversation ID for context")
    audio_format: AudioFormat = Field(AudioFormat.WAV, description="Audio file format")
    language: VoiceLanguage = Field(VoiceLanguage.EN_US, description="Speech language")
    enable_legal_vocabulary: bool = Field(True, description="Enable legal terminology enhancement")


class SpeechToTextRequest(BaseModel):
    """Request model for speech-to-text conversion."""
    conversation_id: Optional[str] = Field(None, description="Conversation ID for context")
    audio_format: AudioFormat = Field(AudioFormat.WAV, description="Audio format")
    language: VoiceLanguage = Field(VoiceLanguage.EN_US, description="Speech recognition language")
    enable_legal_vocabulary: bool = Field(True, description="Enable legal terminology enhancement")
    timeout_seconds: int = Field(30, description="Processing timeout in seconds", ge=5, le=120)


class TextToSpeechRequest(BaseModel):
    """Request model for text-to-speech conversion."""
    text: str = Field(..., description="Text to convert to speech", min_length=1, max_length=5000)
    voice: ProfessionalVoice = Field(ProfessionalVoice.JENNY_NEURAL, description="Voice for synthesis")
    language: VoiceLanguage = Field(VoiceLanguage.EN_US, description="Speech language")
    audio_format: AudioFormat = Field(AudioFormat.WAV, description="Output audio format")
    enable_legal_enhancement: bool = Field(True, description="Enable legal text enhancement")
    include_disclaimer: bool = Field(True, description="Include legal disclaimer")


class SSMLRequest(BaseModel):
    """Request model for SSML-based text-to-speech."""
    ssml_text: str = Field(..., description="SSML-formatted text", min_length=1, max_length=10000)
    voice: ProfessionalVoice = Field(ProfessionalVoice.JENNY_NEURAL, description="Voice for synthesis")
    audio_format: AudioFormat = Field(AudioFormat.WAV, description="Output audio format")


class VoiceConversationRequest(BaseModel):
    """Request model for voice conversation."""
    conversation_id: Optional[str] = Field(None, description="Existing conversation ID")
    audio_format: AudioFormat = Field(AudioFormat.WAV, description="Audio format")
    voice_settings: Optional[Dict[str, Any]] = Field(None, description="Voice processing settings")


class VoiceSettingsUpdate(BaseModel):
    """Request model for updating voice settings."""
    default_voice: Optional[ProfessionalVoice] = Field(None, description="Default voice for responses")
    default_language: Optional[VoiceLanguage] = Field(None, description="Default language")
    enable_legal_vocabulary: Optional[bool] = Field(None, description="Enable legal terminology")
    enable_disclaimers: Optional[bool] = Field(None, description="Enable automatic legal disclaimers")
    speech_timeout: Optional[int] = Field(None, description="Speech processing timeout", ge=5, le=120)
    response_speed: Optional[float] = Field(None, description="Speech speed multiplier", ge=0.5, le=2.0)


class SpeechRecognitionResult(BaseModel):
    """Response model for speech recognition results."""
    success: bool = Field(..., description="Recognition success status")
    text: str = Field("", description="Recognized text")
    confidence: float = Field(0.0, description="Recognition confidence score", ge=0.0, le=1.0)
    processing_time: float = Field(0.0, description="Processing time in seconds")
    legal_terms_detected: List[str] = Field(default_factory=list, description="Legal terms found in speech")
    language_detected: Optional[str] = Field(None, description="Detected language")
    error: Optional[str] = Field(None, description="Error message if recognition failed")


class SpeechSynthesisResult(BaseModel):
    """Response model for speech synthesis results."""
    success: bool = Field(..., description="Synthesis success status")
    audio_file: Optional[str] = Field(None, description="Path to generated audio file")
    audio_duration: float = Field(0.0, description="Audio duration in seconds")
    processing_time: float = Field(0.0, description="Processing time in seconds")
    voice_used: str = Field("", description="Voice model used for synthesis")
    error: Optional[str] = Field(None, description="Error message if synthesis failed")


class VoiceConversationResult(BaseModel):
    """Response model for complete voice conversation."""
    success: bool = Field(..., description="Conversation processing success")
    conversation_id: str = Field(..., description="Conversation identifier")
    user_speech: SpeechRecognitionResult = Field(..., description="Speech recognition results")
    ai_response: Dict[str, Any] = Field(..., description="AI response details")
    documents_found: int = Field(0, description="Number of relevant documents found")
    total_processing_time: float = Field(0.0, description="Total processing time in seconds")
    error: Optional[str] = Field(None, description="Error message if conversation failed")


class VoiceConversationSummary(BaseModel):
    """Summary model for voice conversations."""
    conversation_id: str = Field(..., description="Conversation identifier")
    state: str = Field(..., description="Current conversation state")
    created_at: datetime = Field(..., description="Conversation creation time")
    last_activity: datetime = Field(..., description="Last activity time")
    message_count: int = Field(0, description="Number of messages exchanged")
    context_documents: int = Field(0, description="Number of context documents")
    duration_minutes: float = Field(0.0, description="Conversation duration in minutes")


class VoiceCapabilities(BaseModel):
    """Model for voice system capabilities."""
    available_voices: List[Dict[str, Any]] = Field(..., description="Available professional voices")
    supported_languages: List[str] = Field(..., description="Supported speech languages")
    supported_audio_formats: List[str] = Field(..., description="Supported audio formats")
    features: Dict[str, bool] = Field(..., description="Available voice features")
    performance_metrics: Dict[str, float] = Field(..., description="System performance metrics")


class LegalVocabularyItem(BaseModel):
    """Model for legal vocabulary items."""
    term: str = Field(..., description="Legal term")
    pronunciation: Optional[str] = Field(None, description="Phonetic pronunciation guide")
    definition: Optional[str] = Field(None, description="Brief definition")
    category: Optional[str] = Field(None, description="Legal category (e.g., 'litigation', 'corporate')")
    usage_frequency: Optional[int] = Field(None, description="Usage frequency in legal documents")


class VoiceQualityMetrics(BaseModel):
    """Model for voice quality metrics."""
    speech_recognition_accuracy: float = Field(..., description="STT accuracy percentage", ge=0.0, le=100.0)
    synthesis_quality_score: float = Field(..., description="TTS quality score", ge=0.0, le=10.0)
    legal_term_accuracy: float = Field(..., description="Legal terminology accuracy", ge=0.0, le=100.0)
    average_response_time: float = Field(..., description="Average response time in seconds")
    user_satisfaction: Optional[float] = Field(None, description="User satisfaction score", ge=0.0, le=10.0)


class VoiceInteractionHistory(BaseModel):
    """Model for voice interaction history."""
    timestamp: datetime = Field(..., description="Interaction timestamp")
    user_input: str = Field(..., description="User speech input")
    ai_response: str = Field(..., description="AI response text")
    legal_terms: List[str] = Field(default_factory=list, description="Legal terms in interaction")
    interaction_type: str = Field("voice", description="Type of interaction")
    context_documents: int = Field(0, description="Number of context documents used")
    processing_time: float = Field(0.0, description="Processing time in seconds")
    quality_score: Optional[float] = Field(None, description="Interaction quality score")


class VoiceStreamingMessage(BaseModel):
    """Model for WebSocket voice streaming messages."""
    type: str = Field(..., description="Message type (audio, text, status, error)")
    conversation_id: str = Field(..., description="Conversation identifier")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Message timestamp")
    data: Dict[str, Any] = Field(..., description="Message data")
    sequence_number: Optional[int] = Field(None, description="Message sequence number")


class VoiceErrorResponse(BaseModel):
    """Model for voice processing errors."""
    success: bool = Field(False, description="Always false for error responses")
    error_code: str = Field(..., description="Error code identifier")
    error_message: str = Field(..., description="Human-readable error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")
    conversation_id: Optional[str] = Field(None, description="Associated conversation ID")
    suggested_actions: List[str] = Field(default_factory=list, description="Suggested user actions")


class VoiceHealthCheck(BaseModel):
    """Model for voice service health check."""
    status: str = Field(..., description="Service status (healthy, degraded, unhealthy)")
    azure_speech_status: str = Field(..., description="Azure Speech Service status")
    voice_processing_status: str = Field(..., description="Voice processing pipeline status")
    last_check: datetime = Field(..., description="Last health check timestamp")
    response_time_ms: float = Field(..., description="Health check response time")
    active_conversations: int = Field(..., description="Number of active voice conversations")
    error_rate_24h: float = Field(..., description="Error rate in last 24 hours")
    uptime_percentage: float = Field(..., description="Service uptime percentage")
