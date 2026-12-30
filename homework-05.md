# Домашнее задание к уроку 5. Ответы

Код: папка `project/`. Запуск тестов: `python -m pytest -q`. Покрытие: `python -m pytest --cov=blog.commands --cov=blog.repositories.users.in_memory --cov-report=term-missing`.

## Задача 1. Три теста для InMemoryUsersRepository

Файл: `project/tests/repositories/users/test_in_memory_users_repository.py`.

Тесты:
- `test_it_saves_user_and_finds_it_by_uuid`
- `test_it_finds_user_by_username`
- `test_it_raises_when_user_is_not_found_by_username`
- `test_it_raises_when_user_is_not_found_by_uuid`

Все тесты в структуре Arrange–Act–Assert. Комментарий к тексту исключения объяснён в файле.

Покрытие `blog.repositories.users.in_memory`: 100%.

Тесты намеренно ломались в `in_memory.py` (возврат `None` вместо исключения в `get_by_username`) — в этот момент `test_it_raises_when_user_is_not_found_by_username` падал, после возврата исходного кода тест снова проходил.

## Задача 2. Arguments.get(name, default=None)

Файлы: `project/blog/commands/arguments.py`, `project/tests/commands/test_arguments.py`.

Реализация:
- если аргумента нет и `default` не передан, бросается `ArgumentException`;
- если аргумента нет и `default` передан, возвращается `default`;
- если аргумент есть, возвращается его значение, `default` игнорируется.

Чтобы отличить «`default` не передан» от `default=None`, используется сентинел `_MISSING`. Сигнатура `get(name, default=_MISSING) -> str | None`.

Тесты добавлены: `test_it_returns_default_when_argument_is_absent`, `test_it_returns_argument_value_instead_of_default_when_present`, `test_it_keeps_zero_from_argv_and_skips_empty_value` (проверяет `n=0` и `e=`).

До добавления `default` тесты падали с `ArgumentException: No such argument: some_key`; после реализации весь набор проходит.

Примечание: в репозитории исключение называется `ArgumentException`, а не `ArgumentsException` из текста задания. Использовано имя из репозитория.

## Задача 3. Покрытие blog/commands — 100%

`pytest --cov=blog.commands --cov-report=term-missing` показывает 100% для `blog/commands/arguments.py` и `blog/commands/create_user_command.py`, включая новую ветку `default`.

Добавлен тест `test_it_does_not_save_anything_when_user_is_duplicate`: тестовый двойник `ExistingUserRepository` сообщает, что пользователь уже есть, и тест проверяет, что `saved` пуст.

Строка, которую 100% покрытие не защищает: `if self._user_exists(username):` в `create_user_command.py`. Она выполняется и в тесте дубликата, и в тесте обычного сохранения. Покрытие фиксирует только факт выполнения строки. Если инвертировать условие, покрытие останется 100%, а ошибку поймают лишь тесты, которые проверяют результат: тест дубликата перестанет получать `CommandException`, а тест сохранения перестанет видеть пользователя в `saved`.

## Дополнительно

Тест запуска `cli.py` как подпроцесса не написан (пункт по желанию).
