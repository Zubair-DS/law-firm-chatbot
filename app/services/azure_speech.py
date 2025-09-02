"""
Azure Speech Services integration for the law firm chatbot.
Provides Speech-to-Text and Text-to-Speech capabilities optimized for legal practice.
"""

import asyncio
import io
import logging
import time
from typing import Optional, Dict, Any, List
from pathlib import Path

try:
    import azure.cognitiveservices.speech as speechsdk
except ImportError:
    speechsdk = None

from app.core.config import settings

logger = logging.getLogger(__name__)


class AzureSpeechService:
    """Azure Speech Services integration for legal voice processing."""
    
    def __init__(self):
        """Initialize Azure Speech Service."""
        if not speechsdk:
            raise ImportError(
                "Azure Speech SDK not installed. "
                "Install with: pip install azure-cognitiveservices-speech"
            )
        
        self.speech_key = settings.azure_speech_key
        self.region = settings.azure_speech_region
        self.language = settings.speech_recognition_language
        self.voice_name = settings.speech_synthesis_voice
        
        # Initialize speech config
        self.speech_config = speechsdk.SpeechConfig(
            subscription=self.speech_key, 
            region=self.region
        )
        
        # Configure for legal terminology
        self._configure_legal_speech()
        
        logger.info(
            f"Initialized Azure Speech service - Region: {self.region}, "
            f"Language: {self.language}, Voice: {self.voice_name}"
        )
    
    def _configure_legal_speech(self):
        """Configure speech services for legal terminology."""
        # Set recognition language
        self.speech_config.speech_recognition_language = self.language
        
        # Set synthesis voice for professional tone
        self.speech_config.speech_synthesis_voice_name = self.voice_name
        
        # Configure output format for high quality
        self.speech_config.set_speech_synthesis_output_format(
            speechsdk.SpeechSynthesisOutputFormat.Audio16Khz32KBitRateMonoMp3
        )
        
        # Enable automatic language detection if needed
        if settings.enable_voice_activity_detection:
            self.speech_config.set_property(
                speechsdk.PropertyId.Speech_SegmentationSilenceTimeoutMs, "2000"
            )
    
    async def speech_to_text_from_file(self, audio_file_path: str) -> Dict[str, Any]:
        """
        Convert speech to text from an audio file.
        Optimized for legal terminology recognition.
        """
        try:
            # Configure audio input
            audio_input = speechsdk.AudioConfig(filename=audio_file_path)
            
            # Create speech recognizer
            speech_recognizer = speechsdk.SpeechRecognizer(
                speech_config=self.speech_config, 
                audio_config=audio_input
            )
            
            # Add legal terminology enhancement
            if settings.enable_legal_vocabulary:
                await self._enhance_legal_vocabulary(speech_recognizer)
            
            # Perform recognition
            start_time = time.time()
            result = speech_recognizer.recognize_once()
            end_time = time.time()
            
            return self._process_speech_result(result, end_time - start_time)
            
        except Exception as e:
            logger.error(f"Speech-to-text error: {e}")
            return {
                "success": False,
                "error": str(e),
                "text": "",
                "confidence": 0.0,
                "processing_time": 0.0
            }
    
    async def speech_to_text_from_stream(self, audio_stream: io.BytesIO) -> Dict[str, Any]:
        """
        Convert speech to text from an audio stream.
        Used for real-time voice processing.
        """
        try:
            # Create push audio input stream
            push_stream = speechsdk.audio.PushAudioInputStream()
            audio_config = speechsdk.audio.AudioConfig(stream=push_stream)
            
            # Create speech recognizer
            speech_recognizer = speechsdk.SpeechRecognizer(
                speech_config=self.speech_config,
                audio_config=audio_config
            )
            
            # Add legal terminology enhancement
            if settings.enable_legal_vocabulary:
                await self._enhance_legal_vocabulary(speech_recognizer)
            
            # Write audio data to stream
            audio_data = audio_stream.read()
            push_stream.write(audio_data)
            push_stream.close()
            
            # Perform recognition
            start_time = time.time()
            result = speech_recognizer.recognize_once()
            end_time = time.time()
            
            return self._process_speech_result(result, end_time - start_time)
            
        except Exception as e:
            logger.error(f"Speech-to-text stream error: {e}")
            return {
                "success": False,
                "error": str(e),
                "text": "",
                "confidence": 0.0,
                "processing_time": 0.0
            }
    
    async def text_to_speech(self, text: str, output_file: Optional[str] = None) -> Dict[str, Any]:
        """
        Convert text to speech with professional legal voice.
        """
        try:
            # Enhance text for legal pronunciation
            enhanced_text = await self._enhance_legal_text(text)
            
            # Configure audio output
            if output_file:
                audio_config = speechsdk.audio.AudioOutputConfig(filename=output_file)
            else:
                audio_config = speechsdk.audio.AudioOutputConfig(use_default_speaker=True)
            
            # Create speech synthesizer
            speech_synthesizer = speechsdk.SpeechSynthesizer(
                speech_config=self.speech_config,
                audio_config=audio_config
            )
            
            # Perform synthesis
            start_time = time.time()
            result = speech_synthesizer.speak_text_async(enhanced_text).get()
            end_time = time.time()
            
            return self._process_synthesis_result(result, end_time - start_time, output_file)
            
        except Exception as e:
            logger.error(f"Text-to-speech error: {e}")
            return {
                "success": False,
                "error": str(e),
                "audio_file": None,
                "processing_time": 0.0
            }
    
    async def text_to_speech_ssml(self, ssml_text: str, output_file: Optional[str] = None) -> Dict[str, Any]:
        """
        Convert SSML-formatted text to speech for advanced voice control.
        """
        try:
            # Configure audio output
            if output_file:
                audio_config = speechsdk.audio.AudioOutputConfig(filename=output_file)
            else:
                audio_config = speechsdk.audio.AudioOutputConfig(use_default_speaker=True)
            
            # Create speech synthesizer
            speech_synthesizer = speechsdk.SpeechSynthesizer(
                speech_config=self.speech_config,
                audio_config=audio_config
            )
            
            # Perform SSML synthesis
            start_time = time.time()
            result = speech_synthesizer.speak_ssml_async(ssml_text).get()
            end_time = time.time()
            
            return self._process_synthesis_result(result, end_time - start_time, output_file)
            
        except Exception as e:
            logger.error(f"SSML text-to-speech error: {e}")
            return {
                "success": False,
                "error": str(e),
                "audio_file": None,
                "processing_time": 0.0
            }
    
    def _process_speech_result(self, result: speechsdk.SpeechRecognitionResult, processing_time: float) -> Dict[str, Any]:
        """Process speech recognition result."""
        if result.reason == speechsdk.ResultReason.RecognizedSpeech:
            # Extract confidence score if available
            confidence = 1.0  # Default confidence
            if hasattr(result, 'properties') and result.properties:
                confidence_str = result.properties.get(speechsdk.PropertyId.SpeechServiceResponse_JsonResult)
                if confidence_str:
                    try:
                        import json
                        json_result = json.loads(confidence_str)
                        if 'NBest' in json_result and json_result['NBest']:
                            confidence = json_result['NBest'][0].get('Confidence', 1.0)
                    except:
                        pass
            
            return {
                "success": True,
                "text": result.text,
                "confidence": confidence,
                "processing_time": processing_time,
                "legal_terms_detected": self._detect_legal_terms(result.text)
            }
        
        elif result.reason == speechsdk.ResultReason.NoMatch:
            return {
                "success": False,
                "error": "No speech could be recognized",
                "text": "",
                "confidence": 0.0,
                "processing_time": processing_time
            }
        
        elif result.reason == speechsdk.ResultReason.Canceled:
            cancellation_details = result.cancellation_details
            error_msg = f"Speech recognition canceled: {cancellation_details.reason}"
            if cancellation_details.error_details:
                error_msg += f" - {cancellation_details.error_details}"
            
            return {
                "success": False,
                "error": error_msg,
                "text": "",
                "confidence": 0.0,
                "processing_time": processing_time
            }
        
        return {
            "success": False,
            "error": "Unknown speech recognition result",
            "text": "",
            "confidence": 0.0,
            "processing_time": processing_time
        }
    
    def _process_synthesis_result(self, result: speechsdk.SpeechSynthesisResult, processing_time: float, output_file: Optional[str]) -> Dict[str, Any]:
        """Process speech synthesis result."""
        if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
            return {
                "success": True,
                "audio_file": output_file,
                "audio_data": result.audio_data if not output_file else None,
                "processing_time": processing_time,
                "audio_duration": len(result.audio_data) / 32000  # Approximate duration
            }
        
        elif result.reason == speechsdk.ResultReason.Canceled:
            cancellation_details = result.cancellation_details
            error_msg = f"Speech synthesis canceled: {cancellation_details.reason}"
            if cancellation_details.error_details:
                error_msg += f" - {cancellation_details.error_details}"
            
            return {
                "success": False,
                "error": error_msg,
                "audio_file": None,
                "processing_time": processing_time
            }
        
        return {
            "success": False,
            "error": "Unknown speech synthesis result",
            "audio_file": None,
            "processing_time": processing_time
        }
    
    async def _enhance_legal_vocabulary(self, recognizer: speechsdk.SpeechRecognizer):
        """Add legal terminology to speech recognition."""
        if not settings.enable_legal_vocabulary:
            return
        
        # Add common legal terms for better recognition
        legal_terms = [
            "plaintiff", "defendant", "appellant", "appellee", "petitioner", "respondent",
            "habeas corpus", "amicus curiae", "pro bono", "voir dire", "subpoena",
            "deposition", "affidavit", "injunction", "tort", "liability", "negligence",
            "breach of contract", "due process", "constitutional", "statute of limitations",
            "jurisdiction", "venue", "discovery", "motion", "ruling", "verdict"
        ]
        
        # Create phrase list for better recognition
        phrase_list_grammar = speechsdk.PhraseListGrammar.from_recognizer(recognizer)
        for term in legal_terms:
            phrase_list_grammar.addPhrase(term)
    
    async def _enhance_legal_text(self, text: str) -> str:
        """Enhance text for better legal pronunciation."""
        if not settings.professional_voice_mode:
            return text
        
        # Add legal disclaimer if enabled
        if settings.legal_disclaimer_enabled and not self._has_disclaimer(text):
            disclaimer = "Please note that this information is for educational purposes only and does not constitute legal advice. "
            text = disclaimer + text
        
        # Enhance citation pronunciation
        if settings.citation_pronunciation_enhanced:
            text = self._enhance_citations(text)
        
        return text
    
    def _has_disclaimer(self, text: str) -> bool:
        """Check if text already contains a legal disclaimer."""
        disclaimer_keywords = ["legal advice", "educational purposes", "consult an attorney"]
        return any(keyword in text.lower() for keyword in disclaimer_keywords)
    
    def _enhance_citations(self, text: str) -> str:
        """Enhance legal citations for better pronunciation."""
        import re
        
        # Example: "Smith v. Jones" -> "Smith versus Jones"
        text = re.sub(r'\bv\.\s+', 'versus ', text)
        
        # Example: "42 U.S.C. § 1983" -> "42 U.S.C. section 1983"
        text = re.sub(r'§\s*(\d+)', r'section \1', text)
        
        return text
    
    def _detect_legal_terms(self, text: str) -> List[str]:
        """Detect legal terms in recognized text."""
        legal_terms = [
            "plaintiff", "defendant", "court", "judge", "jury", "attorney",
            "contract", "tort", "liability", "negligence", "statute", "law",
            "legal", "motion", "hearing", "trial", "evidence", "witness"
        ]
        
        detected = []
        text_lower = text.lower()
        for term in legal_terms:
            if term in text_lower:
                detected.append(term)
        
        return detected
    
    def get_available_voices(self) -> List[Dict[str, str]]:
        """Get available professional voices for legal practice."""
        return [
            {
                "name": "en-US-JennyNeural",
                "gender": "Female",
                "style": "Professional, Clear",
                "recommended": True,
                "description": "Professional female voice, ideal for legal presentations"
            },
            {
                "name": "en-US-GuyNeural",
                "gender": "Male",
                "style": "Professional, Authoritative",
                "recommended": True,
                "description": "Professional male voice, suitable for formal legal content"
            },
            {
                "name": "en-US-SaraNeural",
                "gender": "Female",
                "style": "Professional, Warm",
                "recommended": False,
                "description": "Professional female voice with approachable tone"
            },
            {
                "name": "en-US-DavisNeural",
                "gender": "Male",
                "style": "Professional, Confident",
                "recommended": False,
                "description": "Professional male voice with confident delivery"
            }
        ]


# Global instance
azure_speech_service = None


def get_azure_speech_service() -> AzureSpeechService:
    """Get or create Azure Speech Service instance."""
    global azure_speech_service
    if azure_speech_service is None:
        azure_speech_service = AzureSpeechService()
    return azure_speech_service
