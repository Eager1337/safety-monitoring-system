import React, { useRef, useEffect, useState } from 'react';

interface VideoFeedProps {
  isMonitoring: boolean;
  onStart: () => void;
  onStop: () => void;
}

export default function VideoFeed({ isMonitoring, onStart, onStop }: VideoFeedProps) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [permissionGranted, setPermissionGranted] = useState(false);

  useEffect(() => {
    if (isMonitoring) {
      startCamera();
    }
  }, [isMonitoring]);

  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: { ideal: 1280 }, height: { ideal: 720 } },
        audio: true
      });

      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        setPermissionGranted(true);
        processFrames();
      }
    } catch (error) {
      console.error('Error accessing camera:', error);
    }
  };

  const processFrames = async () => {
    if (!videoRef.current || !canvasRef.current) return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const processFrame = async () => {
      if (videoRef.current && isMonitoring) {
        // Draw video frame to canvas
        ctx.drawImage(videoRef.current, 0, 0, canvas.width, canvas.height);

        // Convert canvas to blob
        canvas.toBlob(async (blob) => {
          if (blob) {
            const formData = new FormData();
            formData.append('frame', blob);

            try {
              const response = await fetch('http://localhost:8000/api/process-frame', {
                method: 'POST',
                body: formData
              });

              const data = await response.json();
              if (data.status === 'success') {
                // Draw landmarks on canvas
                drawLandmarks(data.landmarks);
              }
            } catch (error) {
              console.error('Error processing frame:', error);
            }
          }
        });

        requestAnimationFrame(processFrame);
      }
    };

    processFrame();
  };

  const drawLandmarks = (landmarks: any[]) => {
    if (!canvasRef.current) return;
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    landmarks.forEach((lm: any, i: number) => {
      const x = lm.x * canvas.width;
      const y = lm.y * canvas.height;

      ctx.fillStyle = '#00FF00';
      ctx.beginPath();
      ctx.arc(x, y, 5, 0, 2 * Math.PI);
      ctx.fill();
    });
  };

  return (
    <div className="bg-gray-800 rounded-lg overflow-hidden border border-gray-700">
      <div className="relative">
        <video
          ref={videoRef}
          autoPlay
          playsInline
          className="w-full hidden"
          onLoadedMetadata={(e) => {
            if (canvasRef.current) {
              canvasRef.current.width = e.currentTarget.videoWidth;
              canvasRef.current.height = e.currentTarget.videoHeight;
            }
          }}
        />
        <canvas
          ref={canvasRef}
          className="w-full bg-gray-900"
        />
      </div>

      <div className="p-4 flex gap-2">
        <button
          onClick={onStart}
          disabled={isMonitoring}
          className="flex-1 bg-green-600 hover:bg-green-700 disabled:bg-gray-600 px-4 py-2 rounded font-semibold"
        >
          Start Monitoring
        </button>
        <button
          onClick={onStop}
          disabled={!isMonitoring}
          className="flex-1 bg-red-600 hover:bg-red-700 disabled:bg-gray-600 px-4 py-2 rounded font-semibold"
        >
          Stop Monitoring
        </button>
      </div>
    </div>
  );
}