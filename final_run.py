import threading
from database import Database
from honeypot import Honeypot
from dashboard import Dashboard

print("=== HONEYPOT FINAL ===")

# Initialiser la base
db = Database()

# Démarrer le honeypot sur un port différent
honeypot = Honeypot(port=9999, database=db)
honeypot_thread = threading.Thread(target=honeypot.start, daemon=True)
honeypot_thread.start()

print("✓ Honeypot démarré sur http://localhost:9999")

# Démarrer le dashboard
dashboard = Dashboard(database=db, port=5050)
dashboard_thread = threading.Thread(target=dashboard.start, daemon=True)
dashboard_thread.start()

print("✓ Dashboard démarré sur http://localhost:5050")
print("✓ Login: admin / admin123")

print("\n=== SYSTÈME ACTIF ===")
print("Appuyez sur Ctrl+C pour arrêter\n")

# Garder le programme en vie
try:
    import time
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\nArrêt du système...")