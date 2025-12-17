from http.server import HTTPServer, BaseHTTPRequestHandler
import sqlite3
from datetime import datetime

class HoneypotHTTPHandler(BaseHTTPRequestHandler):
    """Handler HTTP pour le honeypot avec accès à la base de données"""
    
    def __init__(self, request, client_address, server):
        # Récupérer la base de données du serveur
        self.db = server.db
        super().__init__(request, client_address, server)
    
    def log_message(self, format, *args):
        # Désactiver les logs par défaut
        pass
    
    def do_GET(self):
        self.handle_request('GET')
    
    def do_POST(self):
        self.handle_request('POST')
    
    def do_PUT(self):
        self.handle_request('PUT')
    
    def do_DELETE(self):
        self.handle_request('DELETE')
    
    def handle_request(self, method):
        # Récupérer les informations de la requête
        src_ip = self.client_address[0]
        src_port = self.client_address[1]
        url = self.path
        user_agent = self.headers.get('User-Agent', '')
        referer = self.headers.get('Referer', '')
        cookies = self.headers.get('Cookie', '')
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8', errors='ignore')
        
        # Simuler des réponses HTTP réalistes
        status_code = self.simulate_response(url, method)
        
        # Journaliser dans la base de données
        self.log_to_db(src_ip, src_port, method, url, user_agent, 
                      referer, cookies, body, status_code)
        
        # Afficher dans la console
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {src_ip}:{src_port} - {method} {url} - {status_code}")
    
    def simulate_response(self, url, method):
        """Simule des réponses HTTP réalistes"""
        
        if url == '/' or url == '':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b'''
                <html>
                <head><title>Welcome</title></head>
                <body>
                    <h1>Welcome to Our Server</h1>
                    <p><a href="/login">Login Page</a></p>
                    <p><a href="/admin">Admin Panel</a></p>
                    <p><a href="/secret">Secret Page</a></p>
                </body>
                </html>
            ''')
            return 200
        
        elif url == '/login':
            if method == 'GET':
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                self.wfile.write(b'''
                    <html>
                    <head><title>Login</title></head>
                    <body>
                        <h2>Login Form</h2>
                        <form method="POST" action="/login">
                            <input type="text" name="username" placeholder="Username"><br>
                            <input type="password" name="password" placeholder="Password"><br>
                            <button type="submit">Login</button>
                        </form>
                    </body>
                    </html>
                ''')
                return 200
            else:  # POST
                self.send_response(302)  # Redirect
                self.send_header('Location', '/admin')
                self.end_headers()
                return 302
        
        elif url == '/admin':
            self.send_response(403)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b'''
                <html>
                <head><title>Access Denied</title></head>
                <body>
                    <h1>403 Forbidden</h1>
                    <p>Administrative access requires higher privileges.</p>
                    <p><a href="/">Return to Home</a></p>
                </body>
                </html>
            ''')
            return 403
        
        elif url == '/secret':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b'''
                <html>
                <head><title>Secret Page</title></head>
                <body>
                    <h1>Secret Information</h1>
                    <p>This page contains sensitive data.</p>
                    <form method="POST">
                        <input type="text" name="secret_key" placeholder="Enter secret key">
                        <button>Submit</button>
                    </form>
                </body>
                </html>
            ''')
            return 200
        
        else:
            self.send_response(404)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b'''
                <html>
                <head><title>Not Found</title></head>
                <body>
                    <h1>404 Not Found</h1>
                    <p>The requested page does not exist.</p>
                    <p><a href="/">Return to Home</a></p>
                </body>
                </html>
            ''')
            return 404
    
    def log_to_db(self, src_ip, src_port, method, url, user_agent, 
                  referer, cookies, body, status_code):
        """Enregistre la requête dans la base de données"""
        try:
            conn = sqlite3.connect('honeypot.db')
            cursor = conn.cursor()
            
            # Log de la requête HTTP
            cursor.execute('''
                INSERT INTO http_requests 
                (src_ip, src_port, method, url, user_agent, referer, cookies, body, status_code)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (src_ip, src_port, method, url, user_agent, referer, cookies, body, status_code))
            
            # Mettre à jour la table attackers
            cursor.execute('''
                INSERT OR REPLACE INTO attackers (ip, threat_score, first_seen, last_seen)
                VALUES (?, 
                        COALESCE((SELECT threat_score + 1 FROM attackers WHERE ip = ?), 1),
                        COALESCE((SELECT first_seen FROM attackers WHERE ip = ?), CURRENT_TIMESTAMP),
                        CURRENT_TIMESTAMP)
            ''', (src_ip, src_ip, src_ip))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"[!] Erreur d'écriture dans la base: {e}")


class Honeypot:
    """Serveur Honeypot HTTP"""
    
    def __init__(self, port=8080, database=None):
        self.port = port
        self.db = database
        self.server = None
    
    def start(self):
        """Démarre le serveur honeypot"""
        
        # Créer une sous-classe de HTTPServer avec accès à la base de données
        class HoneypotHTTPServer(HTTPServer):
            def __init__(self, server_address, handler_class, db):
                super().__init__(server_address, handler_class)
                self.db = db
        
        try:
            # Créer et démarrer le serveur
            server_address = ('0.0.0.0', self.port)
            self.server = HoneypotHTTPServer(server_address, HoneypotHTTPHandler, self.db)
            
            print(f"[+] Honeypot HTTP démarré sur le port {self.port}")
            print(f"[+] Testez avec: http://localhost:{self.port}")
            print(f"[+] URLs disponibles: /, /login, /admin, /secret")
            
            self.server.serve_forever()
            
        except PermissionError:
            print(f"[!] Erreur: Permission refusée sur le port {self.port}")
            print(f"[!] Essayez un port différent ou exécutez en administrateur")
        except OSError as e:
            print(f"[!] Erreur: Impossible de démarrer sur le port {self.port}")
            print(f"[!] Détail: {e}")
            print(f"[!] Le port est peut-être déjà utilisé")
        except Exception as e:
            print(f"[!] Erreur inattendue: {e}")


if __name__ == "__main__":
    # Pour tester directement
    from database import Database
    
    db = Database()
    honeypot = Honeypot(port=8888, database=db)
    honeypot.start()