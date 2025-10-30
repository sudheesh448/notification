from celery import Celery
from helpers.redis.redis_clients import celery_broker_default_db
from celery_schedule import beat_schedule
from log_config import setup_logging

# -------------------- Default Celery App --------------------
app = Celery(
    'celery_schedule',
    broker=celery_broker_default_db,
    backend=celery_broker_default_db,
    include=['celery_task']
)

app.conf.update(
    broker_transport_options={'visibility_timeout': 3600},
    timezone='UTC',
    enable_utc=True,
    beat_schedule=beat_schedule,
    task_default_queue = 'log_manager_queue',
    result_expires = '3600',
    worker_hijack_root_logger=False
)

app.conf.task_routes = {
    #format for add queue specific tasks
    # 'celery_task.instance_metrics_aggregation_15minutes': {'queue': 'hm-v3-aggregations'},
}


setup_logging()
if __name__ == '__main__':
    app.start()


#commands for running celery beat and worker
#celery -A celery beat --loglevel=info 
#celery -A celery worker --loglevel=INFO -Q hm-opti-que






