class RiskAnalyzer:
    def __init__(self):
        self.risk_thresholds = {
            "LOW": 0.3,
            "MEDIUM": 0.6,
            "HIGH": 0.8,
            "CRITICAL": 0.95
        }
    
    def calculate(self, pose_data=None, audio_data=None):
        """Calculate combined risk score"""
        pose_score = self._score_pose(pose_data) if pose_data else 0.0
        audio_score = self._score_audio(audio_data) if audio_data else 0.0
        
        # Combine scores (weighted average)
        combined_score = 0.6 * pose_score + 0.4 * audio_score
        
        # Determine risk level
        risk_level = self._get_risk_level(combined_score)
        
        # Identify contributing factors
        factors = self._identify_factors(pose_data, audio_data)
        
        return combined_score, risk_level, factors
    
    def _score_pose(self, pose_data):
        """Score pose-based risk"""
        if not pose_data:
            return 0.0
        
        score = 0.0
        
        # Fall detection (high weight)
        if pose_data.get('fall_detected'):
            score += 0.7
        
        # Erratic motion
        if pose_data.get('erratic_motion'):
            score += 0.3
        
        # Face covering
        if pose_data.get('face_covering'):
            score += 0.2
        
        # Movement speed factor
        movement_speed = pose_data.get('movement_speed', 0.0)
        if movement_speed > 0.2:
            score += movement_speed * 0.2
        
        return min(1.0, score)
    
    def _score_audio(self, audio_data):
        """Score audio-based risk"""
        if not audio_data:
            return 0.0
        
        score = 0.0
        
        # High volume (potential shouting)
        volume_level = audio_data.get('volume_level', 0.0)
        if volume_level > 75:
            score += 0.4
        
        # Detected keywords (distress signals)
        keywords = audio_data.get('keywords', [])
        keyword_count = len(keywords)
        if keyword_count > 0:
            # Multiple keywords = higher risk
            score += min(0.6, keyword_count * 0.3)
        
        return min(1.0, score)
    
    def _get_risk_level(self, score):
        """Determine risk level from score"""
        if score >= self.risk_thresholds["CRITICAL"]:
            return "CRITICAL"
        elif score >= self.risk_thresholds["HIGH"]:
            return "HIGH"
        elif score >= self.risk_thresholds["MEDIUM"]:
            return "MEDIUM"
        elif score >= self.risk_thresholds["LOW"]:
            return "LOW"
        else:
            return "SAFE"
    
    def _identify_factors(self, pose_data, audio_data):
        """Identify contributing risk factors"""
        factors = []
        
        if pose_data:
            if pose_data.get('fall_detected'):
                factors.append("Fall detected")
            if pose_data.get('erratic_motion'):
                factors.append("Erratic motion")
            if pose_data.get('face_covering'):
                factors.append("Face covering detected")
        
        if audio_data:
            if audio_data.get('volume_level', 0) > 75:
                factors.append("High volume detected")
            keywords = audio_data.get('keywords', [])
            if keywords:
                keywords_str = ", ".join([kw['keyword'] for kw in keywords])
                factors.append(f"Distress keywords: {keywords_str}")
        
        return factors