from scheduler import recover_jobs, promote_jobs
import time

if __name__ == "__main__":
  print("Recovery service started")

  while True:
    recovered = recover_jobs()
    promoted = promote_jobs()

    if recovered > 0:
      print(f"Scheduled {recovered} job(s) for retry")

    if promoted > 0:
      print(f"Promoted {promoted} job(s) to pending queue")

    time.sleep(2)
