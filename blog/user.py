import hashlib
import hmac
import os
from dataclasses import dataclass, field

from blog.person.name import Name
from blog.uuid import UUID


@dataclass(frozen=True)
class User:
    uuid: UUID
    username: str
    hashed_password: str = field(repr=False)
    name: Name

    @staticmethod
    def _hash(password: str) -> str:
        n, r, p = 2**14, 8, 1
        salt = os.urandom(16)
        digest = hashlib.scrypt(password.encode(), salt=salt, n=n, r=r, p=p, dklen=64)
        return f"scrypt${n}${r}${p}${salt.hex()}${digest.hex()}"

    @classmethod
    def create_from(cls, username: str, password: str, name: Name) -> "User":
        uuid = UUID.random()
        return cls(uuid, username, cls._hash(password), name)

    def check_password(self, password: str) -> bool:
        try:
            scheme, n_raw, r_raw, p_raw, salt_hex, digest_hex = self.hashed_password.split("$")
            n, r, p = int(n_raw), int(r_raw), int(p_raw)
            # Интерпретируем только поддерживаемый профиль, а не произвольную стоимость из БД.
            if scheme != "scrypt" or (n, r, p) != (2**14, 8, 1):
                return False
            salt, expected = bytes.fromhex(salt_hex), bytes.fromhex(digest_hex)
            if len(salt) != 16 or len(expected) != 64:
                return False
            actual = hashlib.scrypt(password.encode(), salt=salt, n=n, r=r, p=p, dklen=64)
        except ValueError:
            return False
        return hmac.compare_digest(expected, actual)

    def __str__(self) -> str:
        return f"Пользователь {self.username}: {self.name}"
