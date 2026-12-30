from blog.person.name import Name
from blog.user import User


def make_user() -> User:
    return User.create_from("ivan", "secret", Name("Ivan", "Ivanov"))


def test_it_does_not_store_plain_password() -> None:
    user = make_user()

    assert user.hashed_password != "secret"
    scheme, n, r, p, salt, digest = user.hashed_password.split("$")
    assert (scheme, n, r, p) == ("scrypt", "16384", "8", "1")
    assert len(bytes.fromhex(salt)) == 16
    assert len(bytes.fromhex(digest)) == 64


def test_it_checks_password() -> None:
    user = make_user()

    assert user.check_password("secret") is True
    assert user.check_password("wrong") is False


def test_it_gives_different_hashes_for_same_password_of_different_users() -> None:
    assert make_user().hashed_password != make_user().hashed_password


def test_it_hides_password_hash_in_repr() -> None:
    user = make_user()

    assert user.hashed_password not in repr(user)


def test_salt_not_derived_from_username_or_uuid() -> None:
    first = make_user().hashed_password.split("$")
    second = make_user().hashed_password.split("$")
    assert first[4] != second[4]
    assert first[5] != second[5]


def test_password_with_damaged_or_old_hash_is_rejected() -> None:
    from dataclasses import replace

    user = make_user()
    for stored in ("", "a" * 64, user.hashed_password.replace("16384", "999999999")):
        assert not replace(user, hashed_password=stored).check_password("secret")
