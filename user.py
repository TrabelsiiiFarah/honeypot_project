class User:
    def __init__(self, username, password, role="analyst"):
        self.username = username
        self.password = password
        self.role = role  # admin ou analyst
    
    def has_admin_privileges(self):
        return self.role == "admin"
    
    def to_dict(self):
        return {
            'username': self.username,
            'role': self.role
        }