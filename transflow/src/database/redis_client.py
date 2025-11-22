import os
import redis.asyncio as aioredis

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
_r = None

def get_redis():
    global _r
    if _r is None:
        _r = aioredis.from_url(REDIS_URL, decode_responses=True)
    return _r
