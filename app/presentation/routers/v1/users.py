from fastapi import APIRouter, Depends, HTTPException, status
from loguru import logger

from app.application.schemas.user import (
    UserResponseBase,
    UserUpdateProfile,
)
from app.application.services.user_service import UserService
from app.domain.models.user import User as UserModel
from app.presentation.dependencies import (
    get_current_user,
    get_user_service,
)


router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/me", status_code=status.HTTP_200_OK, summary="Получить профиль пользователя"
)
async def get_user_profile(
    current_user: UserModel = Depends(get_current_user),
) -> UserResponseBase:
    """Получает профиль текущего пользователя."""
    return UserResponseBase.model_validate(current_user)


@router.patch(
    "/me", status_code=status.HTTP_200_OK, summary="Обновить профиль пользователя"
)
async def update_user_profile(
    user_data: UserUpdateProfile,
    current_user: UserModel = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
) -> UserResponseBase:
    """Обновляет дополнительные данные профиля текущего пользователя."""
    try:
        update_user = await user_service.update_user_profile(current_user.id, user_data)
        return update_user

    except Exception as e:
        logger.error(
            "Ошибка при обновлении профиля пользователя {}: {}", current_user.id, e
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error updating profile",
        ) from None


@router.delete(
    "/me", status_code=status.HTTP_204_NO_CONTENT, summary="Удалить пользователя"
)
async def delete_user_profile(
    current_user: UserModel = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
) -> None:
    """Удаляет текущего пользователя (мягкое удаление)."""
    try:
        await user_service.delete_user(current_user.id)

    except Exception as e:
        logger.error(
            "Ошибка при удалении профиля пользователя {}: {}", current_user.id, e
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error deleting profile",
        ) from None
