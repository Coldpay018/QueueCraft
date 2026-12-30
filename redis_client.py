import redis
import os

redis_url = os.getenv("REDIS_URL")

if redis_url:
    r = redis.Redis.from_url(
        redis_url,
        decode_responses=True
    )
else:
    r = redis.Redis(
        host=os.getenv("REDIS_HOST", "localhost"),
        port=int(os.getenv("REDIS_PORT", "6379")),
        decode_responses=True
    )