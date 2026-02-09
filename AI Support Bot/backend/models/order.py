import uuid
from datetime import datetime

class Order:
    def __init__(self, user_email, product_name, quantity=1):
        self.order_id = str(uuid.uuid4())[:8]
        self.user_email = user_email
        self.product_name = product_name
        self.quantity = quantity
        self.status = "pending"
        self.created_at = datetime.now().isoformat()
    
    def to_dict(self):
        return {
            'order_id': self.order_id,
            'user_email': self.user_email,
            'product_name': self.product_name,
            'quantity': self.quantity,
            'status': self.status,
            'created_at': self.created_at
        }