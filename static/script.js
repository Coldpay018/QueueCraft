async function checkHealth() {
  const statusElement = document.getElementById("system-status");

  try{
    const response = await fetch("/health");

    if(!response.ok){
      throw new Error("Health check failed");
    }

    const data = await response.json();

    statusElement.textContent = 
      "API Status: " + data.status;
    
    statusElement.style.color = "#22c55e";
  } catch(error) {
    statusElement.textContent = "API Unavailable";

    statusElement.style.color = "#ef4444";
  }
}

checkHealth();

const taskType = document.getElementById("task-type");

const simulationFields =
    document.getElementById("simulation-fields");

const primeFields =
    document.getElementById("prime-fields");

function updateTaskFields() {
    const isSimulation = taskType.value === "simulation";

    simulationFields.hidden = !isSimulation;
    primeFields.hidden = isSimulation;
}

taskType.addEventListener("change", updateTaskFields);

updateTaskFields();

const jobForm = document.getElementById("job-form");

jobForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const statusElement =
        document.getElementById("submission-status");

    const submitButton =
        jobForm.querySelector("button[type='submit']");

    const job = {
        name: document.getElementById("name").value,
        task_type: taskType.value,
        priority: Number(document.getElementById("priority").value),
        duration: Number(document.getElementById("duration").value)
    };

    if (job.task_type === "simulation") {
        job.failure_probability = Number(
            document.getElementById("failure-probability").value
        );
    } else {
        job.limit = Number(
            document.getElementById("limit").value
        );
    }

    submitButton.disabled = true;
    statusElement.textContent = "Submitting job...";

    try {
        const response = await fetch("/jobs", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(job)
        });

        if (!response.ok) {
            throw new Error("Job submission failed");
        }

        const data = await response.json();

        statusElement.textContent =
            "Job submitted successfully! ID: " + data.job_id;

        statusElement.style.color = "#22c55e";

    } catch (error) {
        statusElement.textContent = error.message;
        statusElement.style.color = "#ef4444";

    } finally {
        submitButton.disabled = false;
    }
});

function updateStats(jobs) {

    const counts = {
        pending: 0,
        running: 0,
        delayed: 0,
        completed: 0,
        failed: 0
    };

    for (const job of jobs) {
        if (Object.hasOwn(counts, job.status)) {
            counts[job.status]++;
        }
    }

    document.getElementById("total-count").textContent =
        jobs.length;

    for (const status in counts) {
        document.getElementById(`${status}-count`).textContent =
            counts[status];
    }
}

async function loadJobs() {
    const tableBody = document.getElementById("jobs-body");

    const monitorStatus =
        document.getElementById("monitor-status");

    try {
        const response = await fetch("/jobs");

        if (!response.ok) {
            throw new Error("Unable to retrieve jobs");
        }

        const jobs = await response.json();
        updateStats(jobs);

        tableBody.replaceChildren();

        for (const job of jobs) {
            const row = document.createElement("tr");

            const values = [
                job.name,
                job.task_type || "simulation",
                job.priority,
                job.status,
                job.retry_count || "0",
                job.result ?? "—"
            ];

            values.forEach((value, index) => {
                const cell = document.createElement("td");

                cell.textContent = value;

                if (index === 3) {
                    cell.classList.add(
                        "job-status",
                        job.status
                    );
                }

                row.appendChild(cell);
            });

            tableBody.appendChild(row);
        }

        monitorStatus.textContent =
            "Total jobs: " + jobs.length;

    } catch (error) {
        monitorStatus.textContent =
            "Unable to refresh jobs. Displayed data may be outdated.";
    }
}



loadJobs();

setInterval(loadJobs, 2000);

async function loadQueues() {
    const queueStatus =
        document.getElementById("queue-status");

    try {
        const responses = await Promise.all([
            fetch("/queue"),
            fetch("/processing"),
            fetch("/delayed")
        ]);

        if (responses.some(response => !response.ok)) {
            throw new Error("Queue retrieval failed");
        }

        const [pending, processing, delayed] =
            await Promise.all(
                responses.map(response => response.json())
            );

        renderQueue("pending-queue", pending, false);
        renderQueue("processing-queue", processing, true);
        renderQueue("delayed-queue", delayed, true);

        queueStatus.textContent = "";

    } catch (error) {
        queueStatus.textContent =
            "Unable to refresh queues. Data may be outdated.";
    }
}

function renderQueue(elementId, jobs, isTimestamp) {
    const container = document.getElementById(elementId);

    container.replaceChildren();

    if (jobs.length === 0) {
        container.textContent = "Queue empty";
        return;
    }

    for (const [jobId, score] of jobs) {
        const entry = document.createElement("div");

        entry.className = "queue-entry";

        const idElement = document.createElement("div");

        idElement.textContent = "Job: " + jobId.slice(0, 8);

        const scoreElement = document.createElement("small");

        if (isTimestamp) {
            scoreElement.textContent =
                new Date(score * 1000).toLocaleTimeString();
        } else {
            scoreElement.textContent = "Score: " + score;
        }

        entry.appendChild(idElement);
        entry.appendChild(scoreElement);

        container.appendChild(entry);
    }
}

loadQueues();

setInterval(loadQueues, 2000);

