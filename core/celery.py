import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
app = Celery('core', broker='redis://localhost:6379/0')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# CRITICAL FOR SIGKILL HANDLING
app.conf.task_acks_late = True
app.conf.task_reject_on_worker_lost = True