import os
from celery import Celery

REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')

celery_app = Celery(
    'worker',
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=[
        'tasks.celery_task',      # all tasks live here
    ]
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,          # hard kill after 30 min
    task_soft_time_limit=25 * 60,     # soft signal at 25 min
    worker_prefetch_multiplier=1,     # one task at a time per worker
    task_acks_late=True,              # ack only after task completes
    result_expires=3600,              # results kept 1 hour
)

# Register task names for discoverability
celery_app.conf.task_routes = {
    'research':         {'queue': 'default'},
    'market_research':  {'queue': 'default'},
    'maintenance_flow': {'queue': 'maintenance'},
}