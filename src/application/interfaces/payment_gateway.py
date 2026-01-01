from abc import ABC, abstractmethod
from uuid import UUID

from domain.value_objects.money import Money


class PaymentGateway(ABC):
    """Интерфейс платежного шлюза"""
    
    @abstractmethod
    def charge(self, order_id: UUID, amount: Money) -> bool:
        """Списать деньги за заказ"""
        pass
