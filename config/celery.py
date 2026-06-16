import os

from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('monitoramento')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

app.conf.beat_schedule = {
    'collect-all-router-metrics': {
        'task': 'metrics.tasks.collect_all_metrics',
        'schedule': float(os.getenv('METRICS_INTERVAL', '60')),
    },
}
