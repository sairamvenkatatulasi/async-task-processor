import redis
import json
import time
import random
import os
import threading
from concurrent.futures import ThreadPoolExecutor

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    decode_responses=True
)

TASK_QUEUE = os.getenv("TASK_QUEUE", "task_queue")
RETRY_QUEUE = os.getenv("RETRY_QUEUE", "retry_queue")
MAX_RETRIES = int(os.getenv("MAX_RETRIES", 3))
CONCURRENCY = int(os.getenv("WORKER_CONCURRENCY", 4))

executor = ThreadPoolExecutor(max_workers=CONCURRENCY)

shutdown_event = threading.Event()

def process_task(task):
    task_id = task["task_id"]

    try:
        redis_client.hset(f"task:{task_id}", "status", "PROCESSING")
        time.sleep(5)

        if random.random() < 0.3:
            raise Exception("Simulated failure")

        result = f"Task {task_id} completed successfully"
        redis_client.hset(f"task:{task_id}", mapping={
            "status": "COMPLETED",
            "result": result
        })

    except Exception as e:
        retries = int(task.get("retries", 0)) + 1

        if retries <= MAX_RETRIES:
            task["retries"] = retries
            redis_client.rpush(RETRY_QUEUE, json.dumps(task))
        else:
            redis_client.hset(f"task:{task_id}", mapping={
                "status": "FAILED",
                "error_message": str(e)
            })

def worker_loop():
    while not shutdown_event.is_set():
        _, task_json = redis_client.blpop([TASK_QUEUE, RETRY_QUEUE])
        task = json.loads(task_json)
        executor.submit(process_task, task)

try:
    worker_loop()
except KeyboardInterrupt:
    shutdown_event.set()
    executor.shutdown(wait=True)
