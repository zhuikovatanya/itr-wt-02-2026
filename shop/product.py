"""Товары магазина: абстрактный базовый класс и три вида товаров."""

from abc import ABC, abstractmethod


class Product(ABC):
    """Базовый товар: цена и отзывы. Стоимость доставки считает каждый наследник."""

    def __init__(self, name, price):
        self._name = name
        self.price = price
        self._reviews = []

    @property
    def name(self):
        return self._name

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if value <= 0:
            raise ValueError("Price must be greater than zero")
        self._price = value

    def add_review(self, review):
        self._reviews.append(review)

    def reviews(self):
        return list(self._reviews)

    @abstractmethod
    def delivery_cost(self):
        """Стоимость доставки этого товара."""


class StandardProduct(Product):
    """Обычный товар: доставка фиксированной ценой."""

    def delivery_cost(self):
        return 300


class DigitalProduct(Product):
    """Цифровой товар: доставки нет."""

    def delivery_cost(self):
        return 0


class HeavyProduct(Product):
    """Тяжёлый товар: доставка зависит от веса."""

    def __init__(self, name, price, weight_kg):
        super().__init__(name, price)
        self._weight_kg = weight_kg

    def delivery_cost(self):
        return 500 + 50 * self._weight_kg
