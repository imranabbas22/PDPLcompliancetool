"""
Forms for PDPL Compliance Tool.

Provides forms for the multi-step onboarding wizard, company settings,
and user registration with company creation.
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.utils.translation import gettext_lazy as _

from app.core.models import Company, DataProcessingActivity, PDPLComplianceRequirement, User


# ---------------------------------------------------------------------------
# Onboarding Step Forms (ModelForms)
# ---------------------------------------------------------------------------

class CompanyOnboardingStep1Form(forms.ModelForm):
    """
    Step 1 of onboarding: basic company identification fields.

    Collects company name, emirate, sector, and size classification
    needed for PDPL applicability assessment.
    """

    class Meta:
        model = Company
        fields = [
            'name',
            'emirate',
            'sector',
            'company_size',
            'employee_count',
            'trade_license_number',
            'established_year',
            'website',
            'annual_turnover_aed',
            'free_zone',
            'pdpl_role',
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': _('e.g., Acme Trading LLC'),
                'class': 'form-control',
            }),
            'website': forms.URLInput(attrs={
                'placeholder': _('https://example.com'),
                'class': 'form-control',
            }),
            'trade_license_number': forms.TextInput(attrs={
                'placeholder': _('e.g., CN-1234567'),
                'class': 'form-control',
            }),
        }
        labels = {
            'name': _('Company Name'),
            'annual_turnover_aed': _('Annual Turnover (AED)'),
            'pdpl_role': _('PDPL Role'),
        }


class CompanyOnboardingStep2Form(forms.Form):
    """
    Step 2 of onboarding: data processing scope assessment.

    This step collects JSON/lists data that spans multiple Company fields,
    so it uses a plain Form rather than ModelForm to handle the
    sensitive_data_types and data_subject_types multi-select inputs.
    """

    processes_sensitive_data = forms.BooleanField(
        label=_('Do you process sensitive personal data?'),
        required=False,
        help_text=_(
            'Sensitive data includes biometric, health, financial, '
            'children\'s, criminal, ethnic, political, religious, or genetic data.'
        ),
    )
    sensitive_data_types = forms.MultipleChoiceField(
        label=_('Types of sensitive data processed'),
        choices=Company.SENSITIVE_DATA_TYPES,
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )
    data_subject_types = forms.MultipleChoiceField(
        label=_('Categories of data subjects'),
        choices=Company.DATA_SUBJECT_CHOICES,
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )
    estimated_data_subjects = forms.IntegerField(
        label=_('Estimated number of data subjects'),
        min_value=0,
        initial=0,
        help_text=_('Approximate number of individuals whose personal data you process'),
    )
    cross_border_transfer = forms.BooleanField(
        label=_('Do you transfer data outside the UAE?'),
        required=False,
    )
    transfer_countries = forms.CharField(
        label=_('Destination countries (comma-separated)'),
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': _('e.g., United States, United Kingdom, India'),
        }),
        help_text=_('List countries where personal data is transferred'),
    )


class CompanyOnboardingStep3Form(forms.Form):
    """
    Step 3 of onboarding: existing compliance measures.

    Captures what PDPL-related policies and processes the company
    already has in place, plus DPO appointment status.
    """

    has_privacy_policy = forms.BooleanField(
        label=_('Existing privacy policy'),
        required=False,
        help_text=_('A publicly available privacy policy conforming to PDPL Art. 4'),
    )
    has_data_processing_agreement = forms.BooleanField(
        label=_('Data processing agreements (DPAs) in place'),
        required=False,
        help_text=_('Written contracts with data processors (PDPL Art. 13-15)'),
    )
    has_consent_mechanism = forms.BooleanField(
        label=_('Consent management mechanism'),
        required=False,
        help_text=_('System for obtaining and recording data subject consent (PDPL Art. 5)'),
    )
    has_breach_plan = forms.BooleanField(
        label=_('Data breach response plan'),
        required=False,
        help_text=_('Procedure for breach detection, assessment, and notification (PDPL Art. 28-31)'),
    )
    has_retention_policy = forms.BooleanField(
        label=_('Data retention policy'),
        required=False,
        help_text=_('Documented retention periods for all personal data categories'),
    )
    dpo_name = forms.CharField(
        label=_('Name of Data Protection Officer (DPO)'),
        max_length=255,
        required=False,
    )
    dpo_email = forms.EmailField(
        label=_('DPO Email'),
        required=False,
    )
    dpo_phone = forms.CharField(
        label=_('DPO Phone'),
        max_length=50,
        required=False,
    )
    dpo_is_external = forms.BooleanField(
        label=_('DPO is external / outsourced'),
        required=False,
    )


# ---------------------------------------------------------------------------
# Company Settings Form
# ---------------------------------------------------------------------------

class CompanySettingsForm(forms.ModelForm):
    """
    Full company settings form for the settings/editing view.

    Includes all Company fields for comprehensive updates.

    Excludes automated/managed-only fields (id, timestamps, onboarding status).
    """

    class Meta:
        model = Company
        fields = [
            'name',
            'trade_license_number',
            'established_year',
            'website',
            'emirate',
            'free_zone',
            'company_size',
            'employee_count',
            'annual_turnover_aed',
            'sector',
            'processes_personal_data',
            'processes_sensitive_data',
            'sensitive_data_types',
            'data_subject_types',
            'estimated_data_subjects',
            'cross_border_transfer',
            'transfer_countries',
            'has_dpo',
            'dpo_name',
            'dpo_email',
            'dpo_phone',
            'dpo_is_external',
            'has_privacy_policy',
            'has_data_processing_agreement',
            'has_consent_mechanism',
            'has_breach_plan',
            'has_retention_policy',
            'pdpl_role',
            'registered_with_data_office',
            'data_office_registration_number',
            'logo',
            'primary_color',
        ]
        widgets = {
            'sensitive_data_types': forms.CheckboxSelectMultiple(
                choices=Company.SENSITIVE_DATA_TYPES,
            ),
            'data_subject_types': forms.CheckboxSelectMultiple(
                choices=Company.DATA_SUBJECT_CHOICES,
            ),
        }
        help_texts = {
            'primary_color': _('Hex colour code for company branding (e.g., #1a73e8)'),
            'free_zone': _('Leave blank if not in a free zone'),
        }

    def clean_sensitive_data_types(self):
        """Validate that sensitive_data_types is a list."""
        data = self.cleaned_data.get('sensitive_data_types', [])
        if isinstance(data, str):
            return [item.strip() for item in data.split(',') if item.strip()]
        return data

    def clean_data_subject_types(self):
        """Validate that data_subject_types is a list."""
        data = self.cleaned_data.get('data_subject_types', [])
        if isinstance(data, str):
            return [item.strip() for item in data.split(',') if item.strip()]
        return data

    def clean_transfer_countries(self):
        """Validate that transfer_countries is a list."""
        data = self.cleaned_data.get('transfer_countries', [])
        if isinstance(data, str):
            return [item.strip() for item in data.split(',') if item.strip()]
        return data


# ---------------------------------------------------------------------------
# Company Registration Form
# ---------------------------------------------------------------------------

class CompanyRegistrationForm(UserCreationForm):
    """
    Combined user + Company registration form.

    Creates a new User (using Django's built-in UserCreationForm) and
    an associated Company record in a single submission.
    The registering user is automatically set as the Company Admin.
    """

    # Company fields included in the registration form
    company_name = forms.CharField(
        label=_('Company Name'),
        max_length=255,
        widget=forms.TextInput(attrs={
            'placeholder': _('e.g., Acme Trading LLC'),
            'class': 'form-control',
        }),
    )
    emirate = forms.ChoiceField(
        label=_('Emirate'),
        choices=Company._meta.get_field('emirate').choices,
        initial='dubai',
    )
    sector = forms.ChoiceField(
        label=_('Business Sector'),
        choices=Company.SECTOR_CHOICES,
        initial='other',
    )
    company_size = forms.ChoiceField(
        label=_('Company Size'),
        choices=Company.COMPANY_SIZE_CHOICES,
        initial='small',
    )
    employee_count = forms.IntegerField(
        label=_('Employee Count'),
        min_value=0,
        initial=0,
    )

    # Additional user fields not in default UserCreationForm
    first_name = forms.CharField(
        label=_('First Name'),
        max_length=150,
        required=True,
    )
    last_name = forms.CharField(
        label=_('Last Name'),
        max_length=150,
        required=True,
    )
    phone = forms.CharField(
        label=_('Phone Number'),
        max_length=50,
        required=False,
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            'username', 'first_name', 'last_name', 'email',
            'phone', 'password1', 'password2',
            'company_name', 'emirate', 'sector', 'company_size',
            'employee_count',
        )

    def clean_email(self):
        """Ensure email is unique."""
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError(
                _('A user with this email address already exists.')
            )
        return email

    def save(self, commit=True):
        """
        Save the user and create associated Company.

        The user is marked as company_admin so they have full
        administrative access to their Company's data.
        """
        user = super().save(commit=False)
        user.is_company_admin = True
        user.role = 'admin'
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.phone = self.cleaned_data.get('phone', '')
        user.email = self.cleaned_data['email']

        if commit:
            user.save()

        company = Company.objects.create(
            name=self.cleaned_data['company_name'],
            emirate=self.cleaned_data['emirate'],
            sector=self.cleaned_data['sector'],
            company_size=self.cleaned_data['company_size'],
            employee_count=self.cleaned_data['employee_count'],
            pdpl_role='controller',
        )

        user.company = company
        if commit:
            user.save()

        return user
