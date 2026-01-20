# Scalable Asynchronous Task Processor with Redis

## Overview
This project implements a **scalable and fault-tolerant asynchronous background task processing system** using **FastAPI**, **Redis**, and a **separate worker service**.  
The system is designed to handle long-running tasks without blocking API requests, ensuring better performance, responsiveness, and reliability.

---

## Objective
- Accept long-running tasks via an API
- Process tasks asynchronously using Redis as a message broker
- Track task status and results
- Handle failures with retry mechanisms
- Run all components using Docker Compose

---

## Architecture Summary
The system follows a **producer–consumer** architecture:

- **API Service (Producer)**  
  Accepts task requests, generates a task ID, stores initial metadata, and enqueues tasks into Redis.

- **Worker Service (Consumer)**  
  Continuously consumes tasks from Redis and processes them asynchronously with controlled concurrency.

- **Redis**  
  Acts as both the message broker (task queues) and metadata store (task status, results, errors).

### Task Lifecycle
PENDING → PROCESSING → COMPLETED / FAILED

yaml
Copy code

---

## Tech Stack
- **Backend Framework**: FastAPI (Python)
- **Message Broker**: Redis (Lists + BLPOP)
- **Concurrency**: ThreadPoolExecutor
- **Containerization**: Docker, Docker Compose
- **Testing**: Pytest

---

## Project Structure
.
├── docker-compose.yml
├── .env.example
├── README.md
├── ARCHITECTURE.md
├── api_service/
│ ├── Dockerfile
│ ├── main.py
│ ├── requirements.txt
│ └── tests/
│ └── test_api.py
├── worker_service/
│ ├── Dockerfile
│ ├── worker.py
│ ├── requirements.txt
│ └── tests/
│ └── test_worker.py

yaml
Copy code

---

## Setup Instructions

### Prerequisites
- Docker
- Docker Compose

### Run the Application
```bash
docker-compose up --build
This starts:

API Service on http://localhost:8000

Redis on port 6379

Worker Service in the background

API Documentation
Submit a Task
Endpoint

bash
Copy code
POST /tasks
Request Body

json
Copy code
{
  "task_type": "report_generation",
  "parameters": {
    "user_id": "123",
    "period": "monthly"
  }
}
Response (202 Accepted)

json
Copy code
{
  "task_id": "unique-task-id",
  "status": "PENDING"
}
Get Task Status
Endpoint

bash
Copy code
GET /tasks/{task_id}
Response – COMPLETED

json
Copy code
{
  "task_id": "unique-task-id",
  "status": "COMPLETED",
  "result": "Task completed successfully"
}
Response – FAILED

json
Copy code
{
  "task_id": "unique-task-id",
  "status": "FAILED",
  "error_message": "Simulated failure"
}
Redis Usage
Task Queue: Redis List (task_queue)

Retry Queue: Redis List (retry_queue)

Task Metadata: Redis Hashes (task:{task_id})

Blocking operations (BLPOP) are used to avoid busy waiting and unnecessary CPU usage.

Retry Mechanism
Tasks that fail during processing are retried up to a configurable maximum (MAX_RETRIES)

Retries are pushed into a dedicated retry queue

After exceeding the retry limit, the task is marked as FAILED with an error message

Concurrency Management
Worker processes tasks concurrently using a thread pool

Maximum parallel tasks are controlled via:

nginx
Copy code
WORKER_CONCURRENCY
This prevents resource exhaustion while allowing efficient parallel processing.

Graceful Shutdown
Worker stops consuming new tasks on shutdown

Waits for in-progress tasks to complete

Ensures no task is lost during termination

Testing
Unit Tests
bash
Copy code
docker-compose exec api pytest
docker-compose exec worker pytest
Manual Integration Test
bash
Copy code
curl -X POST http://localhost:8000/tasks \
-H "Content-Type: application/json" \
-d '{"task_type":"test","parameters":{}}'
Then poll:

bash
Copy code
curl http://localhost:8000/tasks/<task_id>
Conclusion
This project demonstrates a production-style asynchronous task processing system with:

Decoupled services

Reliable Redis-based queuing

Fault tolerance through retries

Controlled concurrency

Dockerized deployment

It satisfies all the core requirements for building scalable background task processors in modern backend systems.