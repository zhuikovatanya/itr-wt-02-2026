# Домашнее задание к уроку 6. Ответы

Код: папка `project/`. Тесты: `python -m pytest -q`, 31 тест проходит. Покрытие `blog.http.response`, `delete_user.py`, `find_by_username.py`: 100%.

## Задача 1. DELETE /users/delete?username=…

Файлы:
- `project/blog/http/actions/users/delete_user.py`: действие `DeleteUser`. Находит пользователя по имени, затем удаляет его по `uuid`.
- `project/http_server.py`: маршрут `"DELETE": {"/users/delete": DeleteUser(users_repository)}`.
- `project/blog/repositories/users/interface.py`, `in_memory.py`, `sqlite.py`: добавлен метод `delete(uuid)`. В SQLite он выполняет `DELETE ... WHERE uuid = :uuid` с параметром, делает `commit()` и бросает `UserNotFoundException` при `rowcount == 0`.
- `project/tests/http/actions/users/test_delete_user.py`: три теста (успех, не найден, нет параметра) через `make_request`.

Ожидаемые ответы:
- `DELETE /users/delete?username=ivan` возвращает 200 и `{"success": true, "data": {}}`;
- повторный запрос возвращает 404 и `User not found: ivan`;
- без параметра возвращается 400 и `No such query param in the request: username`.

Проверка через curl (`python http_server.py`, затем запрос `DELETE /users/delete?username=ivan`) даёт указанные выше ответы. То, что после удаления `GET /users/show` не находит пользователя, дополнительно покрыто тестом через `get_by_username`.

## Задача 2. Тест http_server.application с поддельным start_response

Файл: `project/tests/http/test_http_server.py`.

Тест вызывает `application(environ, start_response)` напрямую. `environ` собирается через `setup_testing_defaults`, а `start_response` запоминает статус и заголовки. Проверяются:
- неизвестный маршрут: `404 Not Found`, тело `{"success": false, "reason": "Route not found: GET /nothing"}`, заголовок `Content-Type: application/json; charset=utf-8`;
- неправильный метод: `405 Method Not Allowed` и заголовок `Allow: GET`;
- неизвестный путь с любым методом: 404.

Побочный эффект импорта `http_server`: при импорте модуля выполняется `sqlite3.connect(Path(__file__).parent / "blog.sqlite")` и создаётся `SqliteUsersRepository` на реальной базе. Поэтому тест использует настоящий файл `blog.sqlite`, а маршруты, которые ходят в базу, связаны с общим состоянием, и тесты влияют друг на друга.

Способ изоляции: вынести сборку маршрутов в функцию `build_application(users_repository)`, которая возвращает WSGI-приложение. В `__main__` вызывать её с настоящим репозиторием, а в тестах передавать `InMemoryUsersRepository`. Тогда импорт не открывает файл, а каждый тест получает чистое состояние.

## Задача 3. Ответ 405

Выбран способ: передавать дополнительные заголовки через аргумент `headers` в `ErrorResponse`. Класс `Response` берёт их из атрибута `extra_headers` и добавляет в `start_response`.

Обоснование: заголовки относятся к конкретному ответу и не требуют глобального состояния. Альтернатива с отдельным классом `MethodNotAllowedResponse` заставила бы дублировать формат ошибки.

Логика в `application`: если путь есть в таблице маршрутов у других методов, возвращается 405 с `Allow`, перечисляющим допустимые методы через запятую и по алфавиту. Иначе возвращается 404.

Тесты `test_it_returns_405_with_allow_header_for_wrong_method` и `test_it_returns_404_for_unknown_path_with_any_method` покрывают оба случая.

Проверка через curl (`curl -i -X POST "http://localhost:8000/users/show?username=ivan"`) возвращает `405 Method Not Allowed` и заголовок `Allow: GET`.

## Дополнительно

Дополнительные пункты (валидация типов в `json_body_field`, общий текст в ответе 500) помечены в задании как «по желанию» и в этой версии не включались.
