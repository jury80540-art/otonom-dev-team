import uuid
from typing import Dict, List, Optional

from app.models import Task


class TaskStore:
    def __init__(self) -> None:
        self._tasks: Dict[str, Task] = {}

    def create(self, title: str) -> Task:
        task_id = str(uuid.uuid4())
        task = Task(id=task_id, title=title, completed=False)
        self._tasks[task_id] = task
        return task

    def list_all(self) -> List[Task]:
        return list(self._tasks.values())

    def get(self, task_id: str) -> Optional[Task]:
        return self._tasks.get(task_id)

    def complete(self, task_id: str) -> Optional[Task]:
        task = self._tasks.get(task_id)
        if task is None:
            return None
        if not task.completed:
            task.completed = True
        return task

    def delete(self, task_id: str) -> bool:
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False


store = TaskStore()
