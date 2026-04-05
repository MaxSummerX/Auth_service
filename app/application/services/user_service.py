from uuid import UUID

from app.application.exceptions.user import UserNotFoundException
from app.application.schemas.user import UserResponseBase, UserUpdateProfile
from app.domain.repositories.users import IUserRepository


class UserService:
    def __init__(self, repo: IUserRepository):
        """Сервис для управления профилями пользователей."""
        self.repo = repo

    async def get_user_profile(self, user_id: UUID) -> UserResponseBase:
        """Получить профиль пользователя."""
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise UserNotFoundException("User not found")
        return UserResponseBase.model_validate(user)

    async def update_user_profile(
        self, user_id: UUID, user_data: UserUpdateProfile
    ) -> UserResponseBase:
        """Обновить данные профиля пользователя."""
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise UserNotFoundException("User not found")

        update_data = user_data.model_dump(exclude_unset=True, by_alias=False)

        if not update_data:
            return UserResponseBase.model_validate(user)

        for field, value in update_data.items():
            setattr(user, field, value)

        result = await self.repo.save(user)

        return UserResponseBase.model_validate(result)

    async def delete_user(self, user_id: UUID) -> None:
        """Удалить пользователя."""
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise UserNotFoundException("User not found")
        user.is_active = False
        await self.repo.save(user)
