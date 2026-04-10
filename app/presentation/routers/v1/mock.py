from fastapi import APIRouter, Depends, status

from app.domain.models.user import User
from app.presentation.dependencies import require_permission


router = APIRouter(prefix="/mock", tags=["Mock"])


@router.get(
    "/documents",
    summary="Получить список документов",
)
async def get_documents(
    current_user: User = Depends(require_permission("documents", "read")),
) -> list[dict]:
    """Документы. Требует право read на documents."""
    return [
        {"id": 1, "title": "Документ 1", "content": "Содержимое документа 1"},
        {"id": 2, "title": "Документ 2", "content": "Содержимое документа 2"},
        {"id": 3, "title": "Документ 3", "content": "Содержимое документа 3"},
    ]


@router.post(
    "/documents",
    summary="Создать документ",
    status_code=status.HTTP_201_CREATED,
)
async def create_document(
    current_user: User = Depends(require_permission("documents", "write")),
) -> dict:
    """Создание документа. Требует право write на documents."""
    return {"id": 4, "title": "Новый документ", "content": "Создан успешно"}


@router.get(
    "/tasks",
    summary="Получить список задач",
)
async def get_tasks(
    current_user: User = Depends(require_permission("tasks", "read")),
) -> list[dict]:
    """Задачи. Требует право read на tasks."""
    return [
        {"id": 1, "title": "Задача 1", "status": "in_progress"},
        {"id": 2, "title": "Задача 2", "status": "done"},
    ]


@router.post(
    "/tasks",
    summary="Создать задачу",
    status_code=status.HTTP_201_CREATED,
)
async def create_task(
    current_user: User = Depends(require_permission("tasks", "write")),
) -> dict:
    """Создание задачи. Требует право write на tasks."""
    return {"id": 3, "title": "Новая задача", "status": "new"}


@router.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить задачу",
)
async def delete_task(
    task_id: int,
    current_user: User = Depends(require_permission("tasks", "delete")),
) -> None:
    """Удаление задачи. Требует право delete на tasks."""
    pass
