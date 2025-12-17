from datetime import datetime

class Attacker:
    def __init__(self, ip_address):
        self.ip = ip_address
        self.threat_score = 1
        self.first_seen = datetime.now()
        self.last_seen = datetime.now()
        self.activities = []
    
    def add_activity(self, activity):
        self.activities.append(activity)
        self.threat_score += 1
        self.last_seen = datetime.now()
    
    def to_dict(self):
        return {
            'ip': self.ip,
            'threat_score': self.threat_score,
            'first_seen': self.first_seen.strftime('%Y-%m-%d %H:%M:%S'),
            'last_seen': self.last_seen.strftime('%Y-%m-%d %H:%M:%S'),
            'activity_count': len(self.activities)
        }