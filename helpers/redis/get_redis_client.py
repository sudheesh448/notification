import redis
from typing import Optional
from helpers.env_variables import REDIS_HOST,REDIS_PORT,REDIS_PASSWORD



def get_redis_client(
    db: int = 0
) -> redis.Redis:
    """
    Creates and returns a Redis client instance.

    Args:
        host (str): Redis server hostname.
        port (int): Redis server port.
        db (int): Redis database index. Default is 0.
        password (Optional[str]): Password for Redis authentication.

    Returns:
        redis.Redis: Redis client object.
    """
    if REDIS_PASSWORD is None:
        print("Warning: Redis password not provided. Ensure Redis is not password-protected.")
    return redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=db, password=REDIS_PASSWORD)


def build_redis_broker_url(db: int) -> str:
    if REDIS_PASSWORD:
        return f"redis://:{REDIS_PASSWORD}@{REDIS_HOST}:{REDIS_PORT}/{db}"
    return f"redis://{REDIS_HOST}:{REDIS_PORT}/{db}"


def get_strict_redis_client(db: int = 0) -> redis.StrictRedis:
    """
    Creates and returns a StrictRedis client instance.

    Args:
        db (int): Redis database index. Default is 0.

    Returns:
        redis.StrictRedis: Redis client object.
    """
    if REDIS_PASSWORD is None:
        print("Warning: Redis password not provided. Ensure Redis is not password-protected.")

    return redis.StrictRedis(
        host=REDIS_HOST,
        port=REDIS_PORT,
        db=db,
        password=REDIS_PASSWORD,
        decode_responses=True  # Optional: to get str instead of bytes
    )
