"""Задача 2: класс Money с суммой и валютой."""


class Money:
    """Денежная сумма в конкретной валюте (по умолчанию RUB)."""

    def __init__(self, amount, currency="RUB"):
        self.amount = amount
        self.currency = currency

    def __str__(self):
        return f"{self.amount} {self.currency}"

    def __repr__(self):
        return f"Money(amount={self.amount!r}, currency={self.currency!r})"

    def __eq__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return self.amount == other.amount and self.currency == other.currency

    def __add__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError("Cannot add amounts in different currencies")
        return Money(self.amount + other.amount, self.currency)


if __name__ == "__main__":
    print(str(Money(5)))
    print(repr(Money(5)))
    print(Money(5) == Money(5), Money(5) == Money(7), Money(5, "USD") == Money(5))

    a = Money(5)
    b = Money(7)
    total = a + b
    print("Сумма:", total, "| исходные:", a, b)

    print("Money(5) == 5:", Money(5) == 5)
    try:
        Money(5) + Money(5, "USD")
    except ValueError as error:
        print("Ошибка:", error)
