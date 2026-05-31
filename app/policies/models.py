""""
Models for Policy Document Management under UAE PDPL.

This app manages policy documents (privacy policies, data retention,
cookie policies, etc.), their templates, approval workflows,
employee acknowledgments, and third-party data processor tracking.
"""
import uuid

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from app.core.models import Company, TimestampMixin


def _get_user_model():
    """Return the AUTH_USER_MODEL as a lazy FK target string."""
    return settings.AUTH_USER_MODEL


# ---------------------------------------------------------------------------
# Shared choice constants
# ---------------------------------------------------------------------------

POLICY_TYPE_CHOICES = [
    ('privacy_policy', _('Privacy Policy')),
    ('data_retention_policy', _('Data Retention Policy')),
    ('cookie_policy', _('Cookie Policy')),
    ('employee_privacy_notice', _('Employee Privacy Notice')),
    ('data_processing_agreement', _('Data Processing Agreement')),
    ('breach_response_policy', _('Breach Response Policy')),
    ('cross_border_transfer_policy', _('Cross-Border Transfer Policy')),
    ('children_privacy_policy', _("Children's Privacy Policy")),
    ('dpo_policy', _('Data Protection Officer Policy')),
    ('consent_form_template', _('Consent Form Template')),
]

LANGUAGE_CHOICES = [
    ('en', _('English')),
    ('ar', _('Arabic')),
]


# ---------------------------------------------------------------------------
# 1. PolicyDocument
# ---------------------------------------------------------------------------

class PolicyDocument(TimestampMixin):
    """
    Stores generated and uploaded policy documents.

    Each document is tied to a company and can exist in multiple
    versions via the self-referential ``parent_policy`` field.
    """

    class Status(models.TextChoices):
        DRAFT = 'draft', _('Draft')
        UNDER_REVIEW = 'under_review', _('Under Review')
        APPROVED = 'approved', _('Approved')
        ARCHIVED = 'archived', _('Archived')
        EXPIRED = 'expired', _('Expired')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='policy_documents',
        verbose_name=_('company'),
    )

    title = models.CharField(_('title'), max_length=300)
    policy_type = models.CharField(
        _('policy type'),
        max_length=50,
        choices=POLICY_TYPE_CHOICES,
    )
    version = models.CharField(_('version'), max_length=20, default='1.0')

    status = models.CharField(
        _('status'),
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )

    content = models.TextField(
        _('content'),
        help_text=_('Full policy content in HTML or plain text.'),
    )

    effective_date = models.DateField(_('effective date'), null=True, blank=True)
    review_date = models.DateField(_('review date'), null=True, blank=True)
    expiry_date = models.DateField(_('expiry date'), null=True, blank=True)

    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_policies',
        verbose_name=_('approved by'),
    )
    approved_at = models.DateTimeField(_('approved at'), null=True, blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_policies',
        verbose_name=_('created by'),
    )

    is_template = models.BooleanField(
        _('is system template'),
        default=False,
        help_text=_('Whether this document is a system-provided template.'),
    )
    template_variables = models.JSONField(
        _('template variables'),
        default=dict,
        blank=True,
        help_text=_(
            'Key-value pairs for placeholder substitution, '
            'e.g. {"company_name": "Acme Corp"}.'
        ),
    )

    language = models.CharField(
        _('language'),
        max_length=5,
        choices=LANGUAGE_CHOICES,
        default='en',
    )

    parent_policy = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='versions',
        verbose_name=_('parent policy'),
        help_text=_('Previous version this document supersedes.'),
    )

    class Meta:
        verbose_name = _('Policy Document')
        verbose_name_plural = _('Policy Documents')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'policy_type', 'status']),
            models.Index(fields=['language']),
        ]

    def __str__(self):
        return f'{_("Policy")}: {self.title} ({self.policy_type}) – {self.status}'


# ---------------------------------------------------------------------------
# 2. PolicyTemplate
# ---------------------------------------------------------------------------

class PolicyTemplate(TimestampMixin):
    """
    System-provided policy templates aligned with PDPL requirements.

    Templates contain HTML with placeholders such as ``{{company_name}}``
    and ``{{dpo_name}}`` that are filled in when generating a
    ``PolicyDocument``.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    title = models.CharField(_('title'), max_length=300)
    policy_type = models.CharField(
        _('policy type'),
        max_length=50,
        choices=POLICY_TYPE_CHOICES,
    )
    description = models.TextField(_('description'), blank=True)

    template_content = models.TextField(
        _('template content'),
        help_text=_('HTML template with placeholders like {{company_name}}, {{dpo_name}}, etc.'),
    )

    required_sectors = models.JSONField(
        _('applicable sectors'),
        default=list,
        blank=True,
        help_text=_('Company sectors this template is relevant for.'),
    )
    required_data_types = models.JSONField(
        _('required data types'),
        default=list,
        blank=True,
        help_text=_('Data categories that trigger the need for this template.'),
    )
    legal_references = models.JSONField(
        _('legal references'),
        default=list,
        blank=True,
        help_text=_('PDPL articles referenced by this template, e.g. ["Art. 5", "Art. 12"].'),
    )

    version = models.CharField(_('version'), max_length=20, default='1.0')
    is_active = models.BooleanField(_('active'), default=True)

    class Meta:
        verbose_name = _('Policy Template')
        verbose_name_plural = _('Policy Templates')
        ordering = ['title']
        indexes = [
            models.Index(fields=['policy_type', 'is_active']),
        ]

    def __str__(self):
        return f'{_("Template")}: {self.title} ({self.policy_type})'


# ---------------------------------------------------------------------------
# 3. PolicyApproval
# ---------------------------------------------------------------------------

class PolicyApproval(TimestampMixin):
    """
    Tracks the approval workflow for policy documents.

    An approval record is created for each reviewer (DPO, legal,
    management) and updated as they act.
    """

    class ApprovalRole(models.TextChoices):
        DPO = 'dpo', _('Data Protection Officer')
        LEGAL = 'legal', _('Legal Counsel')
        MANAGEMENT = 'management', _('Management')

    class ApprovalStatus(models.TextChoices):
        PENDING = 'pending', _('Pending')
        APPROVED = 'approved', _('Approved')
        REJECTED = 'rejected', _('Rejected')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    policy = models.ForeignKey(
        PolicyDocument,
        on_delete=models.CASCADE,
        related_name='approvals',
        verbose_name=_('policy'),
    )
    approver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='policy_approvals',
        verbose_name=_('approver'),
    )
    approval_role = models.CharField(
        _('approval role'),
        max_length=20,
        choices=ApprovalRole.choices,
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=ApprovalStatus.choices,
        default=ApprovalStatus.PENDING,
    )
    comments = models.TextField(_('comments'), blank=True)
    approved_at = models.DateTimeField(_('approved at'), null=True, blank=True)

    class Meta:
        verbose_name = _('Policy Approval')
        verbose_name_plural = _('Policy Approvals')
        ordering = ['-created_at']
        unique_together = ['policy', 'approver']

    def __str__(self):
        return f'{_("Approval")}: {self.policy.title} – {self.approver} ({self.status})'


# ---------------------------------------------------------------------------
# 4. PolicyAcknowledgment
# ---------------------------------------------------------------------------

class PolicyAcknowledgment(TimestampMixin):
    """
    Records when an employee or user acknowledges a policy document.

    Supports multiple acknowledgment methods and stores the IP address
    for audit-trail purposes.
    """

    class Method(models.TextChoices):
        DIGITAL_SIGNATURE = 'digital_signature', _('Digital Signature')
        CHECKBOX = 'checkbox', _('Checkbox Confirmation')
        EMAIL = 'email', _('Email Confirmation')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    policy = models.ForeignKey(
        PolicyDocument,
        on_delete=models.CASCADE,
        related_name='acknowledgments',
        verbose_name=_('policy'),
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='policy_acknowledgments',
        verbose_name=_('user'),
    )
    acknowledged_at = models.DateTimeField(_('acknowledged at'), auto_now_add=True)
    ip_address = models.GenericIPAddressField(
        _('IP address'),
        null=True,
        blank=True,
        protocol='both',
        unpack_ipv4=True,
    )
    acknowledgment_method = models.CharField(
        _('acknowledgment method'),
        max_length=30,
        choices=Method.choices,
    )

    class Meta:
        verbose_name = _('Policy Acknowledgment')
        verbose_name_plural = _('Policy Acknowledgments')
        ordering = ['-acknowledged_at']
        unique_together = ['policy', 'user']

    def __str__(self):
        return f'{_("Ack")}: {self.policy.title} – {self.user}'


# ---------------------------------------------------------------------------
# 5. ThirdPartyProcessor
# ---------------------------------------------------------------------------

class ThirdPartyProcessor(TimestampMixin):
    """
    Tracks third-party data processors that handle personal data
    on behalf of the company.

    Includes DPA status, audit dates, security certifications, and
    risk-level assessment.
    """

    class RiskLevel(models.TextChoices):
        LOW = 'low', _('Low')
        MEDIUM = 'medium', _('Medium')
        HIGH = 'high', _('High')

    class ProcessorStatus(models.TextChoices):
        ACTIVE = 'active', _('Active')
        INACTIVE = 'inactive', _('Inactive')
        UNDER_REVIEW = 'under_review', _('Under Review')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='third_party_processors',
        verbose_name=_('company'),
    )

    processor_name = models.CharField(_('processor name'), max_length=255)
    processor_country = models.CharField(_('processor country'), max_length=100, blank=True)
    processor_website = models.URLField(_('processor website'), blank=True)

    contact_person = models.CharField(_('contact person'), max_length=255, blank=True)
    contact_email = models.EmailField(_('contact email'), blank=True)
    contact_phone = models.CharField(_('contact phone'), max_length=50, blank=True)

    services_description = models.TextField(_('services description'), blank=True)
    data_categories_shared = models.JSONField(
        _('data categories shared'),
        default=list,
        blank=True,
        help_text=_('Categories of personal data shared with this processor.'),
    )

    data_processing_agreement_signed = models.BooleanField(
        _('DPA signed'),
        default=False,
    )
    dpa_date = models.DateField(_('DPA date'), null=True, blank=True)
    dpa_expiry = models.DateField(_('DPA expiry date'), null=True, blank=True)

    security_certifications = models.JSONField(
        _('security certifications'),
        default=list,
        blank=True,
        help_text=_('e.g. ["ISO 27001", "SOC 2"].'),
    )

    last_audit_date = models.DateField(_('last audit date'), null=True, blank=True)
    next_audit_date = models.DateField(_('next audit date'), null=True, blank=True)

    risk_level = models.CharField(
        _('risk level'),
        max_length=10,
        choices=RiskLevel.choices,
        default=RiskLevel.MEDIUM,
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=ProcessorStatus.choices,
        default=ProcessorStatus.ACTIVE,
    )
    notes = models.TextField(_('notes'), blank=True)

    class Meta:
        verbose_name = _('Third-Party Processor')
        verbose_name_plural = _('Third-Party Processors')
        ordering = ['processor_name']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['risk_level']),
        ]

    def __str__(self):
        return f'{_("Processor")}: {self.processor_name} ({self.company.name})'
