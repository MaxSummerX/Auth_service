from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from loguru import logger

from app.application.exceptions.auth import (
    InvalidCredentialsException,
    InvalidTokenException,
    TokenExpiredException,
    WrongTokenTypeException,
)
from app.application.exceptions.user import EmailAlreadyExistsException
from app.application.schemas.auth import LogoutRequest, RefreshRequest, TokenResponse
from app.application.schemas.user import UserRegister, UserResponseBase
from app.application.services.auth_service import AuthService
from app.presentation.dependencies import (
    get_auth_service,
)


router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    summary="Зарегистрировать нового пользователя",
)
async def register_user(
    user: UserRegister,
    auth_service: AuthService = Depends(get_auth_service),
) -> UserResponseBase:
    """
    Регистрирует нового пользователя в системе.

    **Возможные ошибки:**
    - `409` — email уже занят
    """
    logger.info("Попытка регистрации: email={}", user.email)

    try:
        new_user = await auth_service.register(
            email=str(user.email),
            first_name=user.first_name,
            last_name=user.last_name,
            patronymic=user.patronymic,
            password=user.password,
        )
        logger.info("Пользователь успешно зарегистрирован: {}", new_user.id)
        return new_user

    except EmailAlreadyExistsException as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e),
        ) from None

    except Exception as e:
        logger.error("Непредвиденная ошибка при регистрации: {}", e)
        raise HTTPException(status_code=500, detail="Internal server error") from None


@router.post("/login", summary="Получить JWT токен (логин)")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    auth_service: AuthService = Depends(get_auth_service),
) -> TokenResponse:
    """
    Аутентифицирует пользователя по email и паролю. Возвращает JWT токен.

    **Возможные ошибки:**
    - `401` — неверный email или пароль
    """
    logger.info("Попытка входа: email={}", form_data.username)

    try:
        user_id, access_token = await auth_service.authenticate(
            email=form_data.username, password=form_data.password
        )
        logger.info("Пользователь успешно вошёл: {}", user_id)
        return access_token

    except InvalidCredentialsException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        ) from None

    except Exception as e:
        logger.error("Ошибка при входе пользователя {}: {}", form_data.username, e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error during login",
        ) from None


@router.post(
    "/refresh-token", status_code=status.HTTP_200_OK, summary="Обновить access токен"
)
async def refresh_token(
    data: RefreshRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> TokenResponse:
    """
    Обновляет access токен с помощью refresh токена.

    **Возможные ошибки:**
    - `401` — невалидный, просроченный или неверный тип токена
    """
    try:
        return await auth_service.refresh_token(data.refresh_token)

    except (InvalidTokenException, TokenExpiredException, WrongTokenTypeException) as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        ) from None

    except Exception as e:
        logger.error("Ошибка обновления токена: {}", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error refreshing token",
        ) from None


@router.post(
    "/logout", status_code=status.HTTP_204_NO_CONTENT, summary="Выйти из системы"
)
async def logout(
    data: LogoutRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> None:
    """
    Выполняет выход пользователя из системы.

    Отзывает access токен (blacklist) и удаляет refresh токен (whitelist).
    """
    await auth_service.logout(data.access_token, data.refresh_token)
