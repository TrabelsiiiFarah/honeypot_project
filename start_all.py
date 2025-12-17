import sys
import os
import threading

print("""
╔══════════════════════════════════════════╗
║     HONEYPOT SYSTEM - Démarrage          ║
╚══════════════════════════════════════════╝
""")

# Ajouter le dossier courant au chemin
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    # 1. Initialiser la base de données
    print("[1/4] Initialisation base de données...")
    from database import Database
    db = Database()
    print("   ✓ Base de données créée: honeypot.db")
    
    # 2. Démarrer le honeypot HTTP
    print("[2/4] Démarrage du honeypot HTTP...")
    from honeypot import Honeypot
    honeypot = Honeypot(port=8080, database=db)
    
    honeypot_thread = threading.Thread(
        target=honeypot.start, 
        daemon=True,
        name="Honeypot-HTTP"
    )
    honeypot_thread.start()
    print("   ✓ Honeypot actif sur: http://localhost:8080")
    
    # 3. Démarrer le dashboard
    print("[3/4] Démarrage du dashboard web...")
    from dashboard import Dashboard
    dashboard = Dashboard(database=db, port=5000)
    
    dashboard_thread = threading.Thread(
        target=dashboard.start,
        daemon=True,
        name="Dashboard-Web"
    )
    dashboard_thread.start()
    print("   ✓ Dashboard actif sur: http://localhost:5000")
    
    # 4. Essayer de démarrer le détecteur Scapy (optionnel)
    print("[4/4] Tentative de démarrage du détecteur...")
    try:
        from scan_detector import ScanDetector
        detector = ScanDetector(database=db)
        detector_thread = threading.Thread(
            target=detector.start,
            daemon=True,
            name="Scan-Detector"
        )
        detector_thread.start()
        print("   ✓ Détecteur Scapy démarré")
    except Exception as e:
        print(f"   ⚠ Détecteur désactivé (Scapy): {str(e)[:50]}...")
    
    # Afficher les informations de connexion
    print("\n" + "═" * 50)
    print("✅ SYSTÈME ACTIF !")
    print("═" * 50)
    print("\n🌐 ACCÈS AUX SERVICES:")
    print("   • Honeypot HTTP:  http://localhost:8080")
    print("   • Dashboard:      http://localhost:5000")
    print("   • Login:          admin / admin123")
    
    print("\n📊 POUR TESTER LE SYSTÈME:")
    print("   1. Ouvrez un navigateur et allez sur http://localhost:8080")
    print("   2. Essayez d'accéder à http://localhost:8080/admin")
    print("   3. Connectez-vous au dashboard: http://localhost:5000")
    
    print("\n" + "═" * 50)
    print("🛑 Pour arrêter: Appuyez sur Ctrl+C")
    print("═" * 50)
    
    # Maintenir le programme actif
    import time
    while True:
        time.sleep(1)
        
except KeyboardInterrupt:
    print("\n\n⚠ Arrêt demandé par l'utilisateur...")
except Exception as e:
    print(f"\n\n❌ ERREUR CRITIQUE: {e}")
    import traceback
    traceback.print_exc()
finally:
    print("\n🔴 Système arrêté.")