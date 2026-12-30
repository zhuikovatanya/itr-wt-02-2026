import json
from wsgiref.util import setup_testing_defaults

from http_server import application


def call_application(method: str, path: str, query: str = "") -> tuple[str, list[tuple[str, str]], bytes]:
    """Вызвать application напрямую с поддельным start_response и вернуть статус, заголовки и тело."""
    captured: dict[str, object] = {}

    def start_response(status: str, headers: list[tuple[str, str]]) -> None:
        captured["status"] = status
        captured["headers"] = headers

    environ: dict[str, object] = {
        "REQUEST_METHOD": method,
        "PATH_INFO": path,
        "QUERY_STRING": query,
        "CONTENT_LENGTH": "0",
    }
    setup_testing_defaults(environ)

    body = b"".join(application(environ, start_response))
    return captured["status"], captured["headers"], body


def test_it_returns_404_for_unknown_route() -> None:
    status, headers, body = call_application("GET", "/nothing")

    assert status == "404 Not Found"
    assert json.loads(body) == {"success": False, "reason": "Route not found: GET /nothing"}
    assert ("Content-Type", "application/json; charset=utf-8") in headers


def test_it_returns_405_with_allow_header_for_wrong_method() -> None:
    status, headers, body = call_application("POST", "/users/show", query="username=ivan")

    assert status == "405 Method Not Allowed"
    assert ("Allow", "GET") in headers
    assert json.loads(body)["success"] is False


def test_it_returns_404_for_unknown_path_with_any_method() -> None:
    status, _, _ = call_application("PUT", "/nothing/at/all")

    assert status == "404 Not Found"
