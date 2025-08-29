import os
from celery import Celery
from django.conf import settings

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'warehouse.settings')

app = Celery('warehouse')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks(lambda: settings.INSTALLED_APPS)

# Celery Beat Schedule
app.conf.beat_schedule = {
    'update-inventory-metrics': {
        'task': 'analytics.tasks.update_inventory_metrics',
        'schedule': 3600.0,  # Every hour
    },
    'update-sales-metrics': {
        'task': 'analytics.tasks.update_sales_metrics',
        'schedule': 3600.0,  # Every hour
    },
    'check-low-stock': {
        'task': 'inventory.tasks.check_low_stock',
        'schedule': 1800.0,  # Every 30 minutes
    },
    'check-expiring-items': {
        'task': 'inventory.tasks.check_expiring_items',
        'schedule': 86400.0,  # Daily
    },
    'generate-daily-reports': {
        'task': 'analytics.tasks.generate_daily_reports',
        'schedule': 86400.0,  # Daily at midnight
    },
    'cleanup-old-data': {
        'task': 'analytics.tasks.cleanup_old_data',
        'schedule': 604800.0,  # Weekly
    },
    'update-supplier-metrics': {
        'task': 'analytics.tasks.update_supplier_metrics',
        'schedule': 86400.0,  # Daily
    },
    'process-order-notifications': {
        'task': 'orders.tasks.process_order_notifications',
        'schedule': 300.0,  # Every 5 minutes
    },
}

# Celery configuration
app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
    broker_connection_retry_on_startup=True,
    result_expires=3600,  # 1 hour
    result_backend_transport_options={
        'master_name': "mymaster",
        'visibility_timeout': 3600,
    },
)

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
