from enum import Enum

class OrderStatus(str, Enum):
    draft = "draft"
    pending = "pending"
    paid = "paid"
    shipped = "shipped"
    delivered = "delivered"
    cancelled = "cancelled"
    

class OrderSort(str, Enum):
    asc = "asc"
    desc = "desc"

class PaymentStatus(str, Enum):
    pending = "pending"
    paid = "paid"
    failed = "failed"
    
