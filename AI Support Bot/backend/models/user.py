import uuid
from datetime import datetime

class User:
    def __init__(self, username, email, password):
        self.user_id = str(uuid.uuid4())[:8]
        self.username = username
        self.email = email
        self.password = password
        self.created_at = datetime.now().isoformat()
    
    def to_dict(self):
        return {
            'user_id': self.user_id,
            'username': self.username,
            'email': self.email,
            'password': self.password,
            'created_at': self.created_at
        }