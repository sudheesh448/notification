from helpers.env_loder import get_env_variable
from distutils.util import strtobool


DB_USER = get_env_variable("DB_USER")
DB_PASSWORD = get_env_variable("DB_PASSWORD")
DB_HOST = get_env_variable("DB_HOST")
DB_PORT = get_env_variable("DB_PORT")
DB_NAME = get_env_variable("DB_NAME")

REDIS_HOST=get_env_variable("REDIS_HOST")
REDIS_PORT=get_env_variable("REDIS_PORT")
RAW_REDIS_PASSWORD = get_env_variable("REDIS_PASSWORD")

NODE_ID = int(get_env_variable("NODE_ID"))
SERVICE_ID = int(get_env_variable("SERVICE_ID"))

REDIS_PASSWORD =  (
        None
        if RAW_REDIS_PASSWORD is None or RAW_REDIS_PASSWORD.strip().lower() in ("none", "null", "")
        else RAW_REDIS_PASSWORD
    )
REDIS_STREAM_DB = get_env_variable("REDIS_STREAM_DB")

ENABLE_DB_METRICS = (
    str(get_env_variable("ENABLE_DB_METRICS")).strip().lower() in ("true", "1", "yes")
)
ENABLE_DB_CONN_TERMINATE = (
    str(get_env_variable("ENABLE_DB_CONN_TERMINATE")).strip().lower() in ("true", "1", "yes"))
try:
    DB_CONNECTION_LIMIT = int(get_env_variable("DB_CONNECTION_LIMIT", default="100"))
except (ValueError, TypeError):
    DB_CONNECTION_LIMIT = 100



IDENTITY_MANAGEMENT_SERVICE = get_env_variable("IDENTITY_MANAGEMENT_SERVICE")
AUTHENTICATION_IDENTITY_MANAGEMENT = f"{IDENTITY_MANAGEMENT_SERVICE}/auth/authenticate/"
GET_USER_DETAILS = f"{IDENTITY_MANAGEMENT_SERVICE}/auth/services/users/find/"

X_APIKey=get_env_variable("X_APIKey")
X_ServiceName=get_env_variable("X_ServiceName")