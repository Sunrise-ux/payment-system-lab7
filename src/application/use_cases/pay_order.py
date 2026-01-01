from typing import Tuple
from uuid import UUID

from application.interfaces.payment_gateway import PaymentGateway
from application.interfaces.repositories import OrderRepository
from domain.entities.order import Order
from domain.value_objects.money import Money


class PayOrderUseCase:
    """Use Case для оплаты заказа"""
    
    def __init__(
        self,
        order_repository: OrderRepository,
        payment_gateway: PaymentGateway
    ):
        self._order_repository = order_repository
        self._payment_gateway = payment_gateway
    
    def execute(self, order_id: UUID) -> Tuple[bool, str]:
        """
        Выполнить оплату заказа
        
        Returns:
            Tuple[bool, str]: (успех, сообщение)
        """
        # 1. Загружаем заказ
        order = self._order_repository.get_by_id(order_id)
        if not order:
            return False, "Заказ не найден"
        
        try:
            # 2. Проверяем можно ли оплатить (но НЕ оплачиваем еще)
            if not order.lines:
                raise ValueError("Нельзя оплатить пустой заказ")
            
            if order.status == order.status.PAID:
                raise ValueError("Заказ уже оплачен")
            
            # 3. Вызываем платежный шлюз ПРЕЖДЕ чем меняем статус
            payment_success = self._payment_gateway.charge(order_id, order.total_amount)
            
            if not payment_success:
                return False, "Оплата не прошла"
            
            # 4. Только если платеж прошел - выполняем доменную операцию
            order.pay()
            
            # 5. Сохраняем заказ
            self._order_repository.save(order)
            
            return True, "Заказ успешно оплачен"
            
        except ValueError as e:
            # Обработка доменных ошибок
            return False, str(e)