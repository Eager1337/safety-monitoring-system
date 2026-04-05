import os
from dotenv import load_dotenv

load_dotenv()

# Model Configuration
POSE_MODEL_COMPLEXITY = int(os.getenv("POSE_MODEL_COMPLEXITY", "1"))
POSE_CONFIDENCE_THRESHOLD = float(os.getenv("POSE_CONFIDENCE_THRESHOLD", "0.5"))

# Audio Configuration
AUDIO_SAMPLE_RATE = int(os.getenv("AUDIO_SAMPLE_RATE", "16000"))
AUDIO_VOLUME_THRESHOLD = float(os.getenv("AUDIO_VOLUME_THRESHOLD", "80"))

# Risk Configuration
RISK_THRESHOLD_LOW = float(os.getenv("RISK_THRESHOLD_LOW", "0.3"))
RISK_THRESHOLD_MEDIUM = float(os.getenv("RISK_THRESHOLD_MEDIUM", "0.6"))
RISK_THRESHOLD_HIGH = float(os.getenv("RISK_THRESHOLD_HIGH", "0.8"))
RISK_THRESHOLD_CRITICAL = float(os.getenv("RISK_THRESHOLD_CRITICAL", "0.95"))

# API Configuration
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))

# Logging
LOG_DIR = os.getenv("LOG_DIR", "logs")