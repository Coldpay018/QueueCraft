from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Literal
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
import uuid
from redis_client import r
from fastapi import Depends
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import os
import secrets

security = HTTPBasic(auto_error=False)

def authenticate(
    credentials: HTTPBasicCredentials | None = Depends(security)
):
    password = os.getenv("DEMO_PASSWORD")

    if not password:
        if os.getenv("RAILWAY_ENVIRONMENT"):
            raise HTTPException(
                status_code=503,
                detail="Authentication not configured"
            )
        return

    if (
        credentials is None
        or credentials.username != "demo"
        or not secrets.compare_digest(
            credentials.password.encode(),
            password.encode()
        )
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"}
        )

app = FastAPI(dependencies=[Depends(authenticate)])
BASE_DIR = Path(__file__).resolve().parent

app.mount(
  "/static",
  StaticFiles(directory=BASE_DIR / "static"),
  name="static"
)

class Job(BaseModel):
  name: str = Field(min_length=1, max_length=100)
  priority: int = Field(ge=1, le=5)
  duration: int = Field(gt=0, le=60)
  failure_probability: float = Field(default=0.0, ge=0, le=1)

  task_type: Literal["simulation", "prime_count"] = "simulation"

  limit: int = Field(default=100000, ge=2, le=1000000)

@app.get("/")
def home():
  return FileResponse(BASE_DIR / "static" / "index.html")

@app.get("/health")
def health():
  return {
    "status":"running",
    "project":"QueueCraft"
  }

@app.post("/jobs", status_code=201)
def create_job(job: Job):
  job_id = str(uuid.uuid4())

  sequence = r.incr(f"qc:job_counter:{job.priority}")

  if(sequence>=1_000_000):
    raise HTTPException(
      status_code=503,
      detail="Scheduler capacity reached"
    )

  score = job.priority * 1_000_000 + sequence

  with r.pipeline(transaction=True) as pipe:
    pipe.hset(f"qc:job:{job_id}",mapping={
      "name": job.name,
      "priority": job.priority,
      "duration": job.duration,
      "failure_probability": job.failure_probability,
      "task_type": job.task_type,
      "limit": job.limit,
      "status":"pending",
      "retry_count": 0,
      "max_retries": 3,
    })

    pipe.zadd("qc:job_queue", {job_id:score})

    pipe.execute()

  return {
    "job_id": job_id,
    "status": "pending"
  }

@app.get("/queue")
def retrieve_job_queue():
  return r.zrange("qc:job_queue",0,-1,withscores=True)

@app.get("/jobs/{job_id}")
def retrieve_job(job_id:str):
  job = r.hgetall(f"qc:job:{job_id}")

  if not job: 
    raise HTTPException(
      status_code=404,
      detail="Job not found"
    )

  return job

@app.get("/processing")
def retrieve_processing_set():
  return r.zrange("qc:processing",0,-1,withscores=True)

@app.get("/delayed")
def retrieve_delayed_set():
  return r.zrange("qc:delayed",0,-1,withscores=True)

@app.get("/jobs")
def retrieve_all_jobs():
    jobs = []

    for key in r.scan_iter(match="qc:job:*"):
        job = r.hgetall(key)

        if not job:
            continue

        job["job_id"] = key.split(":")[-1]

        jobs.append(job)

    return jobs







