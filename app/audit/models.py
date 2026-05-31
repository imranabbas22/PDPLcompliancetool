"""
Models for the Audit application.

Provides comprehensive PDPL audit logging, evidence management,
audit scheduling, audit findings, and data retention tracking.
"""
import uuid
from datetime import date

from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from app.core.models import TimestampMixin, Company


class AuditLog(TimestampMixin):
    """Comprehensive audit trail for all PDPL-related actions."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='audit_logs',
        verbose_name=_('company'),
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='audit_logs',
        verbose_name=_('user'),
    )

    ACTION_CHOICES = [
        ('create', _('Create')),
        ('update', _('Update')),
        ('delete', _('Delete')),
        ('view', _('View')),
        ('export', _('Export')),
        ('login', _('Login')),
        ('logout', _('Logout')),
        ('settings_change', _('Settings Change')),
        ('approval', _('Approval')),
        ('rejection', _('Rejection')),
    ]
    action = models.CharField(_('action'), max_length=20, choices=ACTION_CHOICES)

    entity_type = models.CharField(_('entity type'), max_length=100)
    entity_id = models.UUIDField(_('entity id'))
    entity_name = models.CharField(_('entity name'), max_length=255)
    old_values = models.JSONField(_('old values'), null=True, blank=True)
    new_values = models.JSONField(_('new values'), null=True, blank=True)

    ip_address = models.GenericIPAddressField(_('IP address'), null=True, blank=True)
    user_agent = models.TextField(_('user agent'), blank=True)
    session_id = models.CharField(_('session id'), max_length=255, blank=True)

    SEVERITY_CHOICES = [
        ('info', _('Info')),
        ('warning', _('Warning')),
        ('error', _('Error')),
        ('critical', _('Critical')),
    ]
    severity = models.CharField(_('severity'), max_length=10, choices=SEVERITY_CHOICES, default='info')

    description = models.TextField(_('description'))
    pdpl_article_related = models.CharField(
        _('PDPL article related'),
        max_length=50,
        blank=True,
        help_text=_('PDPL article number if applicable'),
    )

    class Meta:
        verbose_name = _('Audit Log')
        verbose_name_plural = _('Audit Logs')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'action'], name='auditlog_company_action_idx'),
        ]

    def __str__(self):
        return f"{self.action} {self.entity_type} ({self.company.name})"


class EvidenceItem(TimestampMixin):
    """Stores compliance evidence linked to PDPL requirements."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='evidence_items',
        verbose_name=_('company'),
    )

    title = models.CharField(_('title'), max_length=255)
    description = models.TextField(_('description'))

    EVIDENCE_TYPE_CHOICES = [
        ('document', _('Document')),
        ('screenshot', _('Screenshot')),
        ('certificate', _('Certificate')),
        ('policy', _('Policy')),
        ('contract', _('Contract')),
        ('screenshot_report', _('Screenshot Report')),
        ('audit_report', _('Audit Report')),
        ('training_record', _('Training Record')),
        ('other', _('Other')),
    ]
    evidence_type = models.CharField(_('evidence type'), max_length=30, choices=EVIDENCE_TYPE_CHOICES)

    evidence_file = models.FileField(
        _('evidence file'),
        upload_to='compliance_evidence/%Y/%m/',
    )

    associated_requirement = models.ForeignKey(
        'core.PDPLComplianceRequirement',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='evidence_items',
        verbose_name=_('associated requirement'),
    )
    associated_compliance_status = models.ForeignKey(
        'core.CompanyComplianceStatus',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='evidence_items',
        verbose_name=_('associated compliance status'),
    )

    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='submitted_evidence',
        verbose_name=_('submitted by'),
    )

    verified = models.BooleanField(_('verified'), default=False)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_evidence',
        verbose_name=_('verified by'),
    )
    verified_at = models.DateTimeField(_('verified at'), null=True, blank=True)

    notes = models.TextField(_('notes'), blank=True)
    expiry_date = models.DateField(_('expiry date'), null=True, blank=True)

    class Meta:
        verbose_name = _('Evidence Item')
        verbose_name_plural = _('Evidence Items')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.evidence_type})"

    def is_expired(self):
        """Return True if the evidence has passed its expiry date."""
        if self.expiry_date is None:
            return False
        return date.today() > self.expiry_date


class AuditSchedule(TimestampMixin):
    """Plan and schedule internal, external, or regulatory PDPL audits."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='audit_schedules',
        verbose_name=_('company'),
    )

    title = models.CharField(_('title'), max_length=255)
    description = models.TextField(_('description'))

    AUDIT_TYPE_CHOICES = [
        ('internal', _('Internal')),
        ('external', _('External')),
        ('regulatory', _('Regulatory')),
    ]
    audit_type = models.CharField(_('audit type'), max_length=20, choices=AUDIT_TYPE_CHOICES)

    scheduled_date = models.DateField(_('scheduled date'))
    auditor_name = models.CharField(_('auditor name'), max_length=255)
    auditor_company = models.CharField(_('auditor company'), max_length=255)

    scope = models.JSONField(
        _('scope'),
        default=list,
        help_text=_('List of PDPL articles/categories covered by this audit'),
    )

    STATUS_CHOICES = [
        ('planned', _('Planned')),
        ('in_progress', _('In Progress')),
        ('completed', _('Completed')),
        ('cancelled', _('Cancelled')),
    ]
    status = models.CharField(_('status'), max_length=20, choices=STATUS_CHOICES, default='planned')

    previous_audit = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='follow_up_audits',
        verbose_name=_('previous audit'),
    )

    findings_summary = models.TextField(_('findings summary'), blank=True)
    report_file = models.FileField(
        _('report file'),
        upload_to='audit_reports/%Y/%m/',
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = _('Audit Schedule')
        verbose_name_plural = _('Audit Schedules')
        ordering = ['-scheduled_date']

    def __str__(self):
        return f"{self.title} - {self.scheduled_date} ({self.audit_type})"


class AuditFindingRecord(TimestampMixin):
    """Individual findings identified during a scheduled PDPL audit."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    audit_schedule = models.ForeignKey(
        AuditSchedule,
        on_delete=models.CASCADE,
        related_name='findings',
        verbose_name=_('audit schedule'),
    )

    finding_title = models.CharField(_('finding title'), max_length=255)
    description = models.TextField(_('description'))

    SEVERITY_CHOICES = [
        ('critical', _('Critical')),
        ('major', _('Major')),
        ('minor', _('Minor')),
        ('observation', _('Observation')),
    ]
    severity = models.CharField(_('severity'), max_length=20, choices=SEVERITY_CHOICES)

    pdpl_article = models.CharField(_('PDPL article'), max_length=50)
    recommendation = models.TextField(_('recommendation'))

    STATUS_CHOICES = [
        ('open', _('Open')),
        ('resolved', _('Resolved')),
        ('accepted', _('Accepted')),
    ]
    status = models.CharField(_('status'), max_length=20, choices=STATUS_CHOICES, default='open')

    resolution_notes = models.TextField(_('resolution notes'), blank=True)
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='resolved_audit_findings',
        verbose_name=_('resolved by'),
    )
    resolved_at = models.DateTimeField(_('resolved at'), null=True, blank=True)

    class Meta:
        verbose_name = _('Audit Finding')
        verbose_name_plural = _('Audit Findings')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.finding_title} ({self.severity})"


class DataRetentionSchedule(TimestampMixin):
    """Track data retention periods for personal data categories."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='retention_schedules',
        verbose_name=_('company'),
    )

    data_category = models.CharField(_('data category'), max_length=255)

    processing_activity = models.ForeignKey(
        'core.DataProcessingActivity',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='retention_schedules',
        verbose_name=_('processing activity'),
    )

    retention_period_months = models.PositiveIntegerField(_('retention period (months)'))
    legal_basis_for_retention = models.TextField(_('legal basis for retention'))
    data_location = models.CharField(_('data location'), max_length=255)
    deletion_method = models.CharField(_('deletion method'), max_length=255)

    last_review_date = models.DateField(_('last review date'), null=True, blank=True)
    next_review_date = models.DateField(_('next review date'))

    responsible_person = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='retention_responsibilities',
        verbose_name=_('responsible person'),
    )

    STATUS_CHOICES = [
        ('active', _('Active')),
        ('review_due', _('Review Due')),
        ('overdue', _('Overdue')),
        ('deleted', _('Deleted')),
    ]
    status = models.CharField(_('status'), max_length=20, choices=STATUS_CHOICES, default='active')

    class Meta:
        verbose_name = _('Data Retention Schedule')
        verbose_name_plural = _('Data Retention Schedules')
        ordering = ['next_review_date']

    def __str__(self):
        return f"{self.data_category} ({self.company.name})"

    def is_review_due(self):
        """Return True if the review date is today or has passed."""
        return date.today() >= self.next_review_date

    def is_overdue(self):
        """Return True if the review date has passed."""
        return date.today() > self.next_review_date
