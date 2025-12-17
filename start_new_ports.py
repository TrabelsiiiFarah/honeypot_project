import sys
import os
import threading

print("=== HONEYPOT SYSTEM - Ports alternatifs ===")

# Ajouter le dossier courant au chemin
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    # 1. Initialiser la base de données
    print("[1/4] Initialisation base de données...")
    from database import Database
    db = Database()
    print("   ✓ Base de données créée: honeypot.db")
    
    # 2. Démarrer le honeypot HTTP sur un port différent
    print("[2/4] Démarrage du honeypot HTTP...")
    from honeypot import Honeypot
    
    # Essayez ces ports dans l'ordre
    honeypot_ports = [8888, 8081, 9090, 9999]
    honeypot = None
    
    for port in honeypot_ports:
        try:
            honeypot = Honeypot(port=port, database=db)
            honeypot_thread = threading.Thread(
                target=honeypot.start, 
                daemon=True,
                name=f"Honeypot-{port}"
            )
            honeypot_thread.start()
            print(f"   ✓ Honeypot actif sur: http://localhost:{port}")
            honeypot_port = port
            break
        except:
            print(f"   ✗ Port {port} occupé, essaye le suivant...")
            continue
    
    if honeypot is None:
        print("   ⚠ Impossible de démarrer le honeypot sur aucun port!")
        honeypot_port = None
    
    # 3. Démarrer le dashboard sur un port différent
    print("[3/4] Démarrage du dashboard web...")
    from dashboard import Dashboard
    
    dashboard_ports = [5001, 5050, 8000, 8080]  # 8080 pourrait être libre maintenant
    dashboard = None
    
    for port in dashboard_ports:
        try:
            dashboard = Dashboard(database=db, port=port)
            dashboard_thread = threading.Thread(
                target=dashboard.start,
                daemon=True,
                name=f"Dashboard-{port}"
            )
            dashboard_thread.start()
            print(f"   ✓ Dashboard actif sur: http://localhost:{port}")
            dashboard_port = port
            break
        except:
            print(f"   ✗ Port {port} occupé pour dashboard...")
            continue
    
    if dashboard is None:
        print("   ⚠ Impossible de démarrer le dashboard!")
        dashboard_port = None
    
    # 4. Détecteur Scapy (optionnel)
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
        print(f"   ⚠ Détecteur désactivé: {e}")
    
    # Afficher les informations
    print("\n" + "═" * 50)
    print("✅ SYSTÈME ACTIF !")
    print("═" * 50)
    
    if honeypot_port:
        print(f"🌐 Honeypot HTTP:  http://localhost:{honeypot_port}")
    else:
        print("🌐 Honeypot HTTP:  NON DÉMARRÉ")
    
    if dashboard_port:
        print(f"📊 Dashboard:      http://localhost:{dashboard_port}")
        print("   Login:          admin / admin123")
    else:
        print("📊 Dashboard:      NON DÉMARRÉ")
    
    print("\n📊 POUR TESTER:")
    if honeypot_port:
        print(f"   1. Attaquez le honeypot: http://localhost:{honeypot_port}")
        print(f"   2. Essayez: http://localhost:{honeypot_port}/admin")
    
    if dashboard_port:
        print(f"   3. Dashboard: http://localhost:{dashboard_port}")
    
    print("\n" + "═" * 50)
    print("🛑 Pour arrêter: Appuyez sur Ctrl+C")
    print("═" * 50)
    
    # Maintenir actif
    import time
    while True:
        time.sleep(1)
        
except KeyboardInterrupt:
    print("\n\n⚠ Arrêt...")
except Exception as e:
    print(f"\n\n❌ ERREUR: {e}")
    import traceback
    traceback.print_exc()