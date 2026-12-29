"""Интернет-магазин: классы предметной области и примеры использования."""


class Product:
    """Товар, который продаётся в магазине."""

    def __init__(self, name, price):
        self._name = name
        self.price = price
        self._reviews = []

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if value <= 0:
            raise ValueError("Price must be greater than zero")
        self._price = value

    @property
    def name(self):
        return self._name

    def add_review(self, review):
        self._reviews.append(review)

    def reviews(self):
        return list(self._reviews)

    def delivery_cost(self):
        return 300


class DigitalProduct(Product):
    """Цифровой товар: отличается тем, что доставки нет, поэтому стоимость доставки равна нулю."""

    def delivery_cost(self):
        return 0


class HeavyProduct(Product):
    """Тяжёлый товар: стоимость доставки считается по весу, а не фиксированной суммой."""

    def __init__(self, name, price, weight_kg):
        super().__init__(name, price)
        self._weight_kg = weight_kg

    def delivery_cost(self):
        return 500 + 50 * self._weight_kg


class Cart:
    """Корзина покупателя, хранящая товары и их количество."""

    def __init__(self):
        self._items = []

    def add(self, product):
        self._items.append(product)

    def total(self):
        return sum(item.price for item in self._items)

    def delivery_total(self):
        return sum(item.delivery_cost() for item in self._items)


class Review:
    """Отзыв покупателя на товар с оценкой от 1 до 5."""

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
    """Администратор: отличается от покупателя тем, что может удалять отзывы."""

    def delete_review(self, product, review):
        product._reviews.remove(review)


class FeedbackForm:
    """Форма обратной связи: сохраняет сообщения пользователей."""

    def __init__(self, user, message):
        self._user = user
        self._message = message

    def send(self):
        return f"Сообщение от {self._user.name()} отправлено: {self._message}"


if __name__ == "__main__":
    book = Product("Книга", 500)
    ebook = DigitalProduct("E-book", 200)
    fridge = HeavyProduct("Холодильник", 30000, weight_kg=60)

    ivan = User("Иван", "ivan@example.com")
    admin = Admin("Admin", "admin@example.com")

    cart = Cart()
    for product in (book, ebook, fridge):
        cart.add(product)

    print("Сумма корзины:", cart.total())
    print("Доставка по товарам:")
    for product in (book, ebook, fridge):
        print(f"  {product.name}: {product.delivery_cost()}")
    print("Доставка всего:", cart.delivery_total())

    review = Review(ivan, book, 5, "Отличная книга")
    book.add_review(review)
    print("Положительный отзыв:", review.is_positive())
    print("Отзывов у книги:", len(book.reviews()))
    admin.delete_review(book, review)
    print("После удаления администратором:", len(book.reviews()))

    feedback = FeedbackForm(ivan, "Спасибо за магазин")
    print(feedback.send())
