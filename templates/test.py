from database import Database

db = Database()
print("[+] Base de données initialisée avec succès!")

# Testez quelques statistiques
total_req, red_alerts, unique_ips = db.get_statistics()
print(f"Statistiques: {total_req} requêtes, {red_alerts} alertes rouges, {unique_ips} IPs uniques")