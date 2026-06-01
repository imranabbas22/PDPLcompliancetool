"""
Models for the DSAR (Data Subject Access Request) application.
Handles data subject rights requests, communications, workflow steps,
consent records, and data breach records under UAE PDPL.
"""
import uuid
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from app.core.models import Company, TimestampMixin, DataProcessingActivity


class DataSubjectRequest(TimestampMixin):
    """
    Main DSAR model for handling Data Subject Rights requests under UAE PDPL.
    Tracks the lifecycle of a request from receipt through resolution.
    PDPL mandates response within 30 calendar days of receipt.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='data_subject_requests',
        verbose_name=_('company'),
    )

    # Auto-generated unique request ID for reference
    request_id = models.CharField(
        _('request ID'),
        max_length=20,
        unique=True,
        editable=False,
        db_index=True,
    )

    REQUEST_TYPE_CHOICES = [
        ('access', _('Right of Access')),
        ('correction', _('Right to Rectification')),
        ('deletion', _('Right to Erasure')),
        ('portability', _('Right to Data Portability')),
        ('objection', _('Right to Object')),
        ('restriction', _('Right to Restrict Processing')),
        ('consent_withdrawal', _('Withdrawal of Consent')),
    ]
    request_type = models.CharField(
        _('request type'),
        max_length=25,
        choices=REQUEST_TYPE_CHOICES,
    )

    STATUS_CHOICES = [
        ('received', _('Received')),
        ('acknowledged', _('Acknowledged')),
        ('in_review', _('In Review')),
        ('fulfilled', _('Fulfilled')),
        ('rejected', _('Rejected')),
        ('extended', _('Extended')),
    ]
    status = models.CharField(
        _('status'),
        max_length=15,
        choices=STATUS_CHOICES,
        default='received',
        db_index=True,
    )

    # Requester information
    requester_name = models.CharField(_('requester name'), max_length=255)
    requester_email = models.EmailField(_('requester email'))
    requester_phone = models.CharField(_('requester phone'), max_length=50, blank=True)

    RELATIONSHIP_CHOICES = [
        ('employee', _('Employee')),
        ('customer', _('Customer')),
        ('vendor', _('Vendor / Supplier')),
        ('other', _('Other')),
    ]
    requester_relationship = models.CharField(
        _('requester relationship'),
        max_length=15,
        choices=RELATIONSHIP_CHOICES,
        default='other',
    )

    # Identity verification
    identity_verified = models.BooleanField(_('identity verified'), default=False)
    identity_method = models.CharField(
        _('identity verification method'),
        max_length=100,
        blank=True,
        help_text=_('e.g., government ID, security questions, email verification'),
    )

    description = models.TextField(_('description'), blank=True)

    # Key dates
    date_received = models.DateTimeField(_('date received'), default=timezone.now, db_index=True)
    date_acknowledged = models.DateTimeField(_('date acknowledged'), null=True, blank=True)
    deadline_date = models.DateTimeField(
        _('deadline date'),
        null=True,
        blank=True,
        help_text=_('Auto-calculated: 30 calendar days from date received per PDPL'),
    )
    date_completed = models.DateTimeField(_('date completed'), null=True, blank=True)

    # Handling
    handled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='handled_dsars',
        verbose_name=_('handled by'),
    )

    # Response
    response_notes = models.TextField(_('response notes'), blank=True)
    rejection_reason = models.TextField(_('rejection reason'), blank=True)
    rejection_legal_basis = models.CharField(
        _('rejection legal basis'),
        max_length=255,
        blank=True,
        help_text=_('PDPL article or legal provision justifying rejection'),
    )
    supporting_documents = models.JSONField(
        _('supporting documents'),
        default=list,
        blank=True,
        help_text=_('List of file paths to supporting documents'),
    )

    # Flags
    is_urgent = models.BooleanField(_('is urgent'), default=False)

    # Related requests (self-referential)
    parent_request = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='child_requests',
        verbose_name=_('parent request'),
    )

    class Meta:
        verbose_name = _('Data Subject Request')
        verbose_name_plural = _('Data Subject Requests')
        ordering = ['-date_received']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['deadline_date']),
        ]

    def __str__(self):
        return f"{self.request_id} - {self.get_request_type_display()} ({self.requester_name})"

    def save(self, *args, **kwargs):
        # Auto-generate request ID
        if not self.request_id:
            prefix = 'DSAR'
            date_str = timezone.now().strftime('%Y%m%d')
            count = DataSubjectRequest.objects.filter(
                request_id__startswith=f'{prefix}-{date_str}'
            ).count() + 1
            self.request_id = f'{prefix}-{date_str}-{count:04d}'

        # Auto-calculate deadline: 30 calendar days from date_received
        if self.date_received and not self.deadline_date:
            self.deadline_date = self.date_received + timedelta(days=30)

        super().save(*args, **kwargs)

    def is_overdue(self):
        """Check if the request has passed its deadline and is not yet completed."""
        if self.status in ('fulfilled', 'rejected'):
            return False
        if not self.deadline_date:
            return False
        return timezone.now() > self.deadline_date

    def days_remaining(self):
        """Return the number of days remaining until the deadline.
        Returns negative values if overdue, or None if no deadline is set."""
        if not self.deadline_date:
            return None
        if self.status in ('fulfilled', 'rejected'):
            return None
        delta = self.deadline_date.date() - timezone.now().date()
        return delta.days


class DSARCommunication(TimestampMixin):
    """
    Communication log for each Data Subject Request.
    Tracks all inbound and outbound communications.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    request = models.ForeignKey(
        DataSubjectRequest,
        on_delete=models.CASCADE,
        related_name='communications',
        verbose_name=_('DSAR request'),
    )

    COMMUNICATION_TYPE_CHOICES = [
        ('email', _('Email')),
        ('phone', _('Phone')),
        ('mail', _('Mail')),
        ('in_person', _('In Person')),
    ]
    communication_type = models.CharField(
        _('communication type'),
        max_length=10,
        choices=COMMUNICATION_TYPE_CHOICES,
    )

    DIRECTION_CHOICES = [
        ('inbound', _('Inbound')),
        ('outbound', _('Outbound')),
    ]
    direction = models.CharField(
        _('direction'),
        max_length=8,
        choices=DIRECTION_CHOICES,
    )

    subject = models.CharField(_('subject'), max_length=500)
    message = models.TextField(_('message'))
    attachments = models.JSONField(
        _('attachments'),
        default=list,
        blank=True,
        help_text=_('List of file paths to attachments'),
    )

    sent_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='dsar_communications_sent',
        verbose_name=_('sent by'),
    )
    sent_at = models.DateTimeField(_('sent at'), default=timezone.now, db_index=True)

    class Meta:
        verbose_name = _('DSAR Communication')
        verbose_name_plural = _('DSAR Communications')
        ordering = ['-sent_at']

    def __str__(self):
        return f"{self.request.request_id} - {self.get_communication_type_display()} [{self.get_direction_display()}]"


class DSARWorkflowStep(TimestampMixin):
    """
    Workflow steps for processing DSARs.
    Defines a structured process that requests go through.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    request = models.ForeignKey(
        DataSubjectRequest,
        on_delete=models.CASCADE,
        related_name='workflow_steps',
        verbose_name=_('DSAR request'),
    )

    step_name = models.CharField(_('step name'), max_length=255)
    step_order = models.PositiveIntegerField(_('step order'), default=0)

    STATUS_CHOICES = [
        ('pending', _('Pending')),
        ('in_progress', _('In Progress')),
        ('skipped', _('Skipped')),
        ('completed', _('Completed')),
    ]
    status = models.CharField(
        _('status'),
        max_length=12,
        choices=STATUS_CHOICES,
        default='pending',
    )

    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_workflow_steps',
        verbose_name=_('assigned to'),
    )
    due_date = models.DateField(_('due date'), null=True, blank=True)
    completed_date = models.DateTimeField(_('completed date'), null=True, blank=True)
    notes = models.TextField(_('notes'), blank=True)

    class Meta:
        verbose_name = _('DSAR Workflow Step')
        verbose_name_plural = _('DSAR Workflow Steps')
        ordering = ['request', 'step_order']
        unique_together = ['request', 'step_order']

    def __str__(self):
        return f"{self.request.request_id} - Step {self.step_order}: {self.step_name}"


class ConsentRecord(TimestampMixin):
    """
    Track consent given by data subjects under PDPL.
    Records both consent provision and withdrawal for audit purposes.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='consent_records',
        verbose_name=_('company'),
    )

    # Data subject identification
    data_subject_email = models.EmailField(_('data subject email'))
    data_subject_name = models.CharField(_('data subject name'), max_length=255, blank=True)

    CONSENT_TYPE_CHOICES = [
        ('marketing', _('Marketing Communications')),
        ('analytics', _('Analytics & Cookies')),
        ('third_party_sharing', _('Third Party Data Sharing')),
        ('profiling', _('Automated Profiling')),
        ('essential', _('Essential Processing')),
        ('employment', _('Employment Processing')),
        ('health_data', _('Health Data Processing')),
        ('biometric', _('Biometric Data Processing')),
        ('children', _('Children Data Processing')),
        ('cross_border', _('Cross-Border Transfer')),
    ]
    consent_type = models.CharField(
        _('consent type'),
        max_length=20,
        choices=CONSENT_TYPE_CHOICES,
    )
    purpose = models.TextField(_('purpose'))

    # Consent details
    consent_given = models.BooleanField(_('consent given'), default=True)
    consent_date = models.DateTimeField(_('consent date'), default=timezone.now)

    CONSENT_METHOD_CHOICES = [
        ('written', _('Written')),
        ('verbal', _('Verbal')),
        ('electronic', _('Electronic')),
    ]
    consent_method = models.CharField(
        _('consent method'),
        max_length=10,
        choices=CONSENT_METHOD_CHOICES,
        default='electronic',
    )
    consent_text = models.TextField(
        _('consent text'),
        help_text=_('The exact text the data subject consented to'),
    )
    ip_address = models.GenericIPAddressField(
        _('IP address'),
        null=True,
        blank=True,
    )
    consent_document = models.JSONField(
        _('consent document'),
        null=True,
        blank=True,
        help_text=_('Structured consent document reference'),
    )

    # Withdrawal
    withdrawal_date = models.DateTimeField(_('withdrawal date'), null=True, blank=True)
    withdrawal_method = models.CharField(
        _('withdrawal method'),
        max_length=10,
        blank=True,
        choices=CONSENT_METHOD_CHOICES,
    )

    is_active = models.BooleanField(_('active'), default=True, db_index=True)

    # Link to processing activity
    processing_activity = models.ForeignKey(
        DataProcessingActivity,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='consent_records',
        verbose_name=_('processing activity'),
    )

    class Meta:
        verbose_name = _('Consent Record')
        verbose_name_plural = _('Consent Records')
        ordering = ['-consent_date']
        indexes = [
            models.Index(fields=['company', 'is_active']),
            models.Index(fields=['data_subject_email']),
        ]

    def __str__(self):
        status = _('Given') if self.consent_given else _('Not Given')
        return f"{self.data_subject_name or self.data_subject_email} - {self.get_consent_type_display()} [{status}]"

    def withdraw(self, method='electronic'):
        """Mark this consent record as withdrawn."""
        self.is_active = False
        self.consent_given = False
        self.withdrawal_date = timezone.now()
        self.withdrawal_method = method
        self.save(update_fields=['is_active', 'consent_given', 'withdrawal_date', 'withdrawal_method', 'updated_at'])


class DataBreachRecord(TimestampMixin):
    """
    Track data breaches per PDPL notification requirements.
    PDPL requires notification to the UAE Data Office within 72 hours of discovery.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='data_breaches',
        verbose_name=_('company'),
    )

    # Auto-generated breach ID
    breach_id = models.CharField(
        _('breach ID'),
        max_length=20,
        unique=True,
        editable=False,
        db_index=True,
    )

    title = models.CharField(_('breach title'), max_length=255)
    description = models.TextField(_('description'))

    # Timeline
    breach_date = models.DateTimeField(_('date breach occurred'))
    date_discovered = models.DateTimeField(_('date discovered'))
    date_reported_to_authority = models.DateTimeField(
        _('date reported to authority'),
        null=True,
        blank=True,
    )
    date_notified_subjects = models.DateTimeField(
        _('date subjects notified'),
        null=True,
        blank=True,
    )

    # Classification
    BREACH_TYPE_CHOICES = [
        ('confidentiality', _('Confidentiality Breach (unauthorized access/disclosure)')),
        ('integrity', _('Integrity Breach (unauthorized alteration)')),
        ('availability', _('Availability Breach (accidental/deliberate loss)')),
    ]
    breach_type = models.CharField(
        _('breach type'),
        max_length=15,
        choices=BREACH_TYPE_CHOICES,
    )

    SEVERITY_CHOICES = [
        ('low', _('Low')),
        ('medium', _('Medium')),
        ('high', _('High')),
        ('critical', _('Critical')),
    ]
    severity = models.CharField(
        _('severity'),
        max_length=10,
        choices=SEVERITY_CHOICES,
        default='medium',
        db_index=True,
    )

    # Impact assessment
    data_categories_affected = models.JSONField(
        _('data categories affected'),
        default=list,
        help_text=_('Categories of personal data affected by the breach'),
    )
    estimated_records_affected = models.PositiveIntegerField(
        _('estimated records affected'),
        default=0,
    )
    data_subjects_notified = models.BooleanField(
        _('data subjects notified'),
        default=False,
    )
    authority_notified = models.BooleanField(
        _('authority notified'),
        default=False,
    )

    # PDPL notification deadline: 72 hours from discovery
    notification_deadline = models.DateTimeField(
        _('authority notification deadline'),
        null=True,
        blank=True,
        help_text=_('Auto-calculated: 72 hours from date discovered per PDPL'),
    )

    # Analysis and response
    root_cause = models.TextField(_('root cause'), blank=True)
    containment_actions = models.JSONField(
        _('containment actions'),
        default=list,
        blank=True,
        help_text=_('List of actions taken to contain the breach'),
    )
    remediation_actions = models.JSONField(
        _('remediation actions'),
        default=list,
        blank=True,
        help_text=_('List of remediation/fix actions taken'),
    )
    lessons_learned = models.TextField(_('lessons learned'), blank=True)

    STATUS_CHOICES = [
        ('detected', _('Detected')),
        ('contained', _('Contained')),
        ('investigating', _('Under Investigation')),
        ('resolved', _('Resolved')),
        ('closed', _('Closed')),
    ]
    status = models.CharField(
        _('status'),
        max_length=15,
        choices=STATUS_CHOICES,
        default='detected',
        db_index=True,
    )

    dpo_assessment = models.TextField(_('DPO assessment'), blank=True)
    risk_to_subjects = models.TextField(
        _('risk to data subjects'),
        blank=True,
        help_text=_('Description of potential consequences for affected individuals'),
    )

    class Meta:
        verbose_name = _('Data Breach Record')
        verbose_name_plural = _('Data Breach Records')
        ordering = ['-breach_date']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['severity']),
            models.Index(fields=['date_discovered']),
        ]

    def __str__(self):
        return f"{self.breach_id} - {self.title} [{self.get_severity_display()}]"

    def save(self, *args, **kwargs):
        # Auto-generate breach ID
        if not self.breach_id:
            prefix = 'BREACH'
            date_str = timezone.now().strftime('%Y%m%d')
            count = DataBreachRecord.objects.filter(
                breach_id__startswith=f'{prefix}-{date_str}'
            ).count() + 1
            self.breach_id = f'{prefix}-{date_str}-{count:04d}'

        # Auto-calculate notification deadline: 72 hours from date_discovered
        if self.date_discovered and not self.notification_deadline:
            self.notification_deadline = self.date_discovered + timedelta(hours=72)

        super().save(*args, **kwargs)

    def is_notification_overdue(self):
        """Check if the 72-hour authority notification deadline has passed."""
        if self.status in ('resolved', 'closed'):
            return False
        if not self.notification_deadline:
            return False
        if self.authority_notified:
            return False
        return timezone.now() > self.notification_deadline

    def hours_since_discovery(self):
        """Return the number of hours elapsed since the breach was discovered.
        Returns None if date_discovered is not set."""
        if not self.date_discovered:
            return None
        delta = timezone.now() - self.date_discovered
        return round(delta.total_seconds() / 3600, 1)
