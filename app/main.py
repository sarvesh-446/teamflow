from fastapi import FastAPI, HTTPException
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

class TaskUpdate(BaseModel):
    title: str| None =  Field(default= None,min_length=1,max_length=50) 
    description: str | None = None
    status: Literal["todo","in_progress","done"] | None = None


task_list: list[Task] = []

@app.post("/tasks",status_code=201,response_model=Task)
async def create_task(task: TaskCreate):
    task_id = next(id_generator)
    new_task = Task(task_id=task_id,**task.model_dump())
    task_list.append(new_task)
    return new_task

@app.get("/tasks",response_model = list[Task])
async def get_all_tasks():
    return task_list

@app.get("/tasks/{task_id}",response_model=Task)
async def get_task(task_id : int):
    for task in task_list:
        if task.task_id == task_id:
            return task
    raise HTTPException(status_code=404, detail="Task not found")


@app.patch("/tasks/{task_id}", response_model=Task)
async def update_task(task_id: int, update: TaskUpdate):
    updated_fields = update.model_dump(exclude_unset=True)

    if ("title" in updated_fields and updated_fields["title"] is None):
        raise HTTPException(status_code=422, detail="Title cant be Null")
    if ("status" in updated_fields and updated_fields["status"] is None):
        raise HTTPException(status_code=422, detail="status cant be Null")
    for task in task_list:
        if task.task_id == task_id:
            
            for attr, val in updated_fields.items():
                setattr(task,attr,val)

            return task
    raise HTTPException(status_code=404, detail="Task not found")

@app.delete("/tasks/{task_id}",status_code=204)
async def delete_task(task_id: int):
    for task in task_list:
        if task.task_id == task_id:
            task_list.remove(task)
            return
    raise HTTPException(status_code=404, detail="Task not found")

@app.get("/health")
async def health_check():
    return {"status": "ok"}