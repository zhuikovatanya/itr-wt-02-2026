from abc import ABC, abstractmethod

from blog.auth_token import AuthToken
from blog.http.request import Request
from blog.user import User


class Authentication(ABC):
    @abstractmethod
    def user(self, request: Request) -> User:
        """Возвращает пользователя запроса или бросает AuthException."""


class PasswordAuthentication(Authentication, ABC):
    """Аутентификация по логину и паролю."""


class TokenAuthentication(Authentication, ABC):
    """Аутентификация по токену."""

    @abstractmethod
    def authenticate(self, request: Request) -> tuple[AuthToken, User]:
        """Проверяет действительность токена и загружает его владельца."""

    def user(self, request: Request) -> User:
        return self.authenticate(request)[1]
