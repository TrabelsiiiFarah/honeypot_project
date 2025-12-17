import threading
from database import Database
from honeypot import Honeypot
from scan_detector import ScanDetector
from dashboard import Dashboard

def main():
    print("""
    ========================================
         HONEYPOT SYSTEM - SSIRF B
    ========================================
    Étudiants: Farah TRABELSI, Feten BEN MANSOUR, Iram GUESMI
    """)
    
    # Initialiser la base de données
    print("[1] Initialisation de la base de données...")
    db = Database()
    
    # Créer les composants
    print("[2] Création des composants...")
    honeypot = Honeypot(port=8080, database=db)
    detector = ScanDetector(database=db)
    dashboard = Dashboard(database=db, port=5000)
    
    # Démarrer dans des threads séparés
    print("[3] Démarrage des services...")
    
    honeypot_thread = threading.Thread(target=honeypot.start, daemon=True)
    detector_thread = threading.Thread(target=detector.start, daemon=True)
    dashboard_thread = threading.Thread(target=dashboard.start, daemon=True)
    
    honeypot_thread.start()
    detector_thread.start()
    dashboard_thread.start()
    
    print("\n[+] Services démarrés avec succès!")
    print("    - Honeypot HTTP: http://localhost:8080")
    print("    - Dashboard:     http://localhost:5000")
    print("\n[!] Pour arrêter: Ctrl+C")
    
    # Garder le programme principal actif
    try:
        while True:
            pass
    except KeyboardInterrupt:
        print("\n[!] Arrêt du système...")

if __name__ == "__main__":
    main()