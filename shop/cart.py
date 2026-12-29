"""Корзина покупателя."""

from shop.product import Product


class Cart:
    """Корзина, которая хранит товары."""

    def __init__(self):
        self._items = []

    def add(self, product):
        if not isinstance(product, Product):
            raise TypeError("Only Product instances can be added to the cart")
        self._items.append(product)

    def total(self):
        return sum(item.price for item in self._items)

    def delivery_total(self):
        return sum(item.delivery_cost() for item in self._items)

    def __len__(self):
        return len(self._items)

    def __str__(self):
        names = ", ".join(item.name for item in self._items)
        return f"Корзина: [{names}]"
