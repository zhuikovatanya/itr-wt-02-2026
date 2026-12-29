"""Форма обратной связи."""


class FeedbackForm:
    """Форма, через которую пользователь отправляет сообщение."""

    def __init__(self, user, message):
        self._user = user
        self._message = message

    def send(self):
        return f"Сообщение от {self._user.name()} отправлено: {self._message}"
