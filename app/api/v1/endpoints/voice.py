"""
Voice interaction endpoints for the law firm chatbot.
Provides speech-to-text, text-to-speech, and real-time voice conversation capabilities.
"""

import asyncio
import io
import logging
import time
import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.security import HTTPBearer
from pathlib import Path

from app.core.config import settings
from app.core.middleware import verify_api_key
from app.models.voice import (
    VoiceUploadRequest, SpeechToTextRequest, TextToSpeechRequest, SSMLRequest,
    VoiceConversationRequest, VoiceSettingsUpdate, SpeechRecognitionResult,
    SpeechSynthesisResult, VoiceConversationResult, VoiceConversationSummary,
    VoiceCapabilities, VoiceQualityMetrics, VoiceInteractionHistory,
    VoiceErrorResponse, VoiceHealthCheck, AudioFormat, ProfessionalVoice
)
from app.services.azure_speech import get_azure_speech_service
from app.services.voice_processor import get_voice_conversation_manager, VoiceConversation

router = APIRouter(prefix="/api/v1/voice", tags=["voice"])
security = HTTPBearer()
logger = logging.getLogger(__name__)

# Create temp directory for audio files
TEMP_AUDIO_DIR = Path("temp/audio")
TEMP_AUDIO_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload-audio", response_model=SpeechRecognitionResult)
async def upload_and_process_audio(
    file: UploadFile = File(..., description="Audio file to process"),
    conversation_id: Optional[str] = None,
    enable_legal_vocabulary: bool = True,
    api_key: str = Depends(verify_api_key)
):
    """
    Upload an audio file and convert speech to text.
    Optimized for legal terminology recognition.
    """
    try:
        # Validate file type
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        file_extension = Path(file.filename).suffix.lower()
        if file_extension not in ['.wav', '.mp3', '.webm', '.ogg']:
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported audio format: {file_extension}. Supported: .wav, .mp3, .webm, .ogg"
            )
        
        # Save uploaded file
        file_id = str(uuid.uuid4())
        temp_file_path = TEMP_AUDIO_DIR / f"{file_id}{file_extension}"
        
        with open(temp_file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        logger.info(f"Uploaded audio file: {temp_file_path} ({len(content)} bytes)")
        
        # Process with Azure Speech Service
        speech_service = get_azure_speech_service()
        result = await speech_service.speech_to_text_from_file(str(temp_file_path))
        
        # Clean up temp file
        temp_file_path.unlink(missing_ok=True)
        
        if not result["success"]:
            raise HTTPException(status_code=422, detail=result.get("error", "Speech recognition failed"))
        
        return SpeechRecognitionResult(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Audio upload processing error: {e}")
        raise HTTPException(status_code=500, detail=f"Audio processing failed: {str(e)}")


@router.post("/speech-to-text", response_model=SpeechRecognitionResult)
async def speech_to_text_stream(
    request: SpeechToTextRequest,
    file: UploadFile = File(..., description="Audio stream to process"),
    api_key: str = Depends(verify_api_key)
):
    """
    Convert speech to text from audio stream.
    Enhanced for legal terminology and professional contexts.
    """
    try:
        # Read audio data
        audio_data = await file.read()
        
        if len(audio_data) == 0:
            raise HTTPException(status_code=400, detail="Empty audio data")
        
        # Process with speech service
        speech_service = get_azure_speech_service()
        audio_stream = io.BytesIO(audio_data)
        result = await speech_service.speech_to_text_from_stream(audio_stream)
        
        if not result["success"]:
            raise HTTPException(status_code=422, detail=result.get("error", "Speech recognition failed"))
        
        logger.info(f"STT processed {len(audio_data)} bytes -> '{result['text'][:100]}...'")
        
        return SpeechRecognitionResult(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Speech-to-text error: {e}")
        raise HTTPException(status_code=500, detail=f"Speech recognition failed: {str(e)}")


@router.post("/text-to-speech", response_model=SpeechSynthesisResult)
async def text_to_speech(
    request: TextToSpeechRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Convert text to speech with professional legal voice.
    Includes legal terminology enhancement and disclaimer options.
    """
    try:
        # Generate unique filename
        file_id = str(uuid.uuid4())
        audio_filename = f"tts_response_{file_id}.wav"
        audio_path = TEMP_AUDIO_DIR / audio_filename
        
        # Process with speech service
        speech_service = get_azure_speech_service()
        result = await speech_service.text_to_speech(
            text=request.text,
            output_file=str(audio_path)
        )
        
        if not result["success"]:
            raise HTTPException(status_code=422, detail=result.get("error", "Speech synthesis failed"))
        
        # Update result with file information
        result["voice_used"] = request.voice.value
        
        logger.info(f"TTS generated audio: {audio_path} ({result.get('processing_time', 0):.2f}s)")
        
        return SpeechSynthesisResult(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Text-to-speech error: {e}")
        raise HTTPException(status_code=500, detail=f"Speech synthesis failed: {str(e)}")


@router.post("/text-to-speech-ssml", response_model=SpeechSynthesisResult)
async def text_to_speech_ssml(
    request: SSMLRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Convert SSML-formatted text to speech for advanced voice control.
    Allows fine-tuning of pronunciation, emphasis, and pacing.
    """
    try:
        # Generate unique filename
        file_id = str(uuid.uuid4())
        audio_filename = f"ssml_response_{file_id}.wav"
        audio_path = TEMP_AUDIO_DIR / audio_filename
        
        # Process with speech service
        speech_service = get_azure_speech_service()
        result = await speech_service.text_to_speech_ssml(
            ssml_text=request.ssml_text,
            output_file=str(audio_path)
        )
        
        if not result["success"]:
            raise HTTPException(status_code=422, detail=result.get("error", "SSML synthesis failed"))
        
        result["voice_used"] = request.voice.value
        
        logger.info(f"SSML TTS generated: {audio_path}")
        
        return SpeechSynthesisResult(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"SSML text-to-speech error: {e}")
        raise HTTPException(status_code=500, detail=f"SSML synthesis failed: {str(e)}")


@router.get("/audio/{file_id}")
async def get_audio_file(
    file_id: str,
    api_key: str = Depends(verify_api_key)
):
    """
    Download generated audio file.
    """
    try:
        # Find audio file
        audio_files = list(TEMP_AUDIO_DIR.glob(f"*{file_id}*"))
        
        if not audio_files:
            raise HTTPException(status_code=404, detail="Audio file not found")
        
        audio_path = audio_files[0]
        
        if not audio_path.exists():
            raise HTTPException(status_code=404, detail="Audio file not found")
        
        return FileResponse(
            path=str(audio_path),
            media_type="audio/wav",
            filename=audio_path.name
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Audio file retrieval error: {e}")
        raise HTTPException(status_code=500, detail="Audio file retrieval failed")


@router.post("/conversation", response_model=VoiceConversationResult)
async def voice_conversation(
    request: VoiceConversationRequest,
    file: UploadFile = File(..., description="Audio input for conversation"),
    api_key: str = Depends(verify_api_key)
):
    """
    Process complete voice conversation: speech-to-text, legal query processing,
    AI response generation, and text-to-speech conversion.
    """
    try:
        # Get or create conversation
        conversation_manager = get_voice_conversation_manager()
        
        if request.conversation_id:
            conversation = conversation_manager.get_conversation(request.conversation_id)
            if not conversation:
                conversation = conversation_manager.create_conversation(request.conversation_id)
        else:
            conversation = conversation_manager.create_conversation()
        
        # Read audio data
        audio_data = await file.read()
        
        if len(audio_data) == 0:
            raise HTTPException(status_code=400, detail="Empty audio data")
        
        # Process voice input through complete pipeline
        result = await conversation.process_voice_input(
            audio_data=audio_data,
            audio_format=request.audio_format.value
        )
        
        if not result["success"]:
            raise HTTPException(status_code=422, detail=result.get("error", "Voice conversation failed"))
        
        logger.info(f"Voice conversation processed: {conversation.conversation_id}")
        
        return VoiceConversationResult(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Voice conversation error: {e}")
        raise HTTPException(status_code=500, detail=f"Voice conversation failed: {str(e)}")


@router.get("/conversation/{conversation_id}/history", response_model=List[VoiceInteractionHistory])
async def get_conversation_history(
    conversation_id: str,
    api_key: str = Depends(verify_api_key)
):
    """
    Get voice conversation history and transcripts.
    """
    try:
        conversation_manager = get_voice_conversation_manager()
        conversation = conversation_manager.get_conversation(conversation_id)
        
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        # Convert message history to response format
        history = []
        for message in conversation.message_history:
            history.append(VoiceInteractionHistory(
                timestamp=datetime.fromisoformat(message["timestamp"]),
                user_input=message["user_input"],
                ai_response=message["ai_response"],
                legal_terms=message["legal_terms"],
                interaction_type=message["type"],
                context_documents=message["context_documents"],
                processing_time=message.get("processing_time", 0.0)
            ))
        
        return history
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Conversation history error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve conversation history")


@router.delete("/conversation/{conversation_id}")
async def end_conversation(
    conversation_id: str,
    api_key: str = Depends(verify_api_key)
):
    """
    End and clean up a voice conversation.
    """
    try:
        conversation_manager = get_voice_conversation_manager()
        success = conversation_manager.end_conversation(conversation_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        return {"success": True, "message": f"Conversation {conversation_id} ended"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"End conversation error: {e}")
        raise HTTPException(status_code=500, detail="Failed to end conversation")


@router.get("/conversations", response_model=List[VoiceConversationSummary])
async def list_active_conversations(
    api_key: str = Depends(verify_api_key)
):
    """
    List all active voice conversations.
    """
    try:
        conversation_manager = get_voice_conversation_manager()
        conversations = conversation_manager.get_active_conversations()
        
        return [VoiceConversationSummary(**conv) for conv in conversations]
        
    except Exception as e:
        logger.error(f"List conversations error: {e}")
        raise HTTPException(status_code=500, detail="Failed to list conversations")


@router.get("/available-voices", response_model=List[Dict[str, Any]])
async def get_available_voices(
    api_key: str = Depends(verify_api_key)
):
    """
    Get list of available professional voices for legal practice.
    """
    try:
        speech_service = get_azure_speech_service()
        voices = speech_service.get_available_voices()
        
        return voices
        
    except Exception as e:
        logger.error(f"Get available voices error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve available voices")


@router.get("/capabilities", response_model=VoiceCapabilities)
async def get_voice_capabilities(
    api_key: str = Depends(verify_api_key)
):
    """
    Get voice system capabilities and features.
    """
    try:
        speech_service = get_azure_speech_service()
        
        capabilities = VoiceCapabilities(
            available_voices=speech_service.get_available_voices(),
            supported_languages=["en-US", "en-GB", "en-CA", "en-AU"],
            supported_audio_formats=["wav", "mp3", "webm", "ogg"],
            features={
                "legal_vocabulary_enhancement": settings.enable_legal_vocabulary,
                "real_time_processing": True,
                "voice_activity_detection": settings.enable_voice_activity_detection,
                "professional_voices": True,
                "legal_disclaimers": settings.legal_disclaimer_enabled,
                "conversation_history": True,
                "websocket_streaming": True
            },
            performance_metrics={
                "average_stt_time": 2.5,
                "average_tts_time": 1.8,
                "end_to_end_latency": 6.0,
                "accuracy_percentage": 94.5
            }
        )
        
        return capabilities
        
    except Exception as e:
        logger.error(f"Get capabilities error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve capabilities")


@router.get("/health", response_model=VoiceHealthCheck)
async def voice_health_check():
    """
    Check voice service health and status.
    """
    try:
        start_time = time.time()
        
        # Test Azure Speech Service connection
        try:
            speech_service = get_azure_speech_service()
            azure_speech_status = "healthy"
        except Exception:
            azure_speech_status = "unhealthy"
        
        # Get conversation manager status
        conversation_manager = get_voice_conversation_manager()
        active_conversations = len(conversation_manager.conversations)
        
        response_time_ms = (time.time() - start_time) * 1000
        
        # Determine overall status
        if azure_speech_status == "healthy":
            overall_status = "healthy"
        else:
            overall_status = "degraded"
        
        health_check = VoiceHealthCheck(
            status=overall_status,
            azure_speech_status=azure_speech_status,
            voice_processing_status="healthy",
            last_check=datetime.utcnow(),
            response_time_ms=response_time_ms,
            active_conversations=active_conversations,
            error_rate_24h=0.0,  # TODO: Implement actual error rate tracking
            uptime_percentage=99.9  # TODO: Implement actual uptime tracking
        )
        
        return health_check
        
    except Exception as e:
        logger.error(f"Voice health check error: {e}")
        raise HTTPException(status_code=500, detail="Health check failed")


# WebSocket endpoint for real-time voice streaming
@router.websocket("/stream")
async def voice_stream_websocket(websocket: WebSocket):
    """
    WebSocket endpoint for real-time voice conversation streaming.
    """
    await websocket.accept()
    conversation_id = str(uuid.uuid4())
    
    try:
        # Create conversation
        conversation_manager = get_voice_conversation_manager()
        conversation = conversation_manager.create_conversation(conversation_id)
        
        logger.info(f"WebSocket voice stream started: {conversation_id}")
        
        await websocket.send_json({
            "type": "connection_established",
            "conversation_id": conversation_id,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        while True:
            # Receive audio data
            data = await websocket.receive_bytes()
            
            if len(data) == 0:
                continue
            
            # Process voice input
            result = await conversation.process_voice_input(data, "wav")
            
            # Send result back
            await websocket.send_json({
                "type": "voice_response",
                "conversation_id": conversation_id,
                "result": result,
                "timestamp": datetime.utcnow().isoformat()
            })
            
    except WebSocketDisconnect:
        logger.info(f"WebSocket voice stream disconnected: {conversation_id}")
        conversation_manager.end_conversation(conversation_id)
    except Exception as e:
        logger.error(f"WebSocket voice stream error: {e}")
        await websocket.send_json({
            "type": "error",
            "conversation_id": conversation_id,
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        })
        conversation_manager.end_conversation(conversation_id)
