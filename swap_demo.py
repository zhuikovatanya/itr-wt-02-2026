"""Демо: смена реализации репозитория меняет одну строку, остальной код не трогается.

Запуск: python swap_demo.py. Вариант выбирается строкой USERS_BACKEND ниже.
"""

import sqlite3

from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.sqlite import SqliteUsersRepository
from blog.user import User
from blog.uuid import UUID

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    uuid TEXT NOT NULL PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL
);
"""

# Единственная строка, которую меняют при смене реализации.
USERS_BACKEND = "sqlite"  # "memory" или "sqlite"

if USERS_BACKEND == "sqlite":
    connection = sqlite3.connect(":memory:")
    connection.executescript(SCHEMA)
    users_repository = SqliteUsersRepository(connection)
else:
    users_repository = InMemoryUsersRepository()


def main() -> None:
    # Интерфейс UserRepository гарантирует, что save и get_by_username одинаково
    # работают для любой реализации, поэтому код ниже не зависит от выбора.
    users_repository.save(User(UUID.random(), "ivan", Name("Иван", "Иванов")))
    users_repository.save(User(UUID.random(), "anna", Name("Анна", "Смирнова")))
    for username in ("ivan", "anna"):
        user = users_repository.get_by_username(username)
        print(f"{user.username}: {user.name}")


if __name__ == "__main__":
    main()
