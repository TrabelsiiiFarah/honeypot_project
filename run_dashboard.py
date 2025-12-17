from database import Database
from dashboard import Dashboard

db = Database()
dashboard = Dashboard(database=db, port=5050)
print("Dashboard: http://localhost:5050")
print("Login: admin / admin123")
dashboard.start()