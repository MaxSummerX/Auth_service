class RoleNotFoundException(Exception):
    """Роль не найдена в базе данных."""


class RoleAlreadyExistsException(Exception):
    """Роль с таким именем уже существует."""
