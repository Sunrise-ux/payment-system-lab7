import pytest
from decimal import Decimal
from uuid import uuid4

from domain.entities.order import Order
from domain.value_objects.money import Money
from infrastructure.payment_gateways.fake_payment_gateway import FakePaymentGateway
from infrastructure.repositories.in_memory_order_repository import InMemoryOrderRepository


@pytest.fixture
def money():
    return Money(Decimal("100.00"))


@pytest.fixture
def order_repository():
    return InMemoryOrderRepository()


@pytest.fixture
def payment_gateway():
    return FakePaymentGateway()


@pytest.fixture
def empty_order():
    """Пустой заказ"""
    return Order()


@pytest.fixture
def paid_order(money):
    """Оплаченный заказ"""
    order = Order()
    order.add_line(uuid4(), "Product", money, 2)
    order.pay()
    return order


@pytest.fixture
def valid_order(money):
    """Валидный заказ для оплаты"""
    order = Order()
    order.add_line(uuid4(), "Product 1", money, 1)
    order.add_line(uuid4(), "Product 2", Money(Decimal("50.00")), 3)
    return order
