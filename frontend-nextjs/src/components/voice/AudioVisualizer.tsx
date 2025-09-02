'use client';

import { useEffect, useRef, useState } from 'react';

interface AudioVisualizerProps {
  isRecording: boolean;
  isActive: boolean;
  size?: number;
  className?: string;
}

export function AudioVisualizer({ 
  isRecording, 
  isActive, 
  size = 64, 
  className = '' 
}: AudioVisualizerProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animationIdRef = useRef<number | null>(null);
  const [audioContext, setAudioContext] = useState<AudioContext | null>(null);
  const [analyser, setAnalyser] = useState<AnalyserNode | null>(null);
  const [stream, setStream] = useState<MediaStream | null>(null);

  useEffect(() => {
    if (isRecording && isActive) {
      startVisualization();
    } else {
      stopVisualization();
    }

    return () => {
      stopVisualization();
    };
  }, [isRecording, isActive]);

  const startVisualization = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const audioContext = new (window.AudioContext || (window as any).webkitAudioContext)();
      const analyser = audioContext.createAnalyser();
      const source = audioContext.createMediaStreamSource(stream);
      
      analyser.fftSize = 256;
      source.connect(analyser);
      
      setStream(stream);
      setAudioContext(audioContext);
      setAnalyser(analyser);
      
      drawVisualization(analyser);
    } catch (error) {
      console.error('Error starting audio visualization:', error);
    }
  };

  const stopVisualization = () => {
    if (animationIdRef.current) {
      cancelAnimationFrame(animationIdRef.current);
    }
    
    if (stream) {
      stream.getTracks().forEach(track => track.stop());
      setStream(null);
    }
    
    if (audioContext) {
      audioContext.close();
      setAudioContext(null);
    }
    
    setAnalyser(null);
    
    // Clear canvas
    const canvas = canvasRef.current;
    if (canvas) {
      const ctx = canvas.getContext('2d');
      if (ctx) {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
      }
    }
  };

  const drawVisualization = (analyser: AnalyserNode) => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const bufferLength = analyser.frequencyBinCount;
    const dataArray = new Uint8Array(bufferLength);

    const draw = () => {
      animationIdRef.current = requestAnimationFrame(draw);
      
      analyser.getByteFrequencyData(dataArray);
      
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      
      const centerX = canvas.width / 2;
      const centerY = canvas.height / 2;
      const radius = Math.min(centerX, centerY) - 10;
      
      // Draw outer circle
      ctx.strokeStyle = '#1e40af';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(centerX, centerY, radius, 0, 2 * Math.PI);
      ctx.stroke();
      
      // Draw frequency bars
      const barCount = 12;
      const angleStep = (2 * Math.PI) / barCount;
      
      for (let i = 0; i < barCount; i++) {
        const angle = i * angleStep - Math.PI / 2;
        const frequency = Math.floor((i / barCount) * bufferLength);
        const amplitude = dataArray[frequency] / 255;
        
        const barHeight = amplitude * 20;
        const startRadius = radius - 15;
        const endRadius = startRadius - barHeight;
        
        const startX = centerX + Math.cos(angle) * startRadius;
        const startY = centerY + Math.sin(angle) * startRadius;
        const endX = centerX + Math.cos(angle) * endRadius;
        const endY = centerY + Math.sin(angle) * endRadius;
        
        ctx.strokeStyle = `rgba(30, 64, 175, ${0.3 + amplitude * 0.7})`;
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(startX, startY);
        ctx.lineTo(endX, endY);
        ctx.stroke();
      }
      
      // Draw center pulse
      const avgAmplitude = dataArray.reduce((sum, value) => sum + value, 0) / bufferLength;
      const pulseRadius = 8 + (avgAmplitude / 255) * 8;
      
      ctx.fillStyle = `rgba(30, 64, 175, ${0.5 + (avgAmplitude / 255) * 0.5})`;
      ctx.beginPath();
      ctx.arc(centerX, centerY, pulseRadius, 0, 2 * Math.PI);
      ctx.fill();
    };

    draw();
  };

  const renderStaticVisualizer = () => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    const centerX = canvas.width / 2;
    const centerY = canvas.height / 2;
    const radius = Math.min(centerX, centerY) - 10;
    
    // Draw outer circle
    ctx.strokeStyle = isActive ? '#1e40af' : '#9ca3af';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(centerX, centerY, radius, 0, 2 * Math.PI);
    ctx.stroke();
    
    // Draw static bars
    const barCount = 12;
    const angleStep = (2 * Math.PI) / barCount;
    
    for (let i = 0; i < barCount; i++) {
      const angle = i * angleStep - Math.PI / 2;
      const barHeight = 5;
      const startRadius = radius - 15;
      const endRadius = startRadius - barHeight;
      
      const startX = centerX + Math.cos(angle) * startRadius;
      const startY = centerY + Math.sin(angle) * startRadius;
      const endX = centerX + Math.cos(angle) * endRadius;
      const endY = centerY + Math.sin(angle) * endRadius;
      
      ctx.strokeStyle = isActive ? 'rgba(30, 64, 175, 0.3)' : 'rgba(156, 163, 175, 0.3)';
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(startX, startY);
      ctx.lineTo(endX, endY);
      ctx.stroke();
    }
    
    // Draw center dot
    ctx.fillStyle = isActive ? '#1e40af' : '#9ca3af';
    ctx.beginPath();
    ctx.arc(centerX, centerY, 6, 0, 2 * Math.PI);
    ctx.fill();
  };

  useEffect(() => {
    if (!isRecording || !isActive) {
      renderStaticVisualizer();
    }
  }, [isRecording, isActive]);

  return (
    <canvas
      ref={canvasRef}
      width={size}
      height={size}
      className={`${className}`}
      style={{ width: size, height: size }}
    />
  );
}
