"""Проверка маршрутов через WSGI, DI-контейнер и настоящие таблицы SQLite."""

import io
import json
import sqlite3

import pytest

from blog.uuid import UUID
from init_db import create_schema


@pytest.fixture
def api(monkeypatch, tmp_path):
    monkeypatch.setenv("SQLITE_DB_PATH", str(tmp_path / "blog.sqlite"))
    import http_server
    from bootstrap import build_container

    container = build_container()
    connection = container.get(sqlite3.Connection)
    create_schema(connection)
    monkeypatch.setattr(http_server, "container", container)

    def send(method, path, *, token=None, body=None, query=""):
        raw = json.dumps(body).encode() if body is not None else b""
        environ = {
            "REQUEST_METHOD": method,
            "PATH_INFO": path,
            "QUERY_STRING": query,
            "CONTENT_LENGTH": str(len(raw)),
            "wsgi.input": io.BytesIO(raw),
        }
        if token is not None:
            environ["HTTP_AUTHORIZATION"] = "Bearer " + token
        status = []
        chunks = http_server.application(environ, lambda code, headers: status.append(code))
        return int(status[0].split()[0]), json.loads(b"".join(chunks))

    yield send
    connection.close()


def sign_in(api, name="alice"):
    body = {"username": name, "password": "a pass", "first_name": "A", "last_name": "B"}
    assert api("POST", "/users/create", body=body)[0] == 200
    status, result = api("POST", "/login", body={"username": name, "password": "a pass"})
    assert status == 200
    return result["data"]["token"]


@pytest.fixture
def author_post(api):
    token = sign_in(api)
    status, result = api("POST", "/posts/create", token=token, body={"title": "T", "text": "X"})
    assert status == 200
    return token, "uuid=" + result["data"]["uuid"]


def test_logout_revokes_only_current_session(api):
    token = sign_in(api)
    _, second = api("POST", "/login", body={"username": "alice", "password": "a pass"})
    assert api("POST", "/logout", token=token)[1]["success"] is True
    post = {"title": "T", "text": "X"}
    status, result = api("POST", "/posts/create", token=token, body=post)
    assert status == 401 and result["reason"].startswith("Bad token:")
    assert api("POST", "/posts/create", token=second["data"]["token"], body=post)[0] == 200


@pytest.mark.parametrize("token", [None, "bad"])
def test_logout_requires_valid_token(api, token):
    assert api("POST", "/logout", token=token)[0] == 401


def test_second_logout_is_unauthorized(api):
    token = sign_in(api)
    assert api("POST", "/logout", token=token)[0] == 200
    assert api("POST", "/logout", token=token)[0] == 401


def test_author_can_delete_post_once(api, author_post):
    token, query = author_post
    status, data = api("DELETE", "/posts/delete", token=token, query=query)
    assert status == 200 and data["success"] is True
    assert api("DELETE", "/posts/delete", token=token, query=query)[0] == 404


def test_other_user_cannot_delete_post(api, author_post):
    author, query = author_post
    other = sign_in(api, "bob")
    assert api("DELETE", "/posts/delete", token=other, query=query)[0] == 403
    assert api("DELETE", "/posts/delete", token=author, query=query)[0] == 200


@pytest.mark.parametrize("token", [None, "unknown"])
def test_delete_requires_valid_token(api, author_post, token):
    _, query = author_post
    assert api("DELETE", "/posts/delete", token=token, query=query)[0] == 401


def test_delete_missing_post(api):
    token = sign_in(api)
    assert api("DELETE", "/posts/delete", token=token, query="uuid=" + str(UUID.random()))[0] == 404


@pytest.mark.parametrize("query", ["", "uuid=", "uuid=wrong"])
def test_delete_requires_valid_uuid(api, query):
    assert api("DELETE", "/posts/delete", token=sign_in(api), query=query)[0] == 400


@pytest.mark.parametrize("bad_value", [123, True, [], ""])
@pytest.mark.parametrize(
    "path, field",
    [
        ("/users/create", "username"),
        ("/users/create", "password"),
        ("/users/create", "first_name"),
        ("/users/create", "last_name"),
        ("/login", "username"),
        ("/login", "password"),
        ("/posts/create", "title"),
    ],
)
def test_routes_reject_invalid_string_fields(api, path, field, bad_value):
    body = {
        "username": "bob",
        "password": "pass",
        "first_name": "B",
        "last_name": "C",
        "title": "Test",
        "text": "Body",
        field: bad_value,
    }
    token = sign_in(api) if path == "/posts/create" else None
    status, data = api("POST", path, token=token, body=body)
    assert status == 400
    assert field in data["reason"]
