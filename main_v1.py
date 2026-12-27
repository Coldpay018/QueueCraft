from fastapi import FastAPI
from pydantic import BaseModel, Field
from itertools import count
from contextlib import asynccontextmanager
import uuid
import heapq
import time
import threading

@asynccontextmanager
async def lifespan(app: FastAPI):
  for i in range(3):
    worker = threading.Thread(
      target = worker_loop,
      daemon = True
    )
    worker.start()

  yield 

app = FastAPI(lifespan=lifespan)
jobs = {}
job_queue = []
job_counter = count()
queue_lock = threading.Lock()

class Job(BaseModel):
  name: str = Field(min_length=1, max_length=100)
  priority: int = Field(ge=1, le=5)
  duration: int = Field(gt=0, le=60)

@app.get("/")
def home():
  return {"message":"Welcome to QueueCraft!"}

@app.get("/health")
def health():
  return {
    "status":"running",
    "project":"QueueCraft"
  }

@app.post("/jobs", status_code=201)
def create_job(job: Job):
  job_id = str(uuid.uuid4())

  with queue_lock:
    jobs[job_id]={
      "name": job.name,
      "priority": job.priority,
      "duration": job.duration,
      "status":"pending"
    }

    heapq.heappush(job_queue, (job.priority, next(job_counter), job_id))

  return {
    "job_id": job_id,
    "status": "pending"
  }

@app.get("/jobs")
def retrieve_jobs():
  with queue_lock:
    return {
      job_id: details.copy()
      for job_id, details in jobs.items()
    }

@app.get("/queue")
def retrieve_job_queue():
  with queue_lock:
    return job_queue.copy()

def execute_next_job():
  with queue_lock:
    if not job_queue:
      return

    priority, sequence, job_id = heapq.heappop(job_queue)
    jobs[job_id]["status"] = "running"
    duration = jobs[job_id]["duration"]

  time.sleep(duration)

  with queue_lock:
    jobs[job_id]["status"] = "completed"

def worker_loop():
  while True:
    execute_next_job()
    time.sleep(0.1)

