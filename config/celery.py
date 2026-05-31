"""
Celery configuration for PDPL Compliance Tool.
"""
import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.production')

app = Celery('pdpl_compliance')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# Scheduled tasks
app.conf.beat_schedule = {
    'check-dsar-deadlines': {
        'task': 'dsar.tasks.check_upcoming_deadlines',
        'schedule': crontab(hour=8, minute=0),  # Daily at 8am Dubai time
    },
    'check-breach-notifications': {
        'task': 'dsar.tasks.check_breach_notification_deadlines',
        'schedule': crontab(minute='*/15'),  # Every 15 minutes
    },
    'check-compliance-reminders': {
        'task': 'compliance.tasks.send_compliance_reminders',
        'schedule': crontab(hour=9, minute=0, day_of_week=1),  # Weekly on Monday
    },
    'cleanup-expired-evidence': {
        'task': 'audit.tasks.cleanup_expired_evidence',
        'schedule': crontab(hour=2, minute=0),  # Daily at 2am
    },
}
