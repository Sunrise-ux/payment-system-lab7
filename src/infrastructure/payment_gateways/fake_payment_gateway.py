from uuid import UUID

from application.interfaces.payment_gateway import PaymentGateway
from domain.value_objects.money import Money


class FakePaymentGateway(PaymentGateway):
    """Фейковый платежный шлюз для тестирования"""
    
    def charge(self, order_id: UUID, amount: Money) -> bool:
        """
        Имитация платежа.
        Всегда возвращает True, кроме специальных случаев для тестов.
        """
        # Для демонстрации: отказываем в оплате заказов с ID, оканчивающимся на 0
        if str(order_id)[-1] == "0":
            return False
        return True
