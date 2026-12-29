"""Отзывы покупателей на товары."""


class Review:
    """Отзыв с оценкой от 1 до 5."""

    def __init__(self, author, product, rating, text=""):
        self._author = author
        self._product = product
        self.rating = rating
        self._text = text

    @property
    def rating(self):
        return self._rating

    @rating.setter
    def rating(self, value):
        if not 1 <= value <= 5:
            raise ValueError("Rating must be between 1 and 5")
        self._rating = value

    def is_positive(self):
        return self._rating >= 4
