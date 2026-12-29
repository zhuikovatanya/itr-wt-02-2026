"""Покупатели и администраторы магазина."""


class User:
    """Покупатель магазина."""

    def __init__(self, name, email):
        self._name = name
        self.email = email

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        if "@" not in value:
            raise ValueError("Email must contain @")
        self._email = value

    def name(self):
        return self._name


class Admin(User):
    """Администратор: в отличие от покупателя может удалять отзывы."""

    def delete_review(self, product, review):
        product._reviews.remove(review)
