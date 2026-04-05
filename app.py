from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import cv2
import numpy as np
import asyncio
import json
from datetime import datetime
from models.pose_detector import PoseDetector
from models.audio_classifier import AudioClassifier
from models.risk_analyzer import RiskAnalyzer
from utils.event_logger import EventLogger

app = FastAPI()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize models
pose_detector = PoseDetector()
audio_classifier = AudioClassifier()
risk_analyzer = RiskAnalyzer()
event_logger = EventLogger()

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    async def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def broadcast(self, data: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(data)
            except:
                pass

manager = ConnectionManager()

@app.websocket("/ws/monitoring")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Process incoming data if needed
            await asyncio.sleep(0.001)
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.post("/api/process-frame")
async def process_frame(frame_data: dict):
    """Process video frame for pose detection"""
    try:
        # Decode frame
        frame = cv2.imdecode(
            np.frombuffer(bytes(frame_data['frame']), np.uint8),
            cv2.IMREAD_COLOR
        )
        
        # Detect pose
        landmarks, confidence = pose_detector.detect(frame)
        
        # Extract movement patterns
        movement_data = pose_detector.analyze_movement(landmarks)
        
        return {
            "status": "success",
            "landmarks": landmarks,
            "confidence": confidence,
            "movement": movement_data
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/process-audio")
async def process_audio(audio_data: dict):
    """Process audio for danger detection"""
    try:
        audio_bytes = bytes(audio_data['audio'])
        
        # Classify audio
        detected_keywords, volume_level = audio_classifier.analyze(audio_bytes)
        
        return {
            "status": "success",
            "keywords": detected_keywords,
            "volume_level": volume_level
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/calculate-risk")
async def calculate_risk(data: dict):
    """Calculate risk score from pose and audio data"""
    try:
        risk_score, risk_level, factors = risk_analyzer.calculate(
            pose_data=data.get('pose'),
            audio_data=data.get('audio')
        )
        
        event = {
            "timestamp": datetime.now().isoformat(),
            "risk_score": risk_score,
            "risk_level": risk_level,
            "factors": factors
        }
        
        # Log high-risk events
        if risk_level in ["HIGH", "CRITICAL"]:
            event_logger.log_alert(event)
            await manager.broadcast({
                "type": "alert",
                "data": event
            })
        
        return {
            "status": "success",
            "risk_score": risk_score,
            "risk_level": risk_level,
            "factors": factors
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/events")
async def get_events(limit: int = 100):
    """Retrieve logged events"""
    events = event_logger.get_recent_events(limit)
    return {"events": events}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)