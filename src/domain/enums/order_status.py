from enum import Enum


class OrderStatus(str, Enum):
    """Статусы заказа"""
    PENDING = "pending"
    PAID = "paid"
    CANCELLED = "cancelled"
