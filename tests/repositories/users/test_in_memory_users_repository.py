import pytest

from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID


def make_user(username: str = "ivan") -> User:
    return User(UUID.random(), username, Name("Иван", "Иванов"))


def test_it_saves_user_and_finds_it_by_uuid() -> None:
    repository = InMemoryUsersRepository()
    user = make_user()

    repository.save(user)

    assert repository.get(user.uuid) == user


def test_it_raises_when_user_is_not_found_by_uuid() -> None:
    repository = InMemoryUsersRepository()
    missing = UUID.random()

    with pytest.raises(UserNotFoundException, match="User not found"):
        repository.get(missing)


def test_it_finds_user_by_username() -> None:
    repository = InMemoryUsersRepository()
    user = make_user("anna")
    repository.save(user)

    found = repository.get_by_username("anna")

    assert found == user


def test_it_raises_when_user_is_not_found_by_username() -> None:
    repository = InMemoryUsersRepository()

    # Текст сообщения здесь можно не экранировать: в шаблоне нет спецсимволов regex,
    # а строка "User not found: ..." содержит только буквы, двоеточие и пробелы.
    with pytest.raises(UserNotFoundException, match="User not found: nobody"):
        repository.get_by_username("nobody")
