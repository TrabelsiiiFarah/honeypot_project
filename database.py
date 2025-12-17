import sqlite3
from datetime import datetime

class Database:
    def __init__(self, db_name="honeypot.db"):
        self.db_name = db_name
        self.init_db()
    
    def init_db(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Table http_requests
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS http_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                src_ip TEXT,
                src_port INTEGER,
                method TEXT,
                url TEXT,
                user_agent TEXT,
                referer TEXT,
                cookies TEXT,
                body TEXT,
                status_code INTEGER
            )
        ''')
        
        # Table attackers
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attackers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip TEXT UNIQUE,
                threat_score INTEGER DEFAULT 1,
                first_seen DATETIME,
                last_seen DATETIME
            )
        ''')
        
        # Table alerts
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                alert_level TEXT,
                src_ip TEXT,
                description TEXT,
                resolved INTEGER DEFAULT 0
            )
        ''')
        
        # Table users
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password TEXT,
                role TEXT DEFAULT 'analyst'
            )
        ''')
        
        # Table statistics
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS statistics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE,
                total_requests INTEGER,
                unique_attackers INTEGER
            )
        ''')
        
        # Utilisateur par défaut
        cursor.execute('''
            INSERT OR IGNORE INTO users (username, password, role)
            VALUES (?, ?, ?)
        ''', ('admin', 'admin123', 'admin'))
        
        conn.commit()
        conn.close()
    
    def log_http_request(self, src_ip, src_port, method, url, user_agent, 
                         referer, cookies, body, status_code):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO http_requests 
            (src_ip, src_port, method, url, user_agent, referer, cookies, body, status_code)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (src_ip, src_port, method, url, user_agent, referer, cookies, body, status_code))
        conn.commit()
        conn.close()
    
    def add_alert(self, alert_level, src_ip, description):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO alerts (alert_level, src_ip, description)
            VALUES (?, ?, ?)
        ''', (alert_level, src_ip, description))
        conn.commit()
        conn.close()
    
    def update_attacker(self, ip):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Vérifier si l'attaquant existe déjà
        cursor.execute('SELECT * FROM attackers WHERE ip = ?', (ip,))
        existing = cursor.fetchone()
        
        if existing:
            # Mettre à jour le score et last_seen
            cursor.execute('''
                UPDATE attackers 
                SET threat_score = threat_score + 1, last_seen = CURRENT_TIMESTAMP
                WHERE ip = ?
            ''', (ip,))
        else:
            # Nouvel attaquant
            cursor.execute('''
                INSERT INTO attackers (ip, first_seen, last_seen)
                VALUES (?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            ''', (ip,))
        
        conn.commit()
        conn.close()
    
    def get_http_requests(self, limit=100):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM http_requests ORDER BY timestamp DESC LIMIT ?', (limit,))
        rows = cursor.fetchall()
        conn.close()
        return rows
    
    def get_alerts(self, limit=50):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM alerts ORDER BY timestamp DESC LIMIT ?', (limit,))
        rows = cursor.fetchall()
        conn.close()
        return rows
    
    def get_attackers(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM attackers ORDER BY threat_score DESC')
        rows = cursor.fetchall()
        conn.close()
        return rows
    
    def get_statistics(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM http_requests')
        total_req = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM alerts WHERE alert_level = "Rouge"')
        red_alerts = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(DISTINCT src_ip) FROM http_requests')
        unique_ips = cursor.fetchone()[0]
        
        conn.close()
        return total_req, red_alerts, unique_ips
    
    def authenticate_user(self, username, password):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ? AND password = ?', 
                      (username, password))
        user = cursor.fetchone()
        conn.close()
        return user