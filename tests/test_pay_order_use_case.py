import pytest
from decimal import Decimal
from uuid import uuid4

from application.use_cases.pay_order import PayOrderUseCase
from domain.entities.order import Order
from domain.value_objects.money import Money


def test_successful_payment(order_repository, payment_gateway, valid_order):
    """Тест успешной оплаты корректного заказа"""
    # Arrange
    order_repository.save(valid_order)
    use_case = PayOrderUseCase(order_repository, payment_gateway)
    
    # Act
    success, message = use_case.execute(valid_order.id)
    
    # Assert
    assert success is True
    assert message == "Заказ успешно оплачен"
    
    # Проверяем, что заказ сохранен с правильным статусом
    saved_order = order_repository.get_by_id(valid_order.id)
    assert saved_order.status.value == "paid"
    assert saved_order.paid_at is not None
    
    # Проверяем итоговую сумму
    expected_total = Money(Decimal("100.00")) + Money(Decimal("50.00")) * 3
    assert saved_order.total_amount == expected_total


def test_payment_empty_order(order_repository, payment_gateway, empty_order):
    """Тест ошибки при оплате пустого заказа"""
    # Arrange
    order_repository.save(empty_order)
    use_case = PayOrderUseCase(order_repository, payment_gateway)
    
    # Act
    success, message = use_case.execute(empty_order.id)
    
    # Assert
    assert success is False
    assert "пустой заказ" in message.lower()


def test_double_payment(order_repository, payment_gateway, paid_order):
    """Тест ошибки при повторной оплате"""
    # Arrange
    order_repository.save(paid_order)
    use_case = PayOrderUseCase(order_repository, payment_gateway)
    
    # Act
    success, message = use_case.execute(paid_order.id)
    
    # Assert
    assert success is False
    assert "уже оплачен" in message.lower()


def test_cannot_modify_after_payment(paid_order):
    """Тест невозможности изменения заказа после оплаты"""
    # Arrange
    money = Money(Decimal("200.00"))
    
    # Act & Assert
    with pytest.raises(ValueError, match="Нельзя изменять оплаченный заказ"):
        paid_order.add_line(uuid4(), "New Product", money, 1)
    
    with pytest.raises(ValueError, match="Нельзя изменять оплаченный заказ"):
        if paid_order.lines:
            paid_order.remove_line(paid_order.lines[0].product_id)


def test_correct_total_calculation(money):
    """Тест корректного расчета итоговой суммы"""
    # Arrange
    order = Order()
    
    # Act
    order.add_line(uuid4(), "Product 1", money, 2)  # 200
    order.add_line(uuid4(), "Product 2", Money(Decimal("150.00")), 1)  # 150
    
    # Assert
    expected_total = Money(Decimal("350.00"))
    assert order.total_amount == expected_total
    
    # Проверяем после удаления
    if order.lines:
        order.remove_line(order.lines[0].product_id)
    assert order.total_amount == Money(Decimal("150.00"))


def test_payment_gateway_failure(order_repository, payment_gateway):
    """Тест неудачной оплаты через платежный шлюз"""
    # Arrange
    order = Order()
    order.add_line(uuid4(), "Product", Money(Decimal("100.00")), 1)
    
    # Создаем ID, который заканчивается на 0
    order_id = uuid4()
    order_id_str = str(order_id)
    # Создаем новый UUID с последним символом 0
    from uuid import UUID
    order_id_with_zero = UUID(order_id_str[:-1] + "0")
    
    order.id = order_id_with_zero
    order_repository.save(order)
    
    use_case = PayOrderUseCase(order_repository, payment_gateway)
    
    # Act
    success, message = use_case.execute(order_id_with_zero)
    
    # Assert
    assert success is False
    assert "не прошла" in message.lower()
    
    # Проверяем, что заказ не изменился
    saved_order = order_repository.get_by_id(order_id_with_zero)
    assert saved_order.status.value == "pending"
