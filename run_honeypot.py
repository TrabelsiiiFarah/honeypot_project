from database import Database
from honeypot import Honeypot

db = Database()
honeypot = Honeypot(port=8888, database=db)  # Notez l'ordre : port d'abord
print("Honeypot: http://localhost:8888")
print("Testez ces URLs dans votre navigateur:")
print("  - http://localhost:8888/")
print("  - http://localhost:8888/admin")
print("  - http://localhost:8888/login")
honeypot.start()