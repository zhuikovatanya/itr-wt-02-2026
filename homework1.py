"""Дополнительные упражнения к уроку 1: BankAccount, иерархия Shape, Library и Book."""


class BankAccount:
    """Банковский счёт с владельцем и балансом, который не может быть отрицательным."""

    def __init__(self, owner, balance=0):
        self.owner = owner
        self._balance = 0
        self.balance = balance

    @property
    def balance(self):
        return self._balance

    @balance.setter
    def balance(self, value):
        if value < 0:
            raise ValueError("Balance cannot be negative")
        self._balance = value

    def deposit(self, amount):
        self.balance = self._balance + amount

    def withdraw(self, amount):
        self.balance = self._balance - amount


class Shape:
    """Базовая фигура: площадь должна вычислять каждый наследник."""

    def area(self):
        raise NotImplementedError("Subclasses must implement area()")


class Circle(Shape):
    """Круг с радиусом."""

    PI = 3.14

    def __init__(self, radius):
        self.radius = radius

    def area(self):
        return self.PI * self.radius ** 2


class Rectangle(Shape):
    """Прямоугольник с шириной и высотой."""

    def __init__(self, width, height):
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height


class Book:
    """Книга с названием и автором."""

    def __init__(self, title, author):
        self.title = title
        self.author = author


class Library:
    """Библиотека, которая хранит книги в собственном списке."""

    def __init__(self):
        self._books = []

    def add_book(self, book):
        if not isinstance(book, Book):
            raise TypeError("Only Book instances can be added to the library")
        self._books.append(book)

    def find_by_author(self, author):
        return [book for book in self._books if book.author == author]

    def count(self):
        return len(self._books)


if __name__ == "__main__":
    acc = BankAccount("Анна", 100)
    print("Баланс:", acc.balance)
    try:
        acc.balance = -5
    except ValueError as error:
        print("Ошибка:", error)
    print("Баланс после ошибки:", acc.balance)
    acc.deposit(50)
    print("После deposit(50):", acc.balance)
    try:
        acc.withdraw(500)
    except ValueError as error:
        print("Ошибка:", error)

    print("Площадь круга:", round(Circle(2).area(), 2))
    print("Площадь прямоугольника:", Rectangle(3, 4).area())
    for shape in (Circle(1), Rectangle(2, 5)):
        print(shape.area())
    try:
        Shape().area()
    except NotImplementedError as error:
        print("Ошибка:", error)
    print(isinstance(Circle(1), Shape), isinstance(Rectangle(2, 5), Shape))

    lib1 = Library()
    lib2 = Library()
    lib1.add_book(Book("Мастер и Маргарита", "Булгаков"))
    print("Книг в lib1:", lib1.count(), "в lib2:", lib2.count())
    print(lib1.find_by_author("Булгаков")[0].title)
    print("Нет книг у автора:", lib1.find_by_author("Толстой"))
    try:
        lib1.add_book("не книга")
    except TypeError as error:
        print("Ошибка:", error)
