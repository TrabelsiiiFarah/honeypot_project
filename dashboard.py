from flask import Flask, render_template, request, redirect, session, jsonify
import functools

class Dashboard:
    def __init__(self, database, port=5000):
        self.db = database
        self.port = port
        self.app = Flask(__name__)
        self.app.secret_key = 'honeypot_secret_2024'
        self._setup_routes()
    
    def _login_required(self, f):
        @functools.wraps(f)
        def decorated_function(*args, **kwargs):
            if not session.get('logged_in'):
                return redirect('/login')
            return f(*args, **kwargs)
        return decorated_function
    
    def _setup_routes(self):
        @self.app.route('/')
        def index():
            return redirect('/dashboard')
        
        @self.app.route('/login', methods=['GET', 'POST'])
        def login():
            if request.method == 'POST':
                username = request.form['username']
                password = request.form['password']
                user = self.db.authenticate_user(username, password)
                
                if user:
                    session['logged_in'] = True
                    session['username'] = username
                    session['role'] = user[3]  # Rôle dans la base
                    return redirect('/dashboard')
                else:
                    return "Invalid credentials", 401
            
            return render_template('login.html')
        
        @self.app.route('/dashboard')
        @self._login_required
        def dashboard():
            total_req, red_alerts, unique_ips = self.db.get_statistics()
            return render_template('dashboard.html',
                                 total_req=total_req,
                                 red_alerts=red_alerts,
                                 unique_ips=unique_ips,
                                 username=session.get('username'))
        
        @self.app.route('/alerts')
        @self._login_required
        def alerts():
            alerts_data = self.db.get_alerts()
            return render_template('alerts.html', alerts=alerts_data)
        
        @self.app.route('/logs')
        @self._login_required
        def logs():
            logs_data = self.db.get_http_requests()
            return render_template('logs.html', logs=logs_data)
        
        @self.app.route('/attackers')
        @self._login_required
        def attackers():
            attackers_data = self.db.get_attackers()
            return render_template('attackers.html', attackers=attackers_data)
        
        @self.app.route('/logout')
        def logout():
            session.clear()
            return redirect('/login')
    
    def start(self):
        print(f"[+] Dashboard démarré sur http://localhost:{self.port}")
        self.app.run(host='0.0.0.0', port=self.port, debug=False, use_reloader=False)