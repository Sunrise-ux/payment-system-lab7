from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from domain.entities.order import Order


class OrderRepository(ABC):
    """Интерфейс репозитория заказов"""
    
    @abstractmethod
    def get_by_id(self, order_id: UUID) -> Optional[Order]:
        """Найти заказ по ID"""
        pass
    
    @abstractmethod
    def save(self, order: Order) -> None:
        """Сохранить заказ"""
        pass
