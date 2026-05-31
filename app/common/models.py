"""
Common models for PDPL Compliance Tool
Shared functionality: notifications, system config, activity logs,
response templates, and FAQ.
"""
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _

from app.core.models import TimestampMixin


# ---------------------------------------------------------------------------
# Notification
# ---------------------------------------------------------------------------

class Notification(models.Model):
    """In-app notification system."""

    class NotificationType(models.TextChoices):
        COMPLIANCE_ALERT = 'compliance_alert', _('Compliance Alert')
        DSAR_UPDATE = 'dsar_update', _('DSAR Update')
        BREACH_ALERT = 'breach_alert', _('Breach Alert')
        DEADLINE_REMINDER = 'deadline_reminder', _('Deadline Reminder')
        APPROVAL_REQUIRED = 'approval_required', _('Approval Required')
        SYSTEM = 'system', _('System')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name=_('recipient'),
    )
    title = models.CharField(_('title'), max_length=255)
    message = models.TextField(_('message'))
    notification_type = models.CharField(
        _('notification type'),
        max_length=30,
        choices=NotificationType.choices,
        default=NotificationType.SYSTEM,
    )
    link = models.URLField(_('link'), blank=True)
    is_read = models.BooleanField(_('is read'), default=False)
    read_at = models.DateTimeField(_('read at'), null=True, blank=True)
    company = models.ForeignKey(
        'core.Company',
        on_delete=models.CASCADE,
        related_name='notifications',
        null=True,
        blank=True,
        verbose_name=_('company'),
    )
    created_at = models.DateTimeField(_('created at'), auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = _('Notification')
        verbose_name_plural = _('Notifications')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.recipient} - {self.title}"

    def mark_as_read(self):
        """Mark the notification as read and set read_at timestamp."""
        if not self.is_read:
            self.is_read = True
            from django.utils import timezone
            self.read_at = timezone.now()
            self.save(update_fields=['is_read', 'read_at'])

    def mark_as_unread(self):
        """Mark the notification as unread and clear read_at."""
        self.is_read = False
        self.read_at = None
        self.save(update_fields=['is_read', 'read_at'])


# ---------------------------------------------------------------------------
# SystemConfiguration  (Singleton)
# ---------------------------------------------------------------------------

class SystemConfiguration(models.Model):
    """Global system settings. Only one instance should exist (singleton)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Branding
    site_name = models.CharField(
        _('site name'),
        max_length=255,
        default='PDPL Compliance Tool',
    )
    site_description = models.TextField(_('site description'), blank=True)

    # Contact
    contact_email = models.EmailField(_('contact email'), blank=True)
    support_email = models.EmailField(_('support email'), blank=True)
    privacy_policy_url = models.URLField(_('privacy policy URL'), blank=True)
    terms_url = models.URLField(_('terms URL'), blank=True)

    # Session & security
    session_timeout_minutes = models.PositiveIntegerField(
        _('session timeout (minutes)'),
        default=30,
    )
    max_login_attempts = models.PositiveIntegerField(
        _('max login attempts'),
        default=5,
    )
    lockout_duration_minutes = models.PositiveIntegerField(
        _('lockout duration (minutes)'),
        default=30,
    )
    password_min_length = models.PositiveIntegerField(
        _('password minimum length'),
        default=12,
    )
    enable_2fa = models.BooleanField(_('enable two-factor authentication'), default=False)
    enable_audit_log = models.BooleanField(_('enable audit log'), default=True)

    # Data retention
    default_data_retention_days = models.PositiveIntegerField(
        _('default data retention (days)'),
        default=365,
    )

    # Reminders
    enable_auto_reminders = models.BooleanField(
        _('enable auto reminders'),
        default=True,
    )
    reminder_days_before = models.JSONField(
        _('reminder days before deadline'),
        default=list,
        blank=True,
        help_text=_('List of day offsets, e.g. [7, 3, 1]'),
    )

    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        verbose_name = _('System Configuration')
        verbose_name_plural = _('System Configuration')

    def __str__(self):
        return self.site_name

    def clean(self):
        if self.reminder_days_before and not isinstance(self.reminder_days_before, list):
            raise ValidationError({'reminder_days_before': _('Must be a list of integers.')})

    def save(self, *args, **kwargs):
        """Enforce singleton: only one row may exist."""
        self.pk = SystemConfiguration.get_singleton_pk()
        super().save(*args, **kwargs)

    @classmethod
    def get_singleton_pk(cls):
        """Return the fixed PK for the singleton instance."""
        # A deterministic UUID derived from the app label ensures the same
        # PK is reused across calls without hard-coding a magic value.
        return uuid.uuid5(uuid.NAMESPACE_DNS, 'pdpl-compliance-tool.system-configuration')

    @classmethod
    def get_instance(cls):
        """Return the singleton config, creating it with defaults if absent."""
        obj, _ = cls.objects.get_or_create(pk=cls.get_singleton_pk())
        return obj


# ---------------------------------------------------------------------------
# ActivityLog
# ---------------------------------------------------------------------------

class ActivityLog(TimestampMixin):
    """General activity log for the dashboard feed."""

    class ActivityType(models.TextChoices):
        ONBOARDING = 'onboarding', _('Onboarding')
        ASSESSMENT = 'assessment', _('Assessment')
        DSAR = 'dsar', _('Data Subject Access Request')
        BREACH = 'breach', _('Data Breach')
        POLICY = 'policy', _('Policy')
        COMPLIANCE = 'compliance', _('Compliance')
        AUDIT = 'audit', _('Audit')
        USER = 'user', _('User')
        SETTING = 'setting', _('Setting')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(
        'core.Company',
        on_delete=models.CASCADE,
        related_name='activity_logs',
        verbose_name=_('company'),
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='activity_logs',
        null=True,
        blank=True,
        verbose_name=_('actor'),
    )
    activity_type = models.CharField(
        _('activity type'),
        max_length=20,
        choices=ActivityType.choices,
    )
    description = models.TextField(_('description'))
    entity_type = models.CharField(_('entity type'), max_length=100, blank=True)
    entity_id = models.UUIDField(_('entity ID'), null=True, blank=True)
    is_public = models.BooleanField(
        _('is public'),
        default=True,
        help_text=_('Visible to all company users'),
    )

    class Meta:
        verbose_name = _('Activity Log')
        verbose_name_plural = _('Activity Logs')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.company} - {self.get_activity_type_display()} - {self.created_at:%Y-%m-%d %H:%M}"


# ---------------------------------------------------------------------------
# StandardResponseTemplate
# ---------------------------------------------------------------------------

class StandardResponseTemplate(models.Model):
    """Reusable response templates for common PDPL scenarios."""

    class TemplateType(models.TextChoices):
        DSAR_ACK = 'dsar_ack', _('DSAR Acknowledgement')
        DSAR_FULFILL = 'dsar_fulfill', _('DSAR Fulfilment')
        DSAR_REJECT = 'dsar_reject', _('DSAR Rejection')
        BREACH_NOTICE = 'breach_notice', _('Breach Notice')
        AUTHORITY_NOTICE = 'authority_notice', _('Authority Notice')
        CONSENT_FORM = 'consent_form', _('Consent Form')
        EMPLOYEE_NOTICE = 'employee_notice', _('Employee Notice')
        VENDOR_DPO = 'vendor_dpo', _('Vendor / DPO Communication')

    class Language(models.TextChoices):
        EN = 'en', _('English')
        AR = 'ar', _('Arabic')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(_('title'), max_length=255)
    template_type = models.CharField(
        _('template type'),
        max_length=20,
        choices=TemplateType.choices,
    )
    subject = models.CharField(_('subject'), max_length=255)
    body = models.TextField(_('body'))
    language = models.CharField(
        _('language'),
        max_length=5,
        choices=Language.choices,
        default=Language.EN,
    )
    is_active = models.BooleanField(_('is active'), default=True)
    variables = models.JSONField(
        _('variables'),
        default=list,
        blank=True,
        help_text=_('List of placeholder variable names used in the template'),
    )
    pdpl_article = models.CharField(
        _('PDPL article reference'),
        max_length=50,
        blank=True,
    )

    class Meta:
        verbose_name = _('Standard Response Template')
        verbose_name_plural = _('Standard Response Templates')
        ordering = ['template_type', 'language', 'title']

    def __str__(self):
        return f"{self.get_template_type_display()} ({self.get_language_display()}) - {self.title}"


# ---------------------------------------------------------------------------
# FAQ
# ---------------------------------------------------------------------------

class FAQ(models.Model):
    """Frequently asked questions about PDPL."""

    class Category(models.TextChoices):
        GENERAL = 'general', _('General')
        RIGHTS = 'rights', _('Data Subject Rights')
        CONTROLLER = 'controller', _('Data Controller')
        PROCESSOR = 'processor', _('Data Processor')
        BREACH = 'breach', _('Data Breach')
        CROSS_BORDER = 'cross_border', _('Cross-Border Transfer')
        ENFORCEMENT = 'enforcement', _('Enforcement')
        DPO = 'dpo', _('Data Protection Officer')

    class Language(models.TextChoices):
        EN = 'en', _('English')
        AR = 'ar', _('Arabic')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    question = models.CharField(_('question'), max_length=500)
    answer = models.TextField(_('answer'))
    category = models.CharField(
        _('category'),
        max_length=20,
        choices=Category.choices,
        default=Category.GENERAL,
    )
    order = models.PositiveIntegerField(_('order'), default=0)
    is_published = models.BooleanField(_('is published'), default=False)
    language = models.CharField(
        _('language'),
        max_length=5,
        choices=Language.choices,
        default=Language.EN,
    )
    related_articles = models.JSONField(
        _('related PDPL articles'),
        default=list,
        blank=True,
        help_text=_('List of referencing PDPL article numbers, e.g. ["Art. 5", "Art. 12"]'),
    )

    class Meta:
        verbose_name = _('FAQ')
        verbose_name_plural = _('FAQs')
        ordering = ['category', 'order', 'id']

    def __str__(self):
        return self.question
