'use client';

import { useState, useEffect } from 'react';
import { VoiceRecorder } from './VoiceRecorder';
import { AudioPlayer } from './AudioPlayer';

interface VoiceControlsProps {
  onVoiceMessage: (transcript: string) => void;
  disabled?: boolean;
}

export function VoiceControls({ onVoiceMessage, disabled = false }: VoiceControlsProps) {
  const [isSupported, setIsSupported] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [lastAudioUrl, setLastAudioUrl] = useState<string | null>(null);

  useEffect(() => {
    // Check if speech recognition is supported
    const checkSupport = () => {
      const hasWebSpeech = 'webkitSpeechRecognition' in window || 'SpeechRecognition' in window;
      const hasMediaDevices = !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia);
      setIsSupported(Boolean(hasWebSpeech && hasMediaDevices));
    };

    checkSupport();
  }, []);

  const handleVoiceStart = () => {
    setIsRecording(true);
  };

  const handleVoiceStop = () => {
    setIsRecording(false);
  };

  const handleVoiceResult = (transcript: string) => {
    if (transcript.trim()) {
      onVoiceMessage(transcript);
    }
  };

  const handleVoiceError = (error: string) => {
    console.error('Voice error:', error);
    setIsRecording(false);
  };

  const handleAudioResponse = (audioUrl: string) => {
    setLastAudioUrl(audioUrl);
  };

  if (!isSupported) {
    return (
      <div className="flex items-center space-x-2 px-3 py-2 bg-gray-100 rounded-lg">
        <svg
          className="w-4 h-4 text-gray-400"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z"
          />
        </svg>
        <span className="legal-caption-sm text-gray-500">
          Voice not supported
        </span>
      </div>
    );
  }

  return (
    <div className="flex items-center space-x-3">
      <VoiceRecorder
        onStart={handleVoiceStart}
        onStop={handleVoiceStop}
        onResult={handleVoiceResult}
        onError={handleVoiceError}
        disabled={disabled}
        isRecording={isRecording}
      />
      
      {lastAudioUrl && (
        <AudioPlayer
          audioUrl={lastAudioUrl}
          onEnd={() => setLastAudioUrl(null)}
        />
      )}
    </div>
  );
}
