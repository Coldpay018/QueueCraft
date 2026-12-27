from redis_client import r
from scheduler import claim_job, complete_job, fail_job
from tasks import execute_task
import time
import os
import socket

worker_id = f"{socket.gethostname()}-{os.getpid()}"

def execute_next_job():
  result = claim_job(worker_id)

  if not result:
    return False

  job_id, token = result

  job_key = f"qc:job:{job_id}"
  job = r.hgetall(job_key)

  print(f"Worker {worker_id} started {job_id}")

  try:
     
    task_result = execute_task(job)

  except Exception as e:
    print(f"Job {job_id} failed: {e}")

    if not fail_job(job_id, token):  
       print("Failure update rejected")

    return True

  if complete_job(job_id, token, task_result):
     print(f"Worker {worker_id} completed {job_id}")
  else:
     print(f"Completion rejected for {job_id}")

  return True


def worker_loop():
    while True:
        if not execute_next_job():
            time.sleep(0.1)


if __name__ == "__main__":
    print(f"Worker {worker_id} is running")
    worker_loop()