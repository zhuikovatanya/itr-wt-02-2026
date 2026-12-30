"""Проверка delete и get_all для обеих реализаций репозитория."""

import sqlite3

from blog.exceptions import UserNotFoundException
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


def make_repositories():
    connection = sqlite3.connect(":memory:")
    connection.executescript(SCHEMA)
    return {
        "in_memory": InMemoryUsersRepository(),
        "sqlite": SqliteUsersRepository(connection),
    }


def check(name, repository):
    assert repository.get_all() == [], f"{name}: пустой репозиторий должен давать []"

    user = User(UUID.random(), "ivan", Name("Иван", "Иванов"))
    repository.save(user)

    listed = repository.get_all()
    assert listed == [user], f"{name}: get_all должен вернуть сохранённого пользователя"

    listed.clear()
    assert len(repository.get_all()) == 1, f"{name}: изменение списка не должно влиять на репозиторий"

    repository.delete(user.uuid)
    try:
        repository.get(user.uuid)
    except UserNotFoundException:
        pass
    else:
        raise AssertionError(f"{name}: после delete get должен бросать UserNotFoundException")

    try:
        repository.delete(user.uuid)
    except UserNotFoundException:
        pass
    else:
        raise AssertionError(f"{name}: повторный delete должен бросать UserNotFoundException")

    print(f"{name}: все проверки пройдены")


if __name__ == "__main__":
    for repo_name, repo in make_repositories().items():
        check(repo_name, repo)
