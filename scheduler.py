from redis_client import r
import uuid

def claim_job(worker_id):
  token = str(uuid.uuid4())

  job_id = r.eval(
    CLAIM_SCRIPT,
    2,
    "qc:job_queue",
    "qc:processing",
    worker_id,
    token
  )

  if not job_id:
    return None

  return job_id, token

CLAIM_SCRIPT = """
local result = redis.call("ZRANGE", KEYS[1], 0, 0, "WITHSCORES")

if #result == 0 then
  return nil
end

local job_id = result[1]
local score = result[2]

local job_key = "qc:job:" .. job_id

local duration = tonumber(redis.call("HGET", job_key, "duration"))

local now = tonumber(redis.call("TIME")[1])
local deadline = now + duration + 10

redis.call("ZREM", KEYS[1], job_id)

redis.call("ZADD", KEYS[2], deadline, job_id)

redis.call("HSET", job_key,
    "status", "running",
    "score", score,
    "worker_id", ARGV[1],
    "execution_token", ARGV[2]
)

return job_id
"""

def complete_job(job_id,token, task_result):
  result = r.eval(
    COMPLETE_SCRIPT,
    1,
    "qc:processing",
    job_id,
    token,
    str(task_result)
  )

  return result == 1

COMPLETE_SCRIPT = """
local job_key = "qc:job:" .. ARGV[1]
local current_token = redis.call("HGET", job_key, "execution_token"
)

local status = redis.call("HGET", job_key, "status")

if current_token ~= ARGV[2] or status ~="running" then
  return 0
end

redis.call("HSET", job_key, "status", "completed", "result", ARGV[3])

redis.call("ZREM", KEYS[1], ARGV[1])

redis.call("HDEL", job_key, "execution_token")

return 1
"""

RECOVER_SCRIPT = """
local now = tonumber(redis.call("TIME")[1])

local expired_jobs = redis.call(
    "ZRANGEBYSCORE", KEYS[1], "-inf", now
)

local recovered = 0

for _, job_id in ipairs(expired_jobs) do

    local job_key = "qc:job:" .. job_id

    local retries = tonumber(
        redis.call("HGET", job_key, "retry_count") or "0"
    )

    local max_retries = tonumber(
        redis.call("HGET", job_key, "max_retries") or "3"
    )

    redis.call("ZREM", KEYS[1], job_id)

    redis.call("HDEL", job_key,
        "worker_id", "execution_token"
    )

    if retries >= max_retries then

        redis.call("HSET", job_key,
            "status", "failed"
        )

    else

        retries = retries + 1

        local delay = 2 ^ retries
        local retry_at = now + delay

        redis.call("HSET", job_key,
            "status", "delayed",
            "retry_count", retries
        )

        redis.call("ZADD", KEYS[2], retry_at, job_id)

        recovered = recovered + 1
    end
end

return recovered
"""

def recover_jobs():
  return r.eval(
    RECOVER_SCRIPT,
    2,
    "qc:processing",
    "qc:delayed"
  )

PROMOTE_SCRIPT = """
local now = tonumber(redis.call("TIME")[1])

local ready_jobs = redis.call("ZRANGEBYSCORE", KEYS[1], "-inf", now)

local promoted = 0

for _, job_id in ipairs(ready_jobs) do
  
  local job_key = "qc:job:" .. job_id
  local score = redis.call("HGET", job_key, "score")
  
  if score then 
    redis.call("ZREM", KEYS[1], job_id)
    
    redis.call("HSET", job_key, "status", "pending")
    
    redis.call("ZADD", KEYS[2], score, job_id)
    
    promoted = promoted + 1
  end
end

return promoted
"""

def promote_jobs():
  return r.eval(
    PROMOTE_SCRIPT,
    2,
    "qc:delayed",
    "qc:job_queue"
  )

FAIL_SCRIPT = """
local job_id = ARGV[1]
local job_key = "qc:job:" .. job_id

local current_token = redis.call(
  "HGET", job_key, "execution_token"
)

local status = redis.call("HGET", job_key, "status")

if current_token ~= ARGV[2] or status ~= "running" then
  return 0
end

local retries = tonumber(
  redis.call("HGET", job_key, "retry_count") or "0"
)

local max_retries = tonumber(
  redis.call("HGET", job_key, "max_retries") or "3"
)

local now = tonumber(redis.call("TIME")[1])

redis.call("ZREM", KEYS[1], job_id)

redis.call("HDEL", job_key, "worker_id", "execution_token"
)

if retries >= max_retries then
  redis.call("HSET", job_key, "status", "failed")
else
  retries = retries + 1

  local retry_at = now + (2 ^ retries)

  redis.call("HSET", job_key, "status", "delayed", "retry_count", retries
  )

  redis.call("ZADD", KEYS[2], retry_at, job_id)

end

return 1
"""

def fail_job(job_id, token):
  result = r.eval(
    FAIL_SCRIPT,
    2,
    "qc:processing",
    "qc:delayed",
    job_id,
    token
  )

  return result == 1

