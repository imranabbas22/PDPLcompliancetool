"""
Compliance models for the PDPL Compliance Tool.
These models handle compliance assessments, findings, tasks,
calendar events, and lawful basis evaluations.
"""
import uuid

from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from app.core.models import (
    TimestampMixin,
    Company,
    User,
    PDPLComplianceRequirement,
    DataProcessingActivity,
)


# ---------------------------------------------------------------------------
# 1. ComplianceAssessment
# ---------------------------------------------------------------------------

class ComplianceAssessment(TimestampMixin):
    """
    A scheduled or on-demand assessment that evaluates a company's PDPL readiness.
    """

    # Assessment types
    ASSESSMENT_TYPE_INITIAL = 'initial'
    ASSESSMENT_TYPE_PERIODIC = 'periodic'
    ASSESSMENT_TYPE_AD_HOC = 'ad_hoc'

    ASSESSMENT_TYPE_CHOICES = [
        (ASSESSMENT_TYPE_INITIAL, _('Initial Assessment')),
        (ASSESSMENT_TYPE_PERIODIC, _('Periodic Review')),
        (ASSESSMENT_TYPE_AD_HOC, _('Ad-Hoc Audit')),
    ]

    # Statuses
    STATUS_DRAFT = 'draft'
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_COMPLETED = 'completed'

    STATUS_CHOICES = [
        (STATUS_DRAFT, _('Draft')),
        (STATUS_IN_PROGRESS, _('In Progress')),
        (STATUS_COMPLETED, _('Completed')),
    ]

    # Risk levels
    RISK_CRITICAL = 'critical'
    RISK_HIGH = 'high'
    RISK_MEDIUM = 'medium'
    RISK_LOW = 'low'

    RISK_LEVEL_CHOICES = [
        (RISK_CRITICAL, _('Critical')),
        (RISK_HIGH, _('High')),
        (RISK_MEDIUM, _('Medium')),
        (RISK_LOW, _('Low')),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='compliance_assessments',
        verbose_name=_('company'),
    )
    title = models.CharField(_('title'), max_length=255)
    description = models.TextField(_('description'), blank=True)

    assessment_type = models.CharField(
        _('assessment type'),
        max_length=20,
        choices=ASSESSMENT_TYPE_CHOICES,
        default=ASSESSMENT_TYPE_INITIAL,
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_DRAFT,
    )

    start_date = models.DateField(_('start date'), null=True, blank=True)
    due_date = models.DateField(_('due date'), null=True, blank=True)
    completed_date = models.DateField(_('completed date'), null=True, blank=True)

    overall_score = models.DecimalField(
        _('overall compliance score'),
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Score as a percentage (0-100)'),
    )
    risk_level = models.CharField(
        _('risk level'),
        max_length=20,
        choices=RISK_LEVEL_CHOICES,
        default=RISK_MEDIUM,
    )

    assessed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='conducted_assessments',
        verbose_name=_('assessed by'),
    )
    notes = models.TextField(_('notes'), blank=True)

    class Meta:
        verbose_name = _('Compliance Assessment')
        verbose_name_plural = _('Compliance Assessments')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.company.name} — {self.get_assessment_type_display()})"

    def save(self, *args, **kwargs):
        """Auto-set completed_date when status transitions to completed."""
        if self.status == self.STATUS_COMPLETED and not self.completed_date:
            self.completed_date = timezone.now().date()
        elif self.status != self.STATUS_COMPLETED and self.completed_date:
            self.completed_date = None
        super().save(*args, **kwargs)


# ---------------------------------------------------------------------------
# 2. AssessmentFinding
# ---------------------------------------------------------------------------

class AssessmentFinding(TimestampMixin):
    """
    Individual findings within a compliance assessment.
    Each finding maps to a specific PDPL compliance requirement.
    """

    # Severity levels
    SEVERITY_CRITICAL = 'critical'
    SEVERITY_MAJOR = 'major'
    SEVERITY_MINOR = 'minor'
    SEVERITY_OBSERVATION = 'observation'

    SEVERITY_CHOICES = [
        (SEVERITY_CRITICAL, _('Critical')),
        (SEVERITY_MAJOR, _('Major')),
        (SEVERITY_MINOR, _('Minor')),
        (SEVERITY_OBSERVATION, _('Observation')),
    ]

    # Statuses
    STATUS_OPEN = 'open'
    STATUS_RESOLVED = 'resolved'
    STATUS_ACCEPTED_RISK = 'accepted_risk'

    STATUS_CHOICES = [
        (STATUS_OPEN, _('Open')),
        (STATUS_RESOLVED, _('Resolved')),
        (STATUS_ACCEPTED_RISK, _('Accepted Risk')),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    assessment = models.ForeignKey(
        ComplianceAssessment,
        on_delete=models.CASCADE,
        related_name='findings',
        verbose_name=_('assessment'),
    )
    requirement = models.ForeignKey(
        PDPLComplianceRequirement,
        on_delete=models.PROTECT,
        related_name='assessment_findings',
        verbose_name=_('requirement'),
    )

    finding_title = models.CharField(_('finding title'), max_length=255)
    description = models.TextField(_('description'))

    severity = models.CharField(
        _('severity'),
        max_length=20,
        choices=SEVERITY_CHOICES,
        default=SEVERITY_MAJOR,
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_OPEN,
    )

    recommendation = models.TextField(_('recommendation'), blank=True)
    evidence = models.TextField(
        _('evidence'),
        blank=True,
        help_text=_('Evidence or reference supporting this finding'),
    )
    due_date = models.DateField(_('remediation due date'), null=True, blank=True)
    resolved_date = models.DateField(_('resolved date'), null=True, blank=True)

    resolved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='resolved_findings',
        verbose_name=_('resolved by'),
    )

    class Meta:
        verbose_name = _('Assessment Finding')
        verbose_name_plural = _('Assessment Findings')
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.get_severity_display()}] {self.finding_title}"

    def save(self, *args, **kwargs):
        """Auto-set resolved_date when status transitions to resolved."""
        if self.status == self.STATUS_RESOLVED and not self.resolved_date:
            self.resolved_date = timezone.now().date()
        elif self.status != self.STATUS_RESOLVED and self.resolved_date:
            self.resolved_date = None
        super().save(*args, **kwargs)


# ---------------------------------------------------------------------------
# 3. ComplianceTask
# ---------------------------------------------------------------------------

class ComplianceTask(TimestampMixin):
    """
    Actionable tasks derived from assessment findings or general compliance work.
    """

    # Priority levels
    PRIORITY_CRITICAL = 'critical'
    PRIORITY_HIGH = 'high'
    PRIORITY_MEDIUM = 'medium'
    PRIORITY_LOW = 'low'

    PRIORITY_CHOICES = [
        (PRIORITY_CRITICAL, _('Critical')),
        (PRIORITY_HIGH, _('High')),
        (PRIORITY_MEDIUM, _('Medium')),
        (PRIORITY_LOW, _('Low')),
    ]

    # Statuses
    STATUS_PENDING = 'pending'
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_COMPLETED = 'completed'
    STATUS_OVERDUE = 'overdue'

    STATUS_CHOICES = [
        (STATUS_PENDING, _('Pending')),
        (STATUS_IN_PROGRESS, _('In Progress')),
        (STATUS_COMPLETED, _('Completed')),
        (STATUS_OVERDUE, _('Overdue')),
    ]

    # Task categories
    POLICY = 'policy'
    TRAINING = 'training'
    TECHNICAL = 'technical'
    ORGANIZATIONAL = 'organizational'
    AUDIT = 'audit'
    DOCUMENTATION = 'documentation'
    OTHER = 'other'

    CATEGORY_CHOICES = [
        (POLICY, _('Policy Update')),
        (TRAINING, _('Training & Awareness')),
        (TECHNICAL, _('Technical Implementation')),
        (ORGANIZATIONAL, _('Organizational Measure')),
        (AUDIT, _('Audit & Review')),
        (DOCUMENTATION, _('Documentation')),
        (OTHER, _('Other')),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='compliance_tasks',
        verbose_name=_('company'),
    )

    title = models.CharField(_('title'), max_length=255)
    description = models.TextField(_('description'))
    category = models.CharField(
        _('category'),
        max_length=30,
        choices=CATEGORY_CHOICES,
        default=OTHER,
    )

    priority = models.CharField(
        _('priority'),
        max_length=20,
        choices=PRIORITY_CHOICES,
        default=PRIORITY_MEDIUM,
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )

    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_compliance_tasks',
        verbose_name=_('assigned to'),
    )
    due_date = models.DateField(_('due date'), null=True, blank=True)
    completed_date = models.DateField(_('completed date'), null=True, blank=True)

    related_requirement = models.ForeignKey(
        PDPLComplianceRequirement,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='compliance_tasks',
        verbose_name=_('related requirement'),
    )
    notes = models.TextField(_('notes'), blank=True)

    class Meta:
        verbose_name = _('Compliance Task')
        verbose_name_plural = _('Compliance Tasks')
        ordering = ['-priority', 'due_date']

    def __str__(self):
        return f"{self.title} [{self.get_status_display()}]"

    def save(self, *args, **kwargs):
        """Auto-set completed_date when status transitions to completed."""
        if self.status == self.STATUS_COMPLETED and not self.completed_date:
            self.completed_date = timezone.now().date()
        elif self.status != self.STATUS_COMPLETED and self.completed_date:
            self.completed_date = None
        super().save(*args, **kwargs)

    def is_overdue(self):
        """Check if the task is overdue."""
        if self.due_date and self.status not in (self.STATUS_COMPLETED, self.STATUS_OVERDUE):
            return timezone.now().date() > self.due_date
        return False


# ---------------------------------------------------------------------------
# 4. ComplianceCalendar
# ---------------------------------------------------------------------------

class ComplianceCalendar(TimestampMixin):
    """
    Important PDPL deadlines, events, and reminders for a company.
    """

    # Event types
    EVENT_ASSESSMENT = 'assessment'
    EVENT_TRAINING = 'training'
    EVENT_REVIEW = 'review'
    EVENT_REGISTRATION = 'registration'
    EVENT_DEADLINE = 'deadline'
    EVENT_RENEWAL = 'renewal'

    EVENT_TYPE_CHOICES = [
        (EVENT_ASSESSMENT, _('Compliance Assessment')),
        (EVENT_TRAINING, _('Training Session')),
        (EVENT_REVIEW, _('Policy Review')),
        (EVENT_REGISTRATION, _('Data Office Registration')),
        (EVENT_DEADLINE, _('Regulatory Deadline')),
        (EVENT_RENEWAL, _('License/Policy Renewal')),
    ]

    # Statuses
    STATUS_SCHEDULED = 'scheduled'
    STATUS_COMPLETED = 'completed'
    STATUS_CANCELLED = 'cancelled'
    STATUS_OVERDUE = 'overdue'

    STATUS_CHOICES = [
        (STATUS_SCHEDULED, _('Scheduled')),
        (STATUS_COMPLETED, _('Completed')),
        (STATUS_CANCELLED, _('Cancelled')),
        (STATUS_OVERDUE, _('Overdue')),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='calendar_events',
        verbose_name=_('company'),
    )

    event_title = models.CharField(_('event title'), max_length=255)
    event_type = models.CharField(
        _('event type'),
        max_length=30,
        choices=EVENT_TYPE_CHOICES,
        default=EVENT_DEADLINE,
    )
    event_date = models.DateField(_('event date'))
    reminder_days = models.PositiveIntegerField(
        _('reminder days'),
        default=7,
        help_text=_('Number of days before the event to send a reminder'),
    )
    description = models.TextField(_('description'), blank=True)

    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_SCHEDULED,
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_calendar_events',
        verbose_name=_('created by'),
    )

    class Meta:
        verbose_name = _('Compliance Calendar Event')
        verbose_name_plural = _('Compliance Calendar Events')
        ordering = ['event_date']

    def __str__(self):
        return f"{self.event_title} — {self.company.name} ({self.event_date})"

    def reminder_date(self):
        """Calculate the reminder date based on event_date and reminder_days."""
        if self.event_date and self.reminder_days:
            from datetime import timedelta
            return self.event_date - timedelta(days=self.reminder_days)
        return None


# ---------------------------------------------------------------------------
# 5. LawfulBasisAssessment
# ---------------------------------------------------------------------------

class LawfulBasisAssessment(TimestampMixin):
    """
    Evaluates whether a company has a valid lawful basis for each
    of its data processing activities under the UAE PDPL.
    """

    # Lawful basis options (aligning with PDPL Articles 5-10)
    LAWFUL_BASIS_CONSENT = 'consent'
    LAWFUL_BASIS_CONTRACT = 'contract'
    LAWFUL_BASIS_LEGAL_OBLIGATION = 'legal_obligation'
    LAWFUL_BASIS_VITAL_INTEREST = 'vital_interest'
    LAWFUL_BASIS_PUBLIC_INTEREST = 'public_interest'
    LAWFUL_BASIS_LEGITIMATE_INTEREST = 'legitimate_interest'

    LAWFUL_BASIS_CHOICES = [
        (LAWFUL_BASIS_CONSENT, _('Consent (Art. 5 PDPL)')),
        (LAWFUL_BASIS_CONTRACT, _('Contract Performance (Art. 6 PDPL)')),
        (LAWFUL_BASIS_LEGAL_OBLIGATION, _('Legal Obligation (Art. 7 PDPL)')),
        (LAWFUL_BASIS_VITAL_INTEREST, _('Vital Interest (Art. 8 PDPL)')),
        (LAWFUL_BASIS_PUBLIC_INTEREST, _('Public Interest (Art. 9 PDPL)')),
        (LAWFUL_BASIS_LEGITIMATE_INTEREST, _('Legitimate Interest (Art. 10 PDPL)')),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='lawful_basis_assessments',
        verbose_name=_('company'),
    )
    processing_activity = models.ForeignKey(
        DataProcessingActivity,
        on_delete=models.CASCADE,
        related_name='lawful_basis_assessments',
        verbose_name=_('processing activity'),
    )

    lawful_basis_used = models.CharField(
        _('lawful basis used'),
        max_length=30,
        choices=LAWFUL_BASIS_CHOICES,
    )
    is_valid = models.BooleanField(
        _('is valid'),
        default=False,
        help_text=_('Whether the chosen lawful basis is considered valid for this processing activity'),
    )

    assessment_notes = models.TextField(_('assessment notes'), blank=True)

    # JSON fields for detailed condition tracking
    # e.g. conditions_met: ["consent_obtained_explicitly", "consent_is_specific", "consent_is_informed"]
    # e.g. conditions_needed: ["data_subject_notification", "purpose_limitation_documentation"]
    conditions_met = models.JSONField(
        _('conditions met'),
        default=list,
        blank=True,
        help_text=_('List of PDPL conditions that have been satisfied for this lawful basis'),
    )
    conditions_needed = models.JSONField(
        _('conditions needed'),
        default=list,
        blank=True,
        help_text=_('List of PDPL conditions still required to establish a valid lawful basis'),
    )

    assessed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lawful_basis_reviews',
        verbose_name=_('assessed by'),
    )
    assessed_at = models.DateTimeField(_('assessed at'), default=timezone.now)

    class Meta:
        verbose_name = _('Lawful Basis Assessment')
        verbose_name_plural = _('Lawful Basis Assessments')
        ordering = ['-assessed_at']
        # A processing activity can have multiple historical assessments but only one active one
        # at a time per lawful basis; we track history via timestamps.

    def __str__(self):
        status = _('Valid') if self.is_valid else _('Invalid / Under Review')
        return (
            f"[{status}] {self.processing_activity.name} — "
            f"{self.get_lawful_basis_used_display()}"
        )

    def save(self, *args, **kwargs):
        """Ensure assessed_at is always current on save."""
        if self.assessed_at is None:
            self.assessed_at = timezone.now()
        super().save(*args, **kwargs)

    def get_completeness(self):
        """Return the percentage of conditions met out of total conditions."""
        total = len(self.conditions_met) + len(self.conditions_needed)
        if total == 0:
            return 0
        return round((len(self.conditions_met) / total) * 100, 1)
