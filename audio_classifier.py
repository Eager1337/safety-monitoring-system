import numpy as np
import librosa
import tensorflow as tf
from scipy import signal

class AudioClassifier:
    def __init__(self):
        self.sample_rate = 16000
        self.distress_keywords = [
            "help", "stop", "no", "alert", "emergency",
            "danger", "assault", "attack", "fire"
        ]
        # Load TensorFlow Lite model for keyword spotting
        try:
            self.interpreter = tf.lite.Interpreter(
                model_path="models/audio_model.tflite"
            )
            self.interpreter.allocate_tensors()
        except:
            self.interpreter = None
        
        self.volume_threshold = 80  # dB
        self.keyword_confidence_threshold = 0.5
    
    def analyze(self, audio_bytes):
        """Analyze audio for danger signals"""
        try:
            # Convert bytes to numpy array
            audio_data = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32)
            
            # Normalize audio
            audio_data = audio_data / np.max(np.abs(audio_data))
            
            # Extract features
            volume_level = self._detect_volume(audio_data)
            
            # Keyword detection
            detected_keywords = []
            if self.interpreter:
                detected_keywords = self._keyword_spotting(audio_data)
            
            return detected_keywords, volume_level
        except Exception as e:
            print(f"Audio analysis error: {e}")
            return [], 0.0
    
    def _detect_volume(self, audio_data):
        """Detect audio volume level (0-100)"""
        # Calculate RMS energy
        rms = np.sqrt(np.mean(audio_data**2))
        
        # Convert to dB scale
        db = 20 * np.log10(rms + 1e-10)
        
        # Normalize to 0-100 scale
        volume_level = min(100, max(0, (db + 40) / 0.4))
        
        return float(volume_level)
    
    def _keyword_spotting(self, audio_data):
        """Detect distress keywords using TensorFlow Lite"""
        detected = []
        
        try:
            # Resample if necessary
            if len(audio_data) < self.sample_rate:
                audio_data = np.pad(audio_data, (0, self.sample_rate - len(audio_data)))
            else:
                audio_data = audio_data[:self.sample_rate]
            
            # Extract MFCC features
            mfcc = librosa.feature.mfcc(
                y=audio_data,
                sr=self.sample_rate,
                n_mfcc=13
            )
            
            # Prepare input
            input_details = self.interpreter.get_input_details()
            self.interpreter.set_tensor(
                input_details[0]['index'],
                mfcc.astype(np.float32)
            )
            
            # Run inference
            self.interpreter.invoke()
            
            # Get predictions
            output_details = self.interpreter.get_output_details()
            predictions = self.interpreter.get_tensor(output_details[0]['index'])
            
            # Interpret results
            for i, keyword in enumerate(self.distress_keywords):
                if i < len(predictions) and predictions[i] > self.keyword_confidence_threshold:
                    detected.append({
                        "keyword": keyword,
                        "confidence": float(predictions[i])
                    })
        except Exception as e:
            print(f"Keyword spotting error: {e}")
        
        return detected