from tasks import execute_task

job = {
  "task_type": "prime_count",
  "limit": "10000000"
}

result = execute_task(job)

print(result)