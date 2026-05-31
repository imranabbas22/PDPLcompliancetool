"""
DSAR utility functions.
"""
from datetime import timedelta
from django.utils import timezone
from app.dsar.models import DataSubjectRequest, DataBreachRecord


def calculate_deadline(date_received):
    """PDPL requires response within 30 calendar days."""
    if date_received:
        return date_received + timedelta(days=30)
    return None


def get_overdue_requests(company):
    """Get all overdue DSARs for a company."""
    now = timezone.now().date()
    return DataSubjectRequest.objects.filter(
        company=company,
        status__in=('received', 'acknowledged', 'in_review', 'extended'),
        deadline_date__lt=now,
    )


def check_breach_notification_deadline(breach):
    """Check if the 72-hour authority notification deadline has passed."""
    if breach.date_discovered and breach.notification_deadline:
        return timezone.now() > breach.notification_deadline
    return False
