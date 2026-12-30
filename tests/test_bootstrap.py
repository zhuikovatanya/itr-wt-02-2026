import logging
from logging.handlers import RotatingFileHandler
from wsgiref.util import setup_testing_defaults

import pytest

import bootstrap


@pytest.fixture
def isolated_logger(monkeypatch, tmp_path):
    monkeypatch.setattr(bootstrap, "BASE_DIR", tmp_path)
    for name in ("LOG_TO_FILES", "LOG_TO_CONSOLE", "LOG_LEVEL"):
        monkeypatch.delenv(name, raising=False)

    yield

    logger = logging.getLogger("blog")
    for handler in logger.handlers[:]:
        handler.close()
        logger.removeHandler(handler)
    logger.setLevel(logging.NOTSET)


@pytest.mark.parametrize(
    ("value", "expected"),
    [("1", True), ("true", True), ("YES", True), ("0", False), ("", False), ("off", False)],
)
def test_env_flag(monkeypatch, value, expected):
    monkeypatch.setenv("BLOG_TEST_FLAG", value)
    assert bootstrap.env_flag("BLOG_TEST_FLAG") is expected


def test_env_flag_defaults_to_false(monkeypatch):
    monkeypatch.delenv("BLOG_TEST_FLAG", raising=False)
    assert bootstrap.env_flag("BLOG_TEST_FLAG") is False


def test_build_logger_separates_levels(monkeypatch, tmp_path, isolated_logger):
    monkeypatch.setenv("LOG_TO_FILES", "1")
    logger = bootstrap.build_logger()
    logger.info("example information")
    logger.error("example failure")
    normal = (tmp_path / "logs/blog.log").read_text(encoding="utf-8")
    errors = (tmp_path / "logs/blog.error.log").read_text(encoding="utf-8")

    assert "example information" in normal and "example information" not in errors
    assert "example failure" in errors and "example failure" not in normal


def test_build_logger_without_flags_uses_null_handler(isolated_logger):
    logger = bootstrap.build_logger()
    assert len(logger.handlers) == 1
    assert isinstance(logger.handlers[0], logging.NullHandler)


@pytest.mark.parametrize(("level", "expected"), [("WARNING", False), ("iNfO", True)])
def test_build_logger_respects_log_level(monkeypatch, tmp_path, isolated_logger, level, expected):
    monkeypatch.setenv("LOG_TO_FILES", "1")
    monkeypatch.setenv("LOG_LEVEL", level)
    bootstrap.build_logger().info("filtered information")
    log = (tmp_path / "logs/blog.log").read_text(encoding="utf-8")
    assert ("filtered information" in log) is expected


def test_build_logger_rejects_bad_log_level(monkeypatch, isolated_logger):
    monkeypatch.setenv("LOG_LEVEL", "loud")
    with pytest.raises(ValueError, match="LOG_LEVEL"):
        bootstrap.build_logger()


def test_both_files_rotate(monkeypatch, tmp_path, isolated_logger):
    monkeypatch.setenv("LOG_TO_FILES", "1")
    monkeypatch.setattr(bootstrap, "LOG_MAX_BYTES", 200)
    monkeypatch.setattr(bootstrap, "LOG_BACKUP_COUNT", 2)
    logger = bootstrap.build_logger()
    assert all(isinstance(handler, RotatingFileHandler) for handler in logger.handlers)
    for index in range(20):
        logger.info("Информация %d", index)
        logger.error("Ошибка %d", index)

    for name in ("blog.log", "blog.error.log"):
        assert (tmp_path / "logs" / f"{name}.1").is_file()
        assert (tmp_path / "logs" / f"{name}.2").is_file()
        assert not (tmp_path / "logs" / f"{name}.3").exists()


def test_build_logger_closes_existing_handlers(monkeypatch, isolated_logger):
    monkeypatch.setenv("LOG_TO_FILES", "1")
    old_handlers = list(bootstrap.build_logger().handlers)
    bootstrap.build_logger()
    assert all(handler.stream is None for handler in old_handlers)


@pytest.mark.parametrize(
    ("method", "path", "status"), [("GET", "/nope", "404"), ("POST", "/users/create", "400")]
)
def test_request_wrapper_logs_response_without_altering_it(
    monkeypatch, tmp_path, isolated_logger, method, path, status
):
    from http_server import log_requests

    monkeypatch.setenv("LOG_TO_FILES", "1")
    logger = bootstrap.build_logger()
    expected_status = f"{status} Example"
    headers = [("Content-Type", "text/plain")]
    body = [b"response"]

    def app(environ, start_response):
        start_response(expected_status, headers)
        return body

    started = []

    def start_response(status, headers, exc_info=None):
        started.append((status, headers))

    environ = {}
    setup_testing_defaults(environ)
    environ.update(REQUEST_METHOD=method, PATH_INFO=path)
    assert log_requests(app, logger)(environ, start_response) is body
    assert started == [(expected_status, headers)]
    log = (tmp_path / "logs/blog.log").read_text(encoding="utf-8")
    assert f"{method} {path} {status}" in log
