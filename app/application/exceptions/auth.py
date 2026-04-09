class InvalidCredentialsException(Exception):
    """Неверный email или пароль."""


class TokenExpiredException(Exception):
    """Refresh токен истёк."""


class InvalidTokenException(Exception):
    """Невалидный токен."""


class WrongTokenTypeException(Exception):
    """Передан не refresh токен."""
