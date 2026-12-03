from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app import service
from app.models import Todo, TodoCreate

router = APIRouter(prefix="/api")


def get_today() -> date:
    return date.today()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/todos")
def list_todos(
    overdue: bool = False, today: date = Depends(get_today)
) -> list[Todo]:
    return service.list_todos(today=today, overdue_only=overdue)


@router.post("/todos", status_code=status.HTTP_201_CREATED)
def create_todo(todo: TodoCreate, today: date = Depends(get_today)) -> Todo:
    return service.create_todo(todo, today=today)


@router.patch("/todos/{id}/complete")
def complete_todo(id: int, today: date = Depends(get_today)) -> Todo:
    try:
        return service.complete_todo(id, today=today)
    except service.TodoNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.delete("/todos/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(id: int) -> Response:
    try:
        service.delete_todo(id)
    except service.TodoNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return Response(status_code=status.HTTP_204_NO_CONTENT)
