"""Задача 1: абстрактный класс способа оплаты и две его реализации."""

from abc import ABC, abstractmethod


class PaymentMethod(ABC):
    """Способ оплаты: каждый наследник обязан реализовать pay()."""

    def __init__(self, name):
        self._name = name

    @abstractmethod
    def pay(self, amount):
        """Провести оплату на сумму amount."""

    def describe(self):
        """Напечатать название способа оплаты."""
        print(f"Способ оплаты: {self._name}")


class CardPayment(PaymentMethod):
    """Оплата банковской картой."""

    def __init__(self, card_number):
        super().__init__("банковская карта")
        self._card_number = card_number

    def pay(self, amount):
        return f"Списано {amount} с карты ***{self._card_number[-4:]}"


class CashPayment(PaymentMethod):
    """Оплата наличными при получении."""

    def __init__(self):
        super().__init__("наличные")

    def pay(self, amount):
        return f"Принято {amount} наличными"


if __name__ == "__main__":
    try:
        PaymentMethod("абстрактный")
    except TypeError as error:
        print("Нельзя создать абстрактный класс:", error)

    methods = (CardPayment("1234567812345678"), CashPayment())
    for method in methods:
        method.describe()
        print(method.pay(100))

    class NoPay(PaymentMethod):
        """Наследник без pay(): создать нельзя."""

    try:
        NoPay("без pay")
    except TypeError as error:
        print("Наследник без pay() не создаётся:", error)
