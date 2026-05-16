import redis.asyncio as redis
from app.config import Config

redis_client = redis.from_url(Config.REDIS_URL, decode_responses=True)

class RateLimiter:
    @staticmethod
    async def check_limit(user_id: int, action: str, limit: int, period: int = 60) -> bool:
        key = f"rate:{user_id}:{action}"
        current = await redis_client.incr(key)
        if current == 1:
            await redis_client.expire(key, period)
        return current <= limit
