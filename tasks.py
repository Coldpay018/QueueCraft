import time
import random
import math

def simulation_task(duration, probability):
  time.sleep(duration)

  if random.random() < probability:
    raise RuntimeError("Simulated task failure")

  return "Simulation completed successfully"

def prime_count_task(limit):
  count = 0

  for num in range(2, limit+1):
    is_prime = True

    for divisor in range (2, math.isqrt(num) + 1):
      if num % divisor == 0:
        is_prime = False
        break

    if is_prime:
      count += 1

  return count

def execute_task(job):
  task_type = job.get("task_type","simulation")

  if task_type == "simulation":
    return simulation_task(
      int(job["duration"]),
      float(job.get("failure_probability",0))
    )

  elif task_type == "prime_count":
    return prime_count_task(
      int(job["limit"])
    )

  else:
    raise ValueError("Unsupported task type")