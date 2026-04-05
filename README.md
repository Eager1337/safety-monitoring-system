# AI-Powered Safety Monitoring System

Real-time safety monitoring using pose detection, audio analysis, and risk scoring.

## Features

- **Pose & Movement Tracking**: Detect falls, erratic motion, face covering using MediaPipe
- **Audio Danger Detection**: Identify high volume spikes and distress keywords
- **Risk Scoring**: Combine motion + audio signals into actionable risk scores
- **Live Dashboard**: Real-time visualization with pose overlay and risk indicators
- **Event Logging**: Timestamped event tracking for analysis

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React)                      │
│                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ Video Feed   │  │ Risk Meter   │  │   Alerts     │  │
│  │ (Canvas)     │  │   (0-100)    │  │   (Events)   │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────┘
           │                    │
      WebSocket           HTTP REST
           │                    │
┌─────────────────────────────────────────────────────────┐
│                  Backend (FastAPI)                      │
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │        Risk Analyzer (Rule-Based)                │  │
│  │  - Combines pose + audio scores                  │  │
│  │  - Generates alerts                              │  │
│  └──────────────────────────────────────────────────┘  │
│         │                                │              │
│         v                                v              │
│  ┌──────────────────────┐    ┌──────────────────────┐  │
│  │  Pose Detector       │    │  Audio Classifier    │  │
│  │  (MediaPipe)         │    │  (TensorFlow Lite)   │  │
│  │                      │    │                      │  │
│  │ • Falls              │    │ • Volume Detection   │  │
│  │ • Erratic Motion     │    │ • Keyword Spotting   │  │
│  │ ��� Face Covering      │    │ • Sound Events       │  │
│  └──────────────────────┘    └──────────────────────┘  │
│         │                                │              │
│         v                                v              │
│  ┌──────────────────────┐    ┌──────────────────────┐  │
│  │   Webcam Stream      │    │   Microphone Stream  │  │
│  └──────────────────────┘    └──────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## Installation

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Frontend Setup

```bash
cd frontend
npm install
```

## Usage

### Start Backend

```bash
cd backend
python app.py
```

Backend runs on: `http://localhost:8000`

### Start Frontend

```bash
cd frontend
npm run dev
```

Frontend runs on: `http://localhost:3000`

## API Endpoints

### WebSocket
- `ws://localhost:8000/ws/monitoring` - Real-time alert stream

### REST API
- `POST /api/process-frame` - Process video frame for pose detection
- `POST /api/process-audio` - Process audio for danger detection
- `POST /api/calculate-risk` - Calculate risk score from combined data
- `GET /api/events` - Retrieve logged events
- `GET /health` - Health check

## Risk Scoring Formula

```
Combined Risk Score = 0.6 × Pose Score + 0.4 × Audio Score

Pose Score Components:
  - Fall Detection: +0.7
  - Erratic Motion: +0.3
  - Face Covering: +0.2
  - Movement Speed: +variable

Audio Score Components:
  - High Volume (>75dB): +0.4
  - Distress Keywords: +0.3 per keyword (max 0.6)

Risk Levels:
  - SAFE: < 0.3
  - LOW: 0.3 - 0.6
  - MEDIUM: 0.6 - 0.8
  - HIGH: 0.8 - 0.95
  - CRITICAL: ≥ 0.95
```

## Configuration

Edit `.env` file to customize:

```env
POSE_MODEL_COMPLEXITY=1          # 0-2, higher = slower but more accurate
POSE_CONFIDENCE_THRESHOLD=0.5    # Detection confidence (0-1)
AUDIO_VOLUME_THRESHOLD=80        # dB threshold for high volume
RISK_THRESHOLD_CRITICAL=0.95     # Threshold for critical alert
```

## Performance Tips

1. **Reduce Frame Rate**: Process every Nth frame instead of every frame
2. **Lower Resolution**: Use 640×480 instead of full resolution
3. **Batch Processing**: Process frames in parallel threads
4. **Model Optimization**: Use MediaPipe Lite models for mobile-class hardware

## Future Enhancements

- [ ] Cloud-based alert notifications (SMS/Email)
- [ ] Multi-person tracking
- [ ] Custom distress keyword training
- [ ] Emotion detection (facial expressions)
- [ ] Integration with emergency services
- [ ] Mobile app (React Native)
- [ ] GPU acceleration support
- [ ] Privacy-preserving edge deployment

## Troubleshooting

### Camera/Microphone Not Detected
- Check browser permissions
- Verify device is not in use by another application
- Check CORS settings in FastAPI

### High CPU Usage
- Reduce pose model complexity
- Lower video resolution
- Increase frame processing interval

### WebSocket Connection Fails
- Verify backend is running on port 8000
- Check firewall settings
- Review browser console for CORS errors

## License

MIT License

## Contributing

Contributions welcome! Please submit issues and pull requests.