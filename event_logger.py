import json
from datetime import datetime
from pathlib import Path

class EventLogger:
    def __init__(self, log_dir="logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        self.events = []
    
    def log_alert(self, event):
        """Log alert event"""
        self.events.append(event)
        
        # Write to file
        log_file = self.log_dir / f"alerts_{datetime.now().strftime('%Y%m%d')}.json"
        
        with open(log_file, 'a') as f:
            json.dump(event, f)
            f.write('\n')
    
    def get_recent_events(self, limit=100):
        """Retrieve recent events"""
        return self.events[-limit:]