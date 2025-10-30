from helpers.redis.get_redis_client import get_redis_client,build_redis_broker_url,get_strict_redis_client
from helpers.env_variables import REDIS_STREAM_DB

DB0=0
DB1=1
DB3=3

redis_client_db0 = get_redis_client(DB0)


redis_client_streaming_lib = get_redis_client(REDIS_STREAM_DB)

celery_broker_default_db = build_redis_broker_url(DB0)

db_metrics_redis_client =get_strict_redis_client(2)
logger_redis_client = get_strict_redis_client(11)
redis_client_gpu_data_cache = get_redis_client(DB3)