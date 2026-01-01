from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class Money:
    """Value Object для денежных сумм"""
    amount: Decimal
    currency: str = "USD"
    
    def __post_init__(self):
        if self.amount < Decimal("0"):
            raise ValueError("Сумма не может быть отрицательной")
    
    def __add__(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise ValueError("Нельзя складывать деньги в разных валютах")
        return Money(self.amount + other.amount, self.currency)
    
    def __mul__(self, multiplier: int) -> "Money":
        return Money(self.amount * multiplier, self.currency)
    
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        return self.amount == other.amount and self.currency == other.currency
