"""Точка запуска магазина: использует классы из пакета shop."""

from shop import product as products_module
from shop.cart import Cart as ShoppingCart
from shop.feedback import FeedbackForm
from shop.product import DigitalProduct, HeavyProduct, StandardProduct
from shop.review import Review
from shop.user import Admin, User


def main():
    book = StandardProduct("Книга", 500)
    ebook = DigitalProduct("E-book", 200)
    fridge = HeavyProduct("Холодильник", 30000, weight_kg=60)

    ivan = User("Иван", "ivan@example.com")
    admin = Admin("Admin", "admin@example.com")

    cart = ShoppingCart()
    for item in (book, ebook, fridge):
        cart.add(item)

    print(cart)
    print("Товаров в корзине:", len(cart))
    print("Сумма корзины:", cart.total())
    print("Доставка всего:", cart.delivery_total())

    review = Review(ivan, book, 5, "Отличная книга")
    book.add_review(review)
    print("Положительный отзыв:", review.is_positive())
    admin.delete_review(book, review)
    print("Отзывов после удаления:", len(book.reviews()))

    print(FeedbackForm(ivan, "Спасибо за магазин").send())

    try:
        products_module.Product("абстрактный", 1)
    except TypeError as error:
        print("Нельзя создать абстрактный товар:", error)


if __name__ == "__main__":
    main()
