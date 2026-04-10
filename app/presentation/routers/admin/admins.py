from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from loguru import logger

from app.application.exceptions.permission import PermissionNotFoundException
from app.application.exceptions.role import (
    RoleAlreadyExistsException,
    RoleNotFoundException,
)
from app.application.schemas.permission import (
    PermissionCreate,
    PermissionDetailResponse,
    PermissionResponse,
)
from app.application.schemas.role import RoleCreate, RoleResponse
from app.application.services.admin_service import AdminService
from app.domain.models.user import User
from app.presentation.dependencies import get_admin_service, require_admin


router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get(
    "/roles",
    status_code=status.HTTP_200_OK,
    summary="Получить все роли",
)
async def get_all_roles(
    current_user: User = Depends(require_admin),
    admin_service: AdminService = Depends(get_admin_service),
) -> list[RoleResponse]:
    """
    Получает список всех ролей.

    **Возможные ошибки:**
    - `403` — недостаточно прав
    """
    logger.info("Получение списка ролей пользователем {}", current_user.id)
    return await admin_service.get_all_roles()


@router.post(
    "/roles",
    status_code=status.HTTP_201_CREATED,
    summary="Создать роль",
)
async def create_role(
    data: RoleCreate,
    current_user: User = Depends(require_admin),
    admin_service: AdminService = Depends(get_admin_service),
) -> RoleResponse:
    """
    Создаёт новую роль.

    **Возможные ошибки:**
    - `403` — недостаточно прав
    - `409` — роль с таким именем уже существует
    """
    logger.info("Создание роли '{}' пользователем {}", data.role_name, current_user.id)
    try:
        return await admin_service.create_role(data)
    except RoleAlreadyExistsException as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e),
        ) from None
    except Exception as e:
        logger.error("Ошибка при создании роли: {}", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from None


@router.delete(
    "/roles/{role_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить роль",
)
async def delete_role(
    role_id: UUID,
    current_user: User = Depends(require_admin),
    admin_service: AdminService = Depends(get_admin_service),
) -> None:
    """
    Удаляет роль.

    **Возможные ошибки:**
    - `403` — недостаточно прав
    - `404` — роль не найдена
    """
    logger.info("Удаление роли {} пользователем {}", role_id, current_user.id)
    try:
        await admin_service.delete_role(role_id)
    except RoleNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from None
    except Exception as e:
        logger.error("Ошибка при удалении роли {}: {}", role_id, e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from None


@router.get(
    "/permissions",
    status_code=status.HTTP_200_OK,
    summary="Получить все права",
)
async def get_all_permissions(
    current_user: User = Depends(require_admin),
    admin_service: AdminService = Depends(get_admin_service),
) -> list[PermissionDetailResponse]:
    """
    Получает список всех прав доступа.

    **Возможные ошибки:**
    - `403` — недостаточно прав
    """
    logger.info("Получение списка разрешений пользователем {}", current_user.id)
    return await admin_service.get_all_permissions()


@router.get(
    "/permissions/role/{role_id}",
    status_code=status.HTTP_200_OK,
    summary="Получить права роли",
)
async def get_permissions_by_role(
    role_id: UUID,
    current_user: User = Depends(require_admin),
    admin_service: AdminService = Depends(get_admin_service),
) -> list[PermissionDetailResponse]:
    """
    Получает права доступа для конкретной роли.

    **Возможные ошибки:**
    - `403` — недостаточно прав
    - `404` — роль не найдена
    """
    logger.info(
        "Получение разрешений для роли {} пользователем {}", role_id, current_user.id
    )
    try:
        return await admin_service.get_permissions_by_role(role_id)
    except RoleNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from None
    except Exception as e:
        logger.error("Ошибка при получении разрешений для роли {}: {}", role_id, e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from None


@router.post(
    "/permissions",
    status_code=status.HTTP_201_CREATED,
    summary="Создать право доступа",
)
async def create_permission(
    data: PermissionCreate,
    current_user: User = Depends(require_admin),
    admin_service: AdminService = Depends(get_admin_service),
) -> PermissionResponse:
    """
    Создаёт новое право доступа.

    **Возможные ошибки:**
    - `403` — недостаточно прав
    - `404` — роль не найдена
    """
    logger.info(
        "Создание разрешения (роль={}, ресурс={}, действие={}) пользователем {}",
        data.role_id,
        data.resource_id,
        data.action,
        current_user.id,
    )
    try:
        return await admin_service.create_permission(data)
    except RoleNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from None
    except Exception as e:
        logger.error("Ошибка при создании разрешения: {}", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from None


@router.delete(
    "/permissions/{permission_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить право доступа",
)
async def delete_permission(
    permission_id: UUID,
    current_user: User = Depends(require_admin),
    admin_service: AdminService = Depends(get_admin_service),
) -> None:
    """
    Удаляет право доступа.

    **Возможные ошибки:**
    - `403` — недостаточно прав
    - `404` — разрешение не найдено
    """
    logger.info(
        "Удаление разрешения {} пользователем {}", permission_id, current_user.id
    )
    try:
        await admin_service.delete_permission(permission_id)
    except PermissionNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from None
    except Exception as e:
        logger.error("Ошибка при удалении разрешения {}: {}", permission_id, e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from None
