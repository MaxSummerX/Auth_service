class UserNotFoundException(Exception):
    """Пользователь не найден в базе данных."""


class EmailAlreadyExistsException(Exception):
    """Email уже занят другим пользователем."""
