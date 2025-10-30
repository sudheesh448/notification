from datetime import timedelta


beat_schedule = {
    'monitor_db_connections': {
        'task': 'celery_task.monitor_db_connection_statistics',
        'schedule': timedelta(seconds=5),
    },
    'terminate_db_connections': {
        'task': 'celery_task.terminate_db_connections',
        'schedule': timedelta(seconds=30),
    },
    
}