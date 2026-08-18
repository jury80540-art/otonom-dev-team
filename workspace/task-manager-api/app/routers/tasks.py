from fastapi import APIRouter, HTTPException, status

from app.models import Task, TaskCreate
from app.store import store

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate) -> Task:
    return store.create(payload.title)


@router.get("", response_model=list[Task], status_code=status.HTTP_200_OK)
def list_tasks() -> list[Task]:
    return store.list_all()


@router.post("/{task_id}/complete", response_model=Task, status_code=status.HTTP_200_OK)
def complete_task(task_id: str) -> Task:
    task = store.complete(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Görev bulunamadı: {task_id}")
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: str) -> None:
    deleted = store.delete(task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Görev bulunamadı: {task_id}")
