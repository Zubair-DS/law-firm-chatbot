'use client';

import { useState, useEffect, useRef } from 'react';

interface VoiceRecorderProps {
  onStart: () => void;
  onStop: () => void;
  onResult: (transcript: string) => void;
  onError: (error: string) => void;
  disabled?: boolean;
  isRecording?: boolean;
}

export function VoiceRecorder({
  onStart,
  onStop,
  onResult,
  onError,
  disabled = false,
  isRecording = false,
}: VoiceRecorderProps) {
  const [transcript, setTranscript] = useState('');
  const [interimTranscript, setInterimTranscript] = useState('');
  const recognitionRef = useRef<any>(null);

  useEffect(() => {
    // Initialize speech recognition
    if (typeof window !== 'undefined') {
      const SpeechRecognition = 
        (window as any).SpeechRecognition || 
        (window as any).webkitSpeechRecognition;
      
      if (SpeechRecognition) {
        recognitionRef.current = new SpeechRecognition();
        
        const recognition = recognitionRef.current;
        recognition.continuous = true;
        recognition.interimResults = true;
        recognition.lang = 'en-US';
        recognition.maxAlternatives = 1;

        recognition.onstart = () => {
          onStart();
        };

        recognition.onresult = (event: any) => {
          let interimTranscript = '';
          let finalTranscript = '';

          for (let i = event.resultIndex; i < event.results.length; i++) {
            const transcript = event.results[i][0].transcript;
            if (event.results[i].isFinal) {
              finalTranscript += transcript;
            } else {
              interimTranscript += transcript;
            }
          }

          setTranscript(finalTranscript);
          setInterimTranscript(interimTranscript);
        };

        recognition.onend = () => {
          onStop();
          if (transcript.trim()) {
            onResult(transcript);
            setTranscript('');
            setInterimTranscript('');
          }
        };

        recognition.onerror = (event: any) => {
          onError(event.error);
        };
      }
    }

    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
    };
  }, [onStart, onStop, onResult, onError, transcript]);

  const handleToggleRecording = () => {
    if (!recognitionRef.current || disabled) return;

    if (isRecording) {
      recognitionRef.current.stop();
    } else {
      setTranscript('');
      setInterimTranscript('');
      recognitionRef.current.start();
    }
  };

  const currentText = interimTranscript || transcript;

  return (
    <div className="flex flex-col items-center space-y-2">
      <button
        onClick={handleToggleRecording}
        disabled={disabled || !recognitionRef.current}
        className={`voice-button-mobile focus-visible ${
          isRecording 
            ? 'recording-pulse bg-red-500 hover:bg-red-600' 
            : 'bg-legal-primary hover:bg-legal-primary-dark'
        } ${disabled ? 'opacity-50 cursor-not-allowed' : ''}`}
        title={isRecording ? 'Stop recording' : 'Start recording'}
      >
        {isRecording ? (
          <svg
            className="w-6 h-6"
            fill="currentColor"
            viewBox="0 0 24 24"
          >
            <rect x="6" y="6" width="12" height="12" rx="2" />
          </svg>
        ) : (
          <svg
            className="w-6 h-6"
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
        )}
      </button>

      {currentText && (
        <div className="max-w-xs p-2 bg-gray-100 rounded-lg">
          <p className="legal-caption-sm text-center">
            {currentText}
          </p>
        </div>
      )}

      {isRecording && (
        <div className="flex items-center space-x-1">
          <div className="w-2 h-2 bg-red-500 rounded-full animate-pulse"></div>
          <span className="legal-caption-sm text-red-600">
            Recording...
          </span>
        </div>
      )}
    </div>
  );
}
