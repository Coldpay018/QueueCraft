import subprocess
import sys
import time

processes = []

try:
    for script in ["worker.py", "worker.py", "recovery.py"]:
        process = subprocess.Popen(
            [sys.executable, "-u", script]
        )
        processes.append(process)

    while True:
        for process in processes:
            if process.poll() is not None:
                raise RuntimeError("Background process stopped")

        time.sleep(1)

finally:
    for process in processes:
        process.terminate()

    for process in processes:
        process.wait()