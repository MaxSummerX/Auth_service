from bcrypt import checkpw, gensalt, hashpw


def hash_password(password: str) -> str:
    """Хэширует пароль с использованием bcrypt."""
    salt = gensalt(rounds=12)
    hashed_pwd = hashpw(password.encode("utf-8"), salt)
    result: str = hashed_pwd.decode("utf-8")
    return result


def verify_password(password: str, hashed_password: str) -> bool:
    """Проверяет пароль на соответствие хэшу."""
    hashed_bytes = hashed_password.encode("utf-8")
    password_bytes = password.encode("utf-8")
    is_valid: bool = checkpw(password_bytes, hashed_bytes)
    return is_valid
