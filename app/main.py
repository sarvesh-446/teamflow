from fastapi import FastAPI
from pydantic import BaseModel, Field
import itertools
from typing import Literal

app = FastAPI(title="TeamFlow")
id_generator = itertools.count(start=1)


class TaskCreate(BaseModel):
    title: str = Field(min_length=1,max_length=50)
    description: str | None = None
    
class Task(TaskCreate):
    task_id: int
    status: Literal["todo","in_progress","done"] = "todo"


task_list: list[Task] = []

@app.post("/tasks",status_code=201,response_model=Task)
async def create_task(task: TaskCreate):
    task_id = next(id_generator)
    new_task = Task(task_id=task_id,**task.model_dump())
    task_list.append(new_task)
    print(task_list)
    return new_task


@app.get("/health")
async def health_check():
    return {"status": "ok"}