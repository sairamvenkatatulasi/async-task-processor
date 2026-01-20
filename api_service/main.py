import uuid
import json
import redis
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os

app = FastAPI()

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    decode_responses=True
)

TASK_QUEUE = os.getenv("TASK_QUEUE", "task_queue")

class TaskRequest(BaseModel):
    task_type: str
    parameters: dict

@app.post("/tasks", status_code=202)
def submit_task(task: TaskRequest):
    task_id = str(uuid.uuid4())

    task_payload = {
        "task_id": task_id,
        "task_type": task.task_type,
        "parameters": task.parameters,
        "retries": 0
    }

    # Save metadata
    redis_client.hset(f"task:{task_id}", mapping={
        "status": "PENDING"
    })

    # Push to Redis queue
    redis_client.rpush(TASK_QUEUE, json.dumps(task_payload))

    return {
        "task_id": task_id,
        "status": "PENDING"
    }

@app.get("/tasks/{task_id}")
def get_task(task_id: str):
    task_data = redis_client.hgetall(f"task:{task_id}")

    if not task_data:
        raise HTTPException(status_code=404, detail="Task not found")

    return {
        "task_id": task_id,
        **task_data
    }
