import logging
import os
import traceback
import redis
from snowflake import SnowflakeGenerator
from datetime import datetime,timezone
import logging.config
from helpers.redis.redis_clients import logger_redis_client as redis_connection
from helpers.env_variables import NODE_ID,SERVICE_ID



SNOWFLAKE_INSTANCE = NODE_ID + SERVICE_ID

# Initialize Snowflake generator
snowflake_gen = SnowflakeGenerator(SNOWFLAKE_INSTANCE)

# Define custom formatter
class ActivityFormatter(logging.Formatter):
    def format(self, record):
        print("getting call on formatter")
        # Get current time in UTC timezone
        utc_time = datetime.utcnow().replace(tzinfo=timezone.utc)
        # Convert time to ISO format
        formatted_time = utc_time.isoformat()
        # Add snowflake_id and formatted_time to the log message
        record.snowflake_id = next(snowflake_gen)
        return f"{record.snowflake_id}::{formatted_time}::{record.getMessage()}"
    


class SyslogFormatter(logging.Formatter):
    def format(self, record):
        print("getting call on sys log formatter")
        # Get current time in UTC timezone
        utc_time = datetime.utcnow().replace(tzinfo=timezone.utc)
        # Convert time to ISO format
        formatted_time = utc_time.isoformat()
        # Add snowflake_id and formatted_time to the log message
        record.snowflake_id = next(snowflake_gen)
        return f"{record.snowflake_id}::{formatted_time}::system-monitor::{record.getMessage()}"


class CustomFormatter(logging.Formatter):
    def format(self, record):
        utc_time = datetime.utcnow().replace(tzinfo=timezone.utc)
        formatted_time = utc_time.isoformat()
        record.snowflake_id = next(snowflake_gen)
        return f"{record.snowflake_id}::{formatted_time}::{record.getMessage()}"

class CustomErrorFormatter(logging.Formatter):
    def format(self, record):
        record.snowflake_id = next(snowflake_gen)
        record.machine_id = 'YOUR_MACHINE_ID_HERE'
        
        if record.exc_info:
            exc_type, exc_value, exc_traceback = record.exc_info
            stack_trace = ''.join(traceback.format_tb(exc_traceback))
            record.exc_type = exc_type.__name__
            record.exc_message = str(exc_value)
            record.stack_trace = stack_trace
            record.exc_info = None
        else:
            record.exc_type = ''
            record.exc_message = ''
            record.stack_trace = ''
        
        return f"{record.snowflake_id}::{datetime.utcnow().isoformat()}::{record.machine_id}::{record.levelname}\n*****\nException Type: {record.exc_type}\nMessage: {record.exc_message}\nLocation:{record.filename}:{record.lineno} {record.funcName}\nTrace back:{record.stack_trace}\n______\n"

class CustomApplicationlogFormatter(logging.Formatter):
    def format(self, record):
        record.snowflake_id = next(snowflake_gen)
        record.machine_id = 'YOUR_MACHINE_ID_HERE'
        return f"{record.snowflake_id}::{datetime.utcnow().isoformat()}::{record.machine_id}::{record.levelname}::{record.getMessage()}"

class RedisQueueHandler(logging.Handler):
    def emit(self, record):
        try:
            log_entry = self.format(record)
            redis_connection.lpush('activity_logs', log_entry)
        except Exception:
            self.handleError(record)

class RedisSystemLogsQueueHandler(logging.Handler):
    def emit(self, record):
        try:
            print("system log handler get call")
            log_entry = self.format(record)
            redis_connection.lpush('system_logs', log_entry)
        except Exception:
            self.handleError(record)

def setup_logging():
    print("setup loggin got call")
    # Get the directory where this script is located
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Define log file paths
    error_log_path = os.path.join(base_dir, 'logs', 'error_log', 'errors.log')
    application_log_path = os.path.join(base_dir, 'logs', 'application_log', 'application.log')

    # Ensure directories exist
    os.makedirs(os.path.dirname(error_log_path), exist_ok=True)
    os.makedirs(os.path.dirname(application_log_path), exist_ok=True)

    logging_config = {
        'version': 1,
        'disable_existing_loggers': False,
        'formatters': {
            'custom_formatter': {
                '()': CustomFormatter,
            },
            'error_formatter': {
                '()': CustomErrorFormatter,
            },
            'application_formatter': {
                '()': CustomApplicationlogFormatter,
            },
            'syslog_formatter': {
                '()' : SyslogFormatter,
            },
        },
        'handlers': {
            'console': {
                'class': 'logging.StreamHandler',
            },
            'redis_queue': {
                'class': 'log_config.RedisQueueHandler',
                'formatter': 'custom_formatter',
            },
            'sys_log_queue': {
                'class': 'log_config.RedisSystemLogsQueueHandler',
                'formatter': 'syslog_formatter',
            },
            'error_file': {
                'class': 'logging.FileHandler',
                'filename': error_log_path,
                'formatter': 'error_formatter',
            },
            'application_file': {
                'class': 'logging.FileHandler',
                'filename': application_log_path,
                'formatter': 'application_formatter',
            },
        },
        'loggers': {
            'activity_logger': {
                'handlers': ['redis_queue'],
                'level': 'DEBUG',
            },
            'sys_logger':{
                'handlers': ['sys_log_queue'],
                'level': 'DEBUG',
            },
            'error_logger': {
                'handlers': ['error_file'],
                'level': 'WARNING',
                'propagate': False,
            },
            'application_logger': {
                'handlers': ['application_file'],
                'level': 'INFO',
                'propagate': True,
            },
        },
    }
    logging.config.dictConfig(logging_config)

# Set up logging
setup_logging()