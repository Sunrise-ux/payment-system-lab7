from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from uuid import UUID, uuid4

from domain.enums.order_status import OrderStatus
from domain.value_objects.money import Money


@dataclass
class OrderLine:
    """Часть агрегата Order - строка заказа"""
    product_id: UUID
    product_name: str
    price: Money
    quantity: int
    
    def __post_init__(self):
        if self.quantity <= 0:
            raise ValueError("Количество должно быть положительным")
    
    @property
    def total(self) -> Money:
        return self.price * self.quantity


@dataclass
class Order:
    """Агрегатный корень - Заказ"""
    id: UUID = field(default_factory=uuid4)
    customer_id: UUID = field(default_factory=uuid4)
    lines: List[OrderLine] = field(default_factory=list)
    status: OrderStatus = OrderStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    paid_at: Optional[datetime] = None
    
    def __post_init__(self):
        self._validate_invariants()
    
    def add_line(self, product_id: UUID, product_name: str, price: Money, quantity: int) -> None:
        """Добавить строку в заказ"""
        if self.status == OrderStatus.PAID:
            raise ValueError("Нельзя изменять оплаченный заказ")
        
        new_line = OrderLine(
            product_id=product_id,
            product_name=product_name,
            price=price,
            quantity=quantity
        )
        self.lines.append(new_line)
        self._validate_invariants()
    
    def remove_line(self, product_id: UUID) -> None:
        """Удалить строку из заказа"""
        if self.status == OrderStatus.PAID:
            raise ValueError("Нельзя изменять оплаченный заказ")
        
        self.lines = [line for line in self.lines if line.product_id != product_id]
        self._validate_invariants()
    
    def pay(self) -> None:
        """Оплатить заказ (доменная операция)"""
        # Инвариант 1: нельзя оплатить пустой заказ
        if not self.lines:
            raise ValueError("Нельзя оплатить пустой заказ")
        
        # Инвариант 2: нельзя оплатить заказ повторно
        if self.status == OrderStatus.PAID:
            raise ValueError("Заказ уже оплачен")
        
        self.status = OrderStatus.PAID
        self.paid_at = datetime.now()
    
    @property
    def total_amount(self) -> Money:
        """Рассчитать итоговую сумму"""
        if not self.lines:
            return Money(Decimal("0"))
        
        total = self.lines[0].total
        for line in self.lines[1:]:
            total = total + line.total
        return total
    
    def _validate_invariants(self) -> None:
        """Проверка инвариантов агрегата"""
        # Проверка целостности агрегата
        for line in self.lines:
            if line.quantity <= 0:
                raise ValueError("Количество товара должно быть положительным")
