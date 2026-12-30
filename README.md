# QueueCraft

A distributed, fault-tolerant priority job scheduling system
built using Python, FastAPI, Redis and Docker.

QueueCraft demonstrates asynchronous task processing,
parallel execution, atomic state transitions and automatic
failure recovery.

## Live Demo

[Access QueueCraft](https://queuecraft-production.up.railway.app/)

The deployed application is password-protected.
Demo access is available upon request.

Hosted on Railway's free plan.
Availability may vary depending on resource usage.

## Dashboard

![QueueCraft Dashboard](screenshots/dashboard.png)

## Features

- Priority-based job scheduling with FIFO tie-breaking
- Independent worker processes
- Atomic Redis operations using Lua scripting
- Execution token-based ownership verification
- Automatic worker crash recovery
- Task failure handling with exponential backoff
- Bounded retries
- Redis persistence using AOF and Docker volumes
- Simulation and CPU-bound prime counting tasks
- Live monitoring dashboard
- Docker Compose-based containerization


## Tech Stack

- Python
- FastAPI
- Redis
- Lua
- Docker and Docker Compose
- HTML, CSS and JavaScript

## System Architecture

```mermaid
flowchart TD
    A[Frontend Dashboard] <--> B[FastAPI]
    B <--> C[Redis]
    C <--> D[Worker 1]
    C <--> E[Worker 2]
    C <--> F[Recovery Service]
    C --> G[Persistent Docker Volume]
```

## Job Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Running
    Running --> Completed: Success
    Running --> Delayed: Failure or timeout
    Delayed --> Pending: Backoff expires
    Running --> Failed: Retry limit exhausted
```

## Scheduling Design

QueueCraft uses three Redis sorted sets:

| Queue | Score |
|---|---|
| Pending | Priority and sequence number |
| Processing | Execution deadline |
| Delayed | Next retry timestamp |

Lua scripts ensure that related scheduling operations
execute atomically without interference from other clients.

Execution tokens prevent outdated workers from overwriting
the state or results of reassigned jobs.

Failed jobs are retried after delays of 2, 4 and 8 seconds,
with a maximum of four execution attempts.

## Performance Benchmark

Workload: 20 prime counting jobs, each counting primes
up to 1,000,000.

| Workers | Completion Time | Throughput | Speedup |
|---|---|---|---|
| 1 | 98.36s | 0.20 jobs/s | 1.00x |
| 2 | 42.34s | 0.47 jobs/s | 2.32x |
| 4 | 18.47s | 1.08 jobs/s | 5.33x |

The initial local benchmark showed an 81.22% reduction
in end-to-end workload completion time.

These are preliminary single-run measurements.
Repeated trials are required to validate the observed
superlinear speedup.

## Getting Started

### Prerequisites

- Docker Desktop or Docker Engine with Compose
- Git

### Installation

```bash
git clone https://github.com/Coldpay018/QueueCraft.git
cd QueueCraft
docker volume create queuecraft-data
docker compose up --build --scale worker=2
```

Open the dashboard:

http://localhost:8000

API documentation:

http://localhost:8000/docs

### Scale Workers

```bash
docker compose up -d --scale worker=4
```

### Stop the Application

```bash
docker compose down
```

## Project Structure

- main.py - REST API and request validation
- scheduler.py - Atomic scheduling and state management
- worker.py - Task execution
- recovery.py - Crash recovery and delayed job promotion
- tasks.py - Task implementations
- redis_client.py - Redis connection configuration
- benchmark.py - Performance benchmarking
- static/ - Frontend dashboard

## Known Limitations

- Redis remains a single point of failure.
- Duplicate task execution is possible after lease expiry.
- Execution tokens protect stored results but do not
  guarantee exactly-once execution.
- Dashboard polling and full job retrieval are not
  optimized for large-scale workloads.
- Strict FIFO ordering under concurrent submissions
  is not guaranteed.
- Recent writes may be lost during a sudden Redis crash.

## Future Improvements

- Redis replication and automatic failover
- Worker heartbeats and lease renewal
- WebSocket-based dashboard updates
- API authentication and rate limiting
- Pagination and efficient statistics retrieval
- Improved priority ordering for concurrent submissions