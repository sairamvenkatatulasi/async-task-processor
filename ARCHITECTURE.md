# Architecture Design Document

## Introduction
This document describes the architecture and design decisions behind the **Scalable Asynchronous Task Processor with Redis**.  
The goal of the system is to handle long-running operations asynchronously while keeping the API responsive, reliable, and scalable.

---

## Design Goals
- Non-blocking API responses
- Asynchronous background processing
- Fault tolerance with retry support
- Controlled concurrency
- Simple, observable, and containerized deployment

---

## High-Level Architecture
The system follows a **producer–consumer** pattern:

- **API Service (Producer)**  
  Accepts task requests and enqueues them into Redis.
- **Worker Service (Consumer)**  
  Consumes tasks from Redis and processes them asynchronously.
- **Redis**  
  Acts as both the message broker and the task metadata store.

All components run as independent services coordinated via Docker Compose.

---

## System Components

### 1. API Service
**Responsibilities**
- Validate incoming task requests
- Generate unique `task_id`
- Store initial task metadata
- Enqueue tasks into Redis
- Expose task status retrieval endpoints

**Key Characteristics**
- Lightweight and stateless
- Does not perform any long-running work
- Returns `202 Accepted` immediately after task submission

This ensures high responsiveness and prevents request timeouts.

---

### 2. Redis (Message Broker & Metadata Store)
Redis is used for:
- **Task Queue**: `task_queue`
- **Retry Queue**: `retry_queue`
- **Task Metadata**: Redis hashes (`task:{task_id}`)

**Why Redis Lists?**
- Simple FIFO queue semantics
- Supports blocking operations (`BLPOP`)
- Avoids busy-waiting and unnecessary CPU usage
- Sufficient for single-worker or limited-scale systems

---

### 3. Worker Service
**Responsibilities**
- Continuously listen for new tasks from Redis
- Update task state transitions
- Execute long-running operations
- Handle failures and retries
- Perform graceful shutdown

**Concurrency Model**
- Uses a thread pool (`ThreadPoolExecutor`)
- Maximum concurrent tasks controlled via environment variable
- Prevents resource exhaustion while allowing parallel processing

---

## Task Lifecycle
Each task follows a clearly defined lifecycle:

