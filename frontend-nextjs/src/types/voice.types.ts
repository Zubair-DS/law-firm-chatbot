export interface VoiceSettings {
  voice: string;
  rate: number;
  pitch: number;
  volume: number;
}

export interface SpeechRecognitionSettings {
  language: string;
  continuous: boolean;
  interimResults: boolean;
  maxAlternatives: number;
}

export interface AudioVisualizationData {
  frequency: number[];
  amplitude: number;
  isActive: boolean;
}

export interface VoiceCapabilities {
  speechRecognitionSupported: boolean;
  speechSynthesisSupported: boolean;
  availableVoices: SpeechSynthesisVoice[];
}

export interface RecordingState {
  isRecording: boolean;
  duration: number;
  amplitude: number;
  error?: string;
}
