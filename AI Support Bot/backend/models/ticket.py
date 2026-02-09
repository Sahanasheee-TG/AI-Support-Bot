import uuid
from datetime import datetime

class Ticket:
    def __init__(self, user_email, subject, description):
        self.ticket_id = str(uuid.uuid4())[:8]
        self.user_email = user_email
        self.subject = subject
        self.description = description
        self.status = "open"
        self.created_at = datetime.now().isoformat()
    
    def to_dict(self):
        return {
            'ticket_id': self.ticket_id,
            'user_email': self.user_email,
            'subject': self.subject,
            'description': self.description,
            'status': self.status,
            'created_at': self.created_at
        }