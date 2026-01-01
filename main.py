# main.py - Пример использования
import sys
import os

# Добавляем src в путь для импортов
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from decimal import Decimal
from uuid import uuid4

from application.use_cases.pay_order import PayOrderUseCase
from domain.entities.order import Order
from domain.value_objects.money import Money
from infrastructure.payment_gateways.fake_payment_gateway import FakePaymentGateway
from infrastructure.repositories.in_memory_order_repository import InMemoryOrderRepository


def main():
    print("=== Пример использования системы оплаты ===")
    
    # Инициализация зависимостей
    order_repository = InMemoryOrderRepository()
    payment_gateway = FakePaymentGateway()
    
    # Создаем use case
    pay_order_use_case = PayOrderUseCase(order_repository, payment_gateway)
    
    # Создаем заказ
    order = Order()
    order.add_line(uuid4(), "Ноутбук", Money(Decimal("999.99")), 1)
    order.add_line(uuid4(), "Мышь", Money(Decimal("29.99")), 2)
    
    # Сохраняем заказ
    order_repository.save(order)
    
    print(f"\nСоздан заказ ID: {order.id}")
    print(f"Сумма к оплате: {order.total_amount}")
    print(f"Статус заказа: {order.status.value}")
    
    # Пытаемся оплатить
    print("\nПытаемся оплатить заказ...")
    success, message = pay_order_use_case.execute(order.id)
    
    print(f"Результат: {message}")
    
    # Проверяем результат
    saved_order = order_repository.get_by_id(order.id)
    print(f"Новый статус: {saved_order.status.value}")
    
    # Демонстрация инвариантов
    print("\n=== Демонстрация инвариантов ===")
    
    # 1. Пытаемся добавить товар после оплаты
    print("\n1. Пытаемся добавить товар после оплаты...")
    try:
        saved_order.add_line(uuid4(), "Клавиатура", Money(Decimal("49.99")), 1)
        print("   Успешно добавлено")
    except ValueError as e:
        print(f"   Ошибка (ожидаемо): {e}")
    
    # 2. Пытаемся оплатить уже оплаченный заказ
    print("\n2. Пытаемся оплатить уже оплаченный заказ...")
    try:
        saved_order.pay()
        print("   Успешно оплачен")
    except ValueError as e:
        print(f"   Ошибка (ожидаемо): {e}")
    
    # 3. Создаем пустой заказ и пытаемся оплатить
    print("\n3. Пытаемся оплатить пустой заказ...")
    empty_order = Order()
    order_repository.save(empty_order)
    try:
        empty_order.pay()
        print("   Успешно оплачен")
    except ValueError as e:
        print(f"   Ошибка (ожидаемо): {e}")


if __name__ == "__main__":
    main()
