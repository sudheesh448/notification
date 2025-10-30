# tasks.py

import asyncio
from celeryconfig import app
from celery.signals import worker_ready

from helpers.data_base.db_connection import track_all_postgres_connections,terminate_idle_connections


@app.task
def monitor_db_connection_statistics():
    track_all_postgres_connections()

@app.task
def terminate_db_connections():
    terminate_idle_connections()



    
