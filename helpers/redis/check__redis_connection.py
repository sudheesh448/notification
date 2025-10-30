from helpers.redis.redis_clients import redis_client_db0
from redis.exceptions import AuthenticationError, ConnectionError



def is_redis_alive():
    """
    Checks if Redis is alive using environment configuration.

    Returns:
        dict: {'OK': bool, 'message': str, 'details': Optional[str]}
    """
    try:
        if redis_client_db0.ping():
            return
        raise RedisConnectionException(
            message="Redis ping failed.",
            status_code=500
        )
    except AuthenticationError:
        raise RedisConnectionException(
            message="Authentication failed. Invalid Redis password.",
            details="Set REDIS_PASSWORD env variable correctly if Redis is protected.",
            status_code=401,
        )
    except ConnectionError as e:
        raise RedisConnectionException(
            message="Connection error.",
            details=str(e),
            status_code=503,
        )
    except Exception as e:
        raise RedisConnectionException(
            message="Unexpected error.",
            details=str(e),
            status_code=500,
        )
    






class RedisConnectionException(Exception):
    """
    Custom exception for Redis connection or authentication errors.

    Attributes:
        response (dict): Structured response with OK, message, and details.
        status_code (int): HTTP-like status code for error classification.
    """

    def __init__(self, message: str, details: str = None, status_code: int = 500):
        self.response = {
            "OK": False,
            "message": message,
            "details": details,
        }
        self.status_code = status_code
        super().__init__(self.response)