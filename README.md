# Distributed Task Scheduler

A lightweight, persistent task orchestration engine that supports:

- Task submission via REST API
- Dependency-aware scheduling (DAG)
- Concurrency limits
- Crash recovery
- Persistent storage (SQLite)
- Background worker execution

---

# 1. How to Start the Server

## Prerequisites

- Python 3.9+
- Virtual environment recommended

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/rahul-10/Distributed-Task-Scheduler
cd Distributed-Task-Scheduler
```

---

### 2. Create virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

---

### 3. Create environment configuration

Copy the example environment file:

```bash
cp .env.example .env
```

Then update values inside `.env` as needed:

```
APP_HOST=127.0.0.1
APP_PORT=8000
MAX_CONCURRENT_TASKS=3
LOG_LEVEL=INFO
```

This allows configuration without modifying source code.

---

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

---

### 5. Run the server

```bash
uvicorn main:app --reload
```

Server starts at:

```
http://127.0.0.1:8000
```

Swagger UI:

```
http://127.0.0.1:8000/docs
```

---

# 2. API Endpoints

### Submit Task
```
POST /tasks
```

Example:

```json
{
  "id": "task-A",
  "duration_ms": 5000,
  "dependencies": ["task-B"]
}
```

---

### Get Task Status
```
GET /tasks/{task_id}
```

---

### List All Tasks
```
GET /tasks
```

---

# 3. Design Overview

## Architecture

```
API → Service → Repository → SQLite
           ↓
        Scheduler
           ↓
         Workers
```

### API Layer
- Handles request validation
- Delegates business logic to service layer
- No scheduling logic

### Service Layer
- Validates dependencies
- Enforces business rules
- Delegates persistence to repository

### Repository Layer
- Centralized database access
- Atomic state transitions
- Prevents duplicate execution

### Scheduler
- Background thread
- Polls runnable tasks
- Enforces concurrency limits
- Atomically claims tasks

### Worker
- Executes simulated work
- Marks task COMPLETED or FAILED
- Logs execution metrics

---

# 4. Concurrency Model

The system guarantees:

- A task is executed by at most one worker
- Duplicate execution is prevented

This is enforced using atomic state transitions:

```sql
UPDATE tasks
SET status = 'RUNNING'
WHERE id = ? AND status = 'QUEUED'
```

Only one scheduler instance can successfully claim a task.

Concurrency limit is enforced via:

```python
MAX_CONCURRENT_TASKS
```

The scheduler checks running task count before claiming new tasks.

---

# 5. Dependency Resolution Strategy

Dependencies form a Directed Acyclic Graph (DAG).

A task becomes runnable only if:

> No dependency exists whose status is not COMPLETED.

Implemented using:

```sql
NOT EXISTS (
    SELECT 1
    FROM dependencies d
    JOIN tasks dep ON dep.id = d.depends_on
    WHERE d.task_id = t.id
      AND dep.status != 'COMPLETED'
)
```

This ensures correctness without row duplication or unnecessary aggregation.

---

# 6. Crash Recovery Strategy

On startup:

```sql
UPDATE tasks
SET status = 'QUEUED'
WHERE status = 'RUNNING'
```

This ensures:
- Tasks interrupted by crashes are retried
- No task remains permanently stuck

---

# 7. Technology Choices (Assignment vs Production)

## What Is Good for This Assignment

### SQLite
Chosen because:
- Embedded and lightweight
- No external infrastructure required
- Meets assignment constraints
- Sufficient for single-process orchestration

### Raw SQL
Chosen because:
- Atomic state transitions are explicit
- Concurrency guarantees are transparent
- Minimal abstraction layer
- Keeps focus on scheduler correctness
- Avoids unnecessary complexity

Given the focused scope of this challenge, explicit SQL improves clarity and makes concurrency reasoning straightforward.

---

## What Would Be Used in Production

### Database
Replace SQLite with:
- PostgreSQL or MySQL

Benefits:
- Row-level locking
- High write throughput
- Better concurrency control
- Horizontal scalability

Use:

```sql
SELECT ... FOR UPDATE SKIP LOCKED
```

To allow multiple scheduler instances safely.

---

### ORM Usage
In production systems with:
- Larger domain models
- More complex entities
- Extensive CRUD operations

Using SQLAlchemy (or similar ORM) would be reasonable.

Critical concurrency sections (like task claiming) could still use:
- Explicit transactions
- Raw SQL where needed

ORMs do not prevent safe concurrency — they simply add abstraction. For this assignment, raw SQL was chosen for clarity and simplicity.

---

### Distributed Recovery Strategy
Instead of reset-on-startup:

Introduce:
- `process_started_at`
- `last_heartbeat_at`
- Visibility timeouts

This avoids aggressive re-queuing in distributed environments.

---

# 8. Scaling to 1 Million Tasks per Hour

1M tasks/hour ≈ 278 tasks/sec sustained.

To scale:

### 1. Move to PostgreSQL
Enable row-level locking and parallel schedulers.

### 2. Horizontal Scheduler Scaling
Run multiple stateless scheduler instances.

### 3. Partition Tasks
Partition by:
- Hash(task_id)
- Tenant
- Time bucket

Reduces lock contention.

### 4. Optimize Dependency Tracking
Instead of join-based checks:

Maintain:
```
pending_dependency_count
```

Decrement on completion.
Task runnable when count = 0.

Reduces dependency resolution to O(1).

### 5. Worker Auto-Scaling
Deploy workers in Kubernetes with HPA.
Scale based on:
- Queue depth
- CPU
- Throughput

---

# 9. Logging & Observability

- Structured logging
- Execution duration tracking
- Failure logging
- Global exception handler

In production:
- Metrics (Prometheus)
- Alerting
- Dead-letter queue
- Tracing

---

# 10. Tradeoffs & Intentional Simplicity

This solution prioritizes:

- Deterministic scheduling
- Atomic state transitions
- Minimal dependencies
- Clear layering
- Explicit concurrency control

It intentionally avoids:

- Message brokers
- Distributed locks
- Heavy frameworks
- Over-engineering

The focus is correctness and clarity under the given constraints.

---

# 11. Authentication

Authentication is intentionally omitted in this assignment to keep the focus on concurrency control, dependency management, and crash recovery. 

In production, the service would include JWT or API-key based authentication, and HTTPS enforcement.


# Final Notes

This implementation demonstrates:

- Concurrency safety
- DAG scheduling correctness
- Crash recovery
- Clean modular architecture
- Clear production scaling path
