import requests
import time

BASE_URL = "http://127.0.0.1:8000"
NUM_JOBS = 20

job_ids = []

start_time = time.perf_counter()

# Submit jobs
for i in range(NUM_JOBS):

    job = {
        "name": f"Benchmark Job {i + 1}",
        "task_type": "prime_count",
        "priority": 3,
        "duration": 60,
        "limit": 1000000
    }

    response = requests.post(
        f"{BASE_URL}/jobs",
        json=job,
        timeout=10
    )

    response.raise_for_status()

    job_ids.append(response.json()["job_id"])

print(f"Submitted {NUM_JOBS} jobs")

# Wait for all benchmark jobs to finish
while True:

    completed = 0
    failed = 0

    for job_id in job_ids:

        response = requests.get(
            f"{BASE_URL}/jobs/{job_id}",
            timeout=10
        )

        response.raise_for_status()

        job = response.json()

        if job["status"] == "completed":
            completed += 1

        elif job["status"] == "failed":
            failed += 1

    print(f"Completed: {completed}/{NUM_JOBS}")

    if failed > 0:
        raise RuntimeError("Benchmark job failed")

    if completed == NUM_JOBS:
        break

    time.sleep(0.5)

end_time = time.perf_counter()

elapsed = end_time - start_time
throughput = NUM_JOBS / elapsed

print("\n--- Benchmark Results ---")
print(f"Total jobs: {NUM_JOBS}")
print(f"Total time: {elapsed:.2f} seconds")
print(f"Throughput: {throughput:.2f} jobs/sec")