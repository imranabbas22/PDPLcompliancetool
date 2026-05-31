"""
Core models for PDPL Compliance Tool
These models define the company parameters that make the tool adaptable to any organization.
"""
import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator, URLValidator
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class TimestampMixin(models.Model):
    """Abstract mixin for created/updated timestamps."""
    created_at = models.DateTimeField(_('created at'), auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        abstract = True


class Company(TimestampMixin):
    """
    Company parameters - the core adaptation layer.
    Any company adds their parameters here and the tool adapts automatically.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic Information
    name = models.CharField(_('company name'), max_length=255)
    trade_license_number = models.CharField(_('trade license number'), max_length=100, blank=True)
    established_year = models.PositiveIntegerField(_('year established'), null=True, blank=True)
    website = models.URLField(_('website'), blank=True)
    
    # UAE-specific
    emirate = models.CharField(_('emirate'), max_length=50, choices=[
        ('abu_dhabi', 'Abu Dhabi'),
        ('dubai', 'Dubai'),
        ('sharjah', 'Sharjah'),
        ('ajman', 'Ajman'),
        ('umm_al_quwain', 'Umm Al Quwain'),
        ('ras_al_khaimah', 'Ras Al Khaimah'),
        ('fujairah', 'Fujairah'),
        ('dfc', 'Dubai International Financial Centre'),
        ('adgm', 'Abu Dhabi Global Market'),
    ], default='dubai')
    
    free_zone = models.CharField(_('free zone'), max_length=200, blank=True, help_text=_('If applicable'))
    
    # Company size categorization (affects PDPL obligations scale)
    COMPANY_SIZE_CHOICES = [
        ('micro', 'Micro (1-9 employees)'),
        ('small', 'Small (10-49 employees)'),
        ('medium', 'Medium (50-249 employees)'),
        ('large', 'Large (250+ employees)'),
    ]
    company_size = models.CharField(_('company size'), max_length=20, choices=COMPANY_SIZE_CHOICES, default='small')
    
    employee_count = models.PositiveIntegerField(_('employee count'), default=0)
    annual_turnover_aed = models.DecimalField(_('annual turnover (AED)'), max_digits=15, decimal_places=2, null=True, blank=True)
    
    # Industry/Sector - determines specific PDPL considerations
    SECTOR_CHOICES = [
        ('technology', 'Technology / IT'),
        ('healthcare', 'Healthcare / Medical'),
        ('financial', 'Financial Services / Banking'),
        ('education', 'Education'),
        ('retail', 'Retail / E-commerce'),
        ('real_estate', 'Real Estate'),
        ('hospitality', 'Hospitality / Tourism'),
        ('government', 'Government / Semi-Government'),
        ('legal', 'Legal Services'),
        ('logistics', 'Logistics / Transportation'),
        ('manufacturing', 'Manufacturing'),
        ('media', 'Media / Advertising'),
        ('telecommunications', 'Telecommunications'),
        ('energy', 'Energy / Utilities'),
        ('construction', 'Construction'),
        ('food_beverage', 'Food & Beverage'),
        ('other', 'Other'),
    ]
    sector = models.CharField(_('business sector'), max_length=30, choices=SECTOR_CHOICES, default='other')
    
    # Personal Data Processing Scope
    processes_personal_data = models.BooleanField(_('processes personal data'), default=True)
    processes_sensitive_data = models.BooleanField(_('processes sensitive personal data'), default=False)
    SENSITIVE_DATA_TYPES = [
        ('biometric', 'Biometric Data'),
        ('health', 'Health Data'),
        ('financial', 'Financial Data'),
        ('children', 'Children\'s Data'),
        ('criminal', 'Criminal Conviction Data'),
        ('ethnic', 'Ethnic Origin Data'),
        ('political', 'Political Opinions'),
        ('religion', 'Religious Beliefs'),
        ('genetic', 'Genetic Data'),
    ]
    sensitive_data_types = models.JSONField(_('sensitive data types'), default=list, blank=True)

    # Data subjects served
    DATA_SUBJECT_CHOICES = [
        ('employees', 'Employees'),
        ('customers', 'Customers / Clients'),
        ('visitors', 'Website Visitors'),
        ('patients', 'Patients'),
        ('students', 'Students'),
        ('tenants', 'Tenants'),
        ('vendors', 'Vendors / Suppliers'),
        ('children', 'Children (under 18)'),
    ]
    data_subject_types = models.JSONField(_('data subject types'), default=list, blank=True)
    
    estimated_data_subjects = models.PositiveIntegerField(_('estimated data subjects'), default=0, help_text=_('Estimated number of individuals whose data you process'))
    
    # Cross-border data transfer
    cross_border_transfer = models.BooleanField(_('transfers data across borders'), default=False)
    transfer_countries = models.JSONField(_('transfer countries'), default=list, blank=True)
    
    # Data Protection Officer
    has_dpo = models.BooleanField(_('has appointed a DPO'), default=False)
    dpo_name = models.CharField(_('DPO name'), max_length=255, blank=True)
    dpo_email = models.EmailField(_('DPO email'), blank=True)
    dpo_phone = models.CharField(_('DPO phone'), max_length=50, blank=True)
    dpo_is_external = models.BooleanField(_('DPO is external/outsourced'), default=False)
    
    # Existing compliance measures
    has_privacy_policy = models.BooleanField(_('has existing privacy policy'), default=False)
    has_data_processing_agreement = models.BooleanField(_('has data processing agreements'), default=False)
    has_consent_mechanism = models.BooleanField(_('has consent management mechanism'), default=False)
    has_breach_plan = models.BooleanField(_('has data breach response plan'), default=False)
    has_retention_policy = models.BooleanField(_('has data retention policy'), default=False)
    
    # PDPL Scope
    IS_CONTROLLER = 'controller'
    IS_PROCESSOR = 'processor'
    IS_BOTH = 'both'
    PDPL_ROLE_CHOICES = [
        (IS_CONTROLLER, _('Data Controller')),
        (IS_PROCESSOR, _('Data Processor')),
        (IS_BOTH, _('Both Controller and Processor')),
    ]
    pdpl_role = models.CharField(_('PDPL role'), max_length=20, choices=PDPL_ROLE_CHOICES, default=IS_CONTROLLER)
    
    # Registration with UAE Data Office
    registered_with_data_office = models.BooleanField(_('registered with UAE Data Office'), default=False)
    data_office_registration_number = models.CharField(_('registration number'), max_length=100, blank=True)
    
    # Onboarding completed
    onboarding_completed = models.BooleanField(_('onboarding completed'), default=False)
    onboarding_completed_at = models.DateTimeField(null=True, blank=True)
    
    # Logo and branding
    logo = models.ImageField(upload_to='company_logos/', blank=True, null=True)
    primary_color = models.CharField(_('primary brand color'), max_length=7, default='#1a73e8',
                                     validators=[RegexValidator(r'^#[0-9a-fA-F]{6}$', 'Enter a valid hex color')])

    class Meta:
        verbose_name = _('Company')
        verbose_name_plural = _('Companies')
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_compliance_gap_count(self):
        """Count unchecked compliance items."""
        gaps = 0
        if not self.has_privacy_policy: gaps += 1
        if not self.has_data_processing_agreement: gaps += 1
        if not self.has_consent_mechanism: gaps += 1
        if not self.has_breach_plan: gaps += 1
        if not self.has_retention_policy: gaps += 1
        if (self.processes_sensitive_data or self.cross_border_transfer) and not self.has_dpo:
            gaps += 1
        return gaps

    def requires_dpo(self):
        """Determine if PDPL mandates a DPO appointment for this company."""
        if self.processes_sensitive_data:
            return True
        if self.cross_border_transfer:
            return True
        if self.estimated_data_subjects >= 100000:
            return True
        if self.sector in ('healthcare', 'financial', 'telecommunications'):
            return True
        return False

    def get_risk_level(self):
        """Assess company's PDPL risk level."""
        score = 0
        if self.processes_sensitive_data: score += 3
        if self.cross_border_transfer: score += 2
        if self.estimated_data_subjects >= 10000: score += 2
        if self.estimated_data_subjects >= 100000: score += 3
        if 'children' in (self.data_subject_types or []): score += 3
        if not self.has_privacy_policy: score += 1
        if not self.has_dpo and self.requires_dpo(): score += 2
        if self.has_breach_plan: score -= 1
        if score >= 7: return 'critical'
        if score >= 5: return 'high'
        if score >= 3: return 'medium'
        return 'low'


class User(AbstractUser):
    """Extended user model linked to a company."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='users', null=True, blank=True)
    
    ROLE_CHOICES = [
        ('admin', _('Company Admin')),
        ('dpo', _('Data Protection Officer')),
        ('compliance', _('Compliance Manager')),
        ('legal', _('Legal Counsel')),
        ('staff', _('Staff Member')),
        ('auditor', _('External Auditor')),
    ]
    role = models.CharField(_('role'), max_length=20, choices=ROLE_CHOICES, default='staff')
    
    phone = models.CharField(_('phone'), max_length=50, blank=True)
    is_company_admin = models.BooleanField(default=False)
    
    # Security
    last_password_change = models.DateTimeField(null=True, blank=True)
    password_expiry_days = models.PositiveIntegerField(default=90)
    two_factor_enabled = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = _('User')
        verbose_name_plural = _('Users')

    def __str__(self):
        return f"{self.get_full_name()} ({self.company})"

    def is_dpo_or_admin(self):
        return self.role in ('admin', 'dpo') or self.is_company_admin


class DataProcessingActivity(TimestampMixin):
    """
    Records of Processing Activities (ROPA) - PDPL Article 12 requirement.
    Each company logs their data processing activities here.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='processing_activities')
    
    name = models.CharField(_('activity name'), max_length=255)
    description = models.TextField(_('description'))
    
    # Purpose
    PURPOSE_CHOICES = [
        ('recruitment', 'Recruitment & HR'),
        ('payroll', 'Payroll & Benefits'),
        ('customer_service', 'Customer Service'),
        ('marketing', 'Marketing & Advertising'),
        ('sales', 'Sales & CRM'),
        ('analytics', 'Analytics & Research'),
        ('legal_compliance', 'Legal Compliance'),
        ('security', 'Security & Fraud Prevention'),
        ('contract', 'Contract Performance'),
        ('healthcare', 'Healthcare Provision'),
        ('education', 'Education Services'),
        ('shipping', 'Shipping & Delivery'),
        ('other', 'Other'),
    ]
    purpose = models.CharField(_('processing purpose'), max_length=30, choices=PURPOSE_CHOICES)
    legal_basis = models.CharField(_('legal basis for processing'), max_length=30, choices=[
        ('consent', _('Consent (Art. 5)')),
        ('contract', _('Contract Performance (Art. 6)')),
        ('legal_obligation', _('Legal Obligation (Art. 7)')),
        ('vital_interest', _('Vital Interest (Art. 8)')),
        ('public_interest', _('Public Interest (Art. 9)')),
        ('legitimate_interest', _('Legitimate Interest (Art. 10)')),
    ])
    legal_basis_detail = models.TextField(_('legal basis detail'), blank=True)
    
    # Data categories
    data_categories = models.JSONField(_('data categories'), default=list, help_text=_('Categories of personal data collected'))
    sensitive_data_included = models.BooleanField(_('includes sensitive data'), default=False)
    sensitive_data_categories = models.JSONField(_('sensitive data categories'), default=list, blank=True)
    
    # Data subjects
    data_subject_categories = models.JSONField(_('data subject categories'), default=list)
    
    # Recipients
    internal_recipients = models.JSONField(_('internal recipients'), default=list, blank=True)
    external_recipients = models.JSONField(_('external recipients'), default=list, blank=True)
    processor_used = models.BooleanField(_('uses data processors'), default=False)
    processor_details = models.TextField(_('processor details'), blank=True)
    
    # Cross-border
    cross_border = models.BooleanField(_('cross-border transfer'), default=False)
    transfer_mechanism = models.CharField(_('transfer mechanism'), max_length=50, choices=[
        ('adequacy', _('Adequacy Decision')),
        ('scc', _('Standard Contractual Clauses')),
        ('binding_rules', _('Binding Corporate Rules')),
        ('consent', _('Explicit Consent')),
        ('contract', _('Contractual Necessity')),
        ('none', _('Not Applicable')),
    ], default='none')
    transfer_countries = models.JSONField(_('transfer countries'), default=list, blank=True)
    
    # Retention
    retention_period = models.CharField(_('retention period'), max_length=255, help_text=_('e.g., "3 years after contract end"'))
    retention_justification = models.TextField(_('retention justification'))
    
    # Security measures
    security_measures = models.JSONField(_('security measures'), default=list)
    
    # DPIA
    dpia_required = models.BooleanField(_('DPIA required'), default=False)
    dpia_completed = models.BooleanField(_('DPIA completed'), default=False)
    dpia_date = models.DateField(_('DPIA date'), null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(_('active'), default=True)
    approved_by_dpo = models.BooleanField(_('approved by DPO'), default=False)
    
    class Meta:
        verbose_name = _('Data Processing Activity')
        verbose_name_plural = _('Data Processing Activities')
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.company.name})"


class PDPLComplianceRequirement(TimestampMixin):
    """
    Master list of PDPL compliance requirements used for gap analysis.
    These map to specific articles in the UAE PDPL law.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    article_number = models.CharField(_('PDPL article'), max_length=20, help_text=_('e.g., Art. 5, Art. 12'))
    title = models.CharField(_('requirement title'), max_length=255)
    description = models.TextField(_('description'))
    
    CATEGORY_CHOICES = [
        ('lawful_basis', 'Lawful Basis for Processing'),
        ('consent', 'Consent Management'),
        ('data_subject_rights', 'Data Subject Rights'),
        ('controller_obligations', 'Controller Obligations'),
        ('processor_obligations', 'Processor Obligations'),
        ('data_protection', 'Data Protection & Security'),
        ('breach_notification', 'Data Breach Notification'),
        ('cross_border', 'Cross-Border Data Transfer'),
        ('dpo', 'Data Protection Officer'),
        ('records', 'Records of Processing'),
        ('dpia', 'Data Protection Impact Assessment'),
        ('privacy_policy', 'Privacy Policy & Transparency'),
        ('children', 'Children\'s Data Protection'),
        ('enforcement', 'Enforcement & Penalties'),
    ]
    category = models.CharField(_('category'), max_length=30, choices=CATEGORY_CHOICES)
    
    applicable_to = models.CharField(_('applicable to'), max_length=20, choices=[
        ('all', 'All Organizations'),
        ('controller', 'Controllers Only'),
        ('processor', 'Processors Only'),
        ('large', 'Large Organizations Only'),
        ('sensitive', 'Those Processing Sensitive Data'),
    ], default='all')
    
    is_mandatory = models.BooleanField(_('mandatory'), default=True)
    is_recommended = models.BooleanField(_('recommended best practice'), default=False)
    
    penalty_reference = models.CharField(_('penalty reference'), max_length=255, blank=True, help_text=_('Reference to PDPL penalty provisions'))
    
    guidance_notes = models.TextField(_('implementation guidance'), blank=True)
    checklist_items = models.JSONField(_('checklist items'), default=list)
    
    class Meta:
        verbose_name = _('PDPL Compliance Requirement')
        verbose_name_plural = _('PDPL Compliance Requirements')
        ordering = ['article_number', 'category']

    def __str__(self):
        return f"{self.article_number} - {self.title}"


class CompanyComplianceStatus(TimestampMixin):
    """
    Tracks each company's compliance status against each PDPL requirement.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='compliance_statuses')
    requirement = models.ForeignKey(PDPLComplianceRequirement, on_delete=models.CASCADE, related_name='company_statuses')
    
    STATUS_CHOICES = [
        ('compliant', _('Compliant')),
        ('partial', _('Partially Compliant')),
        ('non_compliant', _('Non-Compliant')),
        ('in_progress', _('In Progress')),
        ('not_applicable', _('Not Applicable')),
        ('not_started', _('Not Started')),
    ]
    status = models.CharField(_('status'), max_length=20, choices=STATUS_CHOICES, default='not_started')
    
    evidence = models.TextField(_('evidence/notes'), blank=True)
    evidence_file = models.FileField(upload_to='compliance_evidence/', blank=True, null=True)
    
    action_items = models.JSONField(_('action items'), default=list, blank=True)
    due_date = models.DateField(_('due date'), null=True, blank=True)
    
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='compliance_assignments')
    reviewed_by_dpo = models.BooleanField(default=False)
    dpo_notes = models.TextField(_('DPO review notes'), blank=True)
    
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = _('Company Compliance Status')
        verbose_name_plural = _('Company Compliance Statuses')
        unique_together = ['company', 'requirement']
        ordering = ['requirement__article_number']

    def __str__(self):
        return f"{self.company.name} - {self.requirement} [{self.status}]"

    def save(self, *args, **kwargs):
        if self.status == 'compliant' and not self.completed_at:
            self.completed_at = timezone.now()
        super().save(*args, **kwargs)
