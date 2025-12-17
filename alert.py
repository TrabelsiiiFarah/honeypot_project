from datetime import datetime

class Alert:
    def __init__(self, level, source_ip, description):
        self.timestamp = datetime.now()
        self.level = level  # Rouge, Orange, Jaune
        self.source_ip = source_ip
        self.description = description
        self.resolved = False
    
    def to_dict(self):
        return {
            'timestamp': self.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'level': self.level,
            'source_ip': self.source_ip,
            'description': self.description,
            'resolved': self.resolved
        }
    
    def mark_resolved(self):
        self.resolved = True