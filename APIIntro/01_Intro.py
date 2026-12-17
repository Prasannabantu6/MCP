from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


app = FastAPI()


class Task(BaseModel):
    title: str
    description: str = ""
    completed: bool = False


tasks: list[dict] = []


@app.get("/tasks")
def list_tasks():
    """Read all tasks."""
    return tasks


@app.post("/tasks")
def create_task(task: Task):
    """Create a task."""
    tasks.append(task.model_dump())
    return tasks[-1]


@app.put("/tasks/{task_id}")
def replace_task(task_id: int, task: Task):
    """Replace a task."""
    if task_id < 0 or task_id >= len(tasks):
        raise HTTPException(status_code=404, detail="Task not found")
    tasks[task_id] = task.model_dump()
    return tasks[task_id]


@app.patch("/tasks/{task_id}")
def update_task(task_id: int, fields: dict):
    """Update part of a task."""
    if task_id < 0 or task_id >= len(tasks):
        raise HTTPException(status_code=404, detail="Task not found")

    allowed_fields = {"title", "description", "completed"}
    unknown_fields = set(fields) - allowed_fields
    if unknown_fields:
        raise HTTPException(status_code=422, detail=f"Unknown fields: {sorted(unknown_fields)}")

    updated_task = Task.model_validate({**tasks[task_id], **fields})
    tasks[task_id] = updated_task.model_dump()
    return tasks[task_id]


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    """Remove a task."""
    if task_id < 0 or task_id >= len(tasks):
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks.pop(task_id)