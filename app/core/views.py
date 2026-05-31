"""
Core views for PDPL Compliance Tool.

Contains the main dashboard, onboarding wizard, settings, and activity views.
"""
from datetime import timedelta

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Count, Q
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.views.generic import FormView, ListView, TemplateView, UpdateView
from django.views.generic.edit import FormMixin

from app.common.models import ActivityLog

from .models import (
    Company,
    CompanyComplianceStatus,
    PDPLComplianceRequirement,
)


class DashboardContextMixin(LoginRequiredMixin):
    """
    Mixin that adds the current user's company to context.

    Requires login. Redirects to onboarding if the user's company
    has not yet completed onboarding.
    """

    def dispatch(self, request, *args, **kwargs):
        """Redirect to onboarding if company setup is incomplete."""
        if request.user.is_authenticated:
            try:
                company = request.user.company
                if company and not company.onboarding_completed:
                    return HttpResponseRedirect(reverse('onboarding'))
            except Company.DoesNotExist:
                return HttpResponseRedirect(reverse('onboarding'))
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        """Add the user's company to template context."""
        context = super().get_context_data(**kwargs)
        context['company'] = self.request.user.company
        return context


# ---------------------------------------------------------------------------
# Compliance score helper
# ---------------------------------------------------------------------------

def calculate_compliance_score(company):
    """
    Calculate compliance percentage for a company.

    Returns (score_float, compliant_count, total_applicable).
    Score is 0-100. 0 if no applicable requirements exist.
    """
    statuses = CompanyComplianceStatus.objects.filter(
        company=company,
    ).exclude(status='not_applicable')

    total = statuses.count()
    if total == 0:
        return 0.0, 0, 0

    compliant = statuses.filter(status='compliant').count()
    score = (compliant / total) * 100
    return round(score, 1), compliant, total


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

class DashboardView(DashboardContextMixin, TemplateView):
    """
    Main dashboard view.

    Shows compliance overview: score, risk level, recent activity,
    upcoming deadlines, DSAR stats, task summary, compliance by category,
    and recent findings.
    """

    template_name = 'dashboard/index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        company = context['company']

        # Compliance score
        score, compliant_count, total_applicable = calculate_compliance_score(company)
        context['compliance_score'] = score
        context['compliance_compliant_count'] = compliant_count
        context['compliance_total_applicable'] = total_applicable

        # Risk level
        context['risk_level'] = company.get_risk_level()

        # Recent activities
        context['recent_activities'] = (
            ActivityLog.objects.filter(
                company=company,
            ).select_related('actor')
            .order_by('-created_at')[:10]
        )

        # Upcoming deadlines (next 30 days)
        today = timezone.now().date()
        thirty_days = today + timedelta(days=30)
        try:
            from app.compliance.models import ComplianceCalendar
            upcoming = (
                ComplianceCalendar.objects.filter(
                    company=company,
                    event_date__gte=today,
                    event_date__lte=thirty_days,
                    status='scheduled',
                )
                .order_by('event_date')[:10]
            )
        except ImportError:
            upcoming = []
        context['upcoming_deadlines'] = upcoming

        # DSAR stats
        try:
            from app.dsar.models import DataSubjectRequest
            dsar_qs = DataSubjectRequest.objects.filter(company=company)
            context['dsar_stats'] = {
                'total': dsar_qs.count(),
                'pending': dsar_qs.filter(
                    status__in=('received', 'acknowledged', 'in_review')
                ).count(),
                'overdue': sum(1 for ds in dsar_qs if hasattr(ds, 'is_overdue') and ds.is_overdue()),
            }
        except ImportError:
            context['dsar_stats'] = {'total': 0, 'pending': 0, 'overdue': 0}

        # Task summary
        try:
            from app.compliance.models import ComplianceTask
            task_qs = ComplianceTask.objects.filter(company=company)
            context['task_summary'] = {
                'total': task_qs.count(),
                'pending': task_qs.filter(
                    status__in=('pending', 'in_progress')
                ).count(),
                'completed': task_qs.filter(status='completed').count(),
                'overdue': task_qs.filter(status='overdue').count(),
            }
        except ImportError:
            context['task_summary'] = {
                'total': 0, 'pending': 0, 'completed': 0, 'overdue': 0,
            }

        # Compliance by category
        try:
            category_statuses = (
                CompanyComplianceStatus.objects.filter(
                    company=company,
                )
                .exclude(status='not_applicable')
                .values('requirement__category')
                .annotate(
                    total=Count('id'),
                    compliant=Count('id', filter=Q(status='compliant')),
                )
                .order_by('requirement__category')
            )
            context['compliance_by_category'] = [
                {
                    'category': item['requirement__category'],
                    'total': item['total'],
                    'compliant': item['compliant'],
                    'score': round(
                        (item['compliant'] / item['total']) * 100, 1
                    ) if item['total'] > 0 else 0,
                }
                for item in category_statuses
            ]
        except Exception:
            context['compliance_by_category'] = []

        # Recent findings
        try:
            from app.compliance.models import AssessmentFinding
            context['recent_findings'] = (
                AssessmentFinding.objects.filter(
                    assessment__company=company,
                )
                .select_related('requirement', 'assessment')
                .order_by('-created_at')[:5]
            )
        except ImportError:
            context['recent_findings'] = []

        return context


# ---------------------------------------------------------------------------
# Onboarding Wizard
# ---------------------------------------------------------------------------

class CompanyOnboardingView(LoginRequiredMixin, FormView):
    """
    Multi-step onboarding wizard (steps 1-4).

    Uses Django sessions to track the current step and accumulate data.
    On completion marks the company as onboarded and creates initial
    compliance requirement records.
    """

    template_name = 'dashboard/onboarding.html'

    # Session key for storing onboarding data between steps
    SESSION_KEY = 'onboarding_data'
    ONBOARDING_STEPS = 4

    def get(self, request, *args, **kwargs):
        """Ensure step is valid in session on GET."""
        if self.SESSION_KEY not in request.session:
            request.session[self.SESSION_KEY] = {'step': 1}
        return super().get(request, *args, **kwargs)

    # ------------------------------------------------------------------
    # Dynamic form class per step
    # ------------------------------------------------------------------

    def get_form_class(self):
        """Return a dynamic form class appropriate for the current step."""
        from django import forms

        step = self._get_step()

        if step == 1:
            return self._build_step1_form
        elif step == 2:
            return self._build_step2_form
        elif step == 3:
            return self._build_step3_form
        else:
            return self._build_step4_form

    def get_form(self, form_class=None):
        """Instantiate the form for the current step."""
        step = self._get_step()

        if step == 1:
            return self._build_step1_form()(**self.get_form_kwargs())
        elif step == 2:
            return self._build_step2_form()(**self.get_form_kwargs())
        elif step == 3:
            return self._build_step3_form()(**self.get_form_kwargs())
        else:
            return self._build_step4_form()(**self.get_form_kwargs())

    # ---- Step 1: Basic company info ----

    @staticmethod
    def _build_step1_form():
        from django import forms
        from .models import Company

        class Step1Form(forms.Form):
            name = forms.CharField(
                label=_('Company name'),
                max_length=255,
                widget=forms.TextInput(attrs={'placeholder': _('e.g., Acme Corp')}),
            )
            emirate = forms.ChoiceField(
                label=_('Emirate'),
                choices=Company._meta.get_field('emirate').choices,
            )
            sector = forms.ChoiceField(
                label=_('Business sector'),
                choices=Company._meta.get_field('sector').choices,
            )
            company_size = forms.ChoiceField(
                label=_('Company size'),
                choices=Company.COMPANY_SIZE_CHOICES,
            )
            employee_count = forms.IntegerField(
                label=_('Employee count'),
                min_value=0,
                initial=0,
            )
        return Step1Form

    # ---- Step 2: Data processing scope ----

    @staticmethod
    def _build_step2_form():
        from django import forms

        SENSITIVE_CHOICES = [
            ('biometric', _('Biometric Data')),
            ('health', _('Health Data')),
            ('financial', _('Financial Data')),
            ('children', _("Children's Data")),
            ('criminal', _('Criminal Conviction Data')),
            ('ethnic', _('Ethnic Origin Data')),
            ('political', _('Political Opinions')),
            ('religion', _('Religious Beliefs')),
            ('genetic', _('Genetic Data')),
        ]

        SUBJECT_CHOICES = [
            ('employees', _('Employees')),
            ('customers', _('Customers / Clients')),
            ('visitors', _('Website Visitors')),
            ('patients', _('Patients')),
            ('students', _('Students')),
            ('tenants', _('Tenants')),
            ('vendors', _('Vendors / Suppliers')),
            ('children', _('Children (under 18)')),
        ]

        class Step2Form(forms.Form):
            processes_personal_data = forms.BooleanField(
                label=_('Processes personal data'),
                required=False,
                initial=True,
            )
            processes_sensitive_data = forms.BooleanField(
                label=_('Processes sensitive personal data'),
                required=False,
            )
            sensitive_data_types = forms.MultipleChoiceField(
                label=_('Sensitive data types'),
                choices=SENSITIVE_CHOICES,
                required=False,
                widget=forms.CheckboxSelectMultiple,
            )
            data_subject_types = forms.MultipleChoiceField(
                label=_('Data subject types'),
                choices=SUBJECT_CHOICES,
                required=False,
                widget=forms.CheckboxSelectMultiple,
            )
            estimated_data_subjects = forms.IntegerField(
                label=_('Estimated number of data subjects'),
                min_value=0,
                initial=0,
            )
            cross_border_transfer = forms.BooleanField(
                label=_('Transfers data across borders'),
                required=False,
            )
        return Step2Form

    # ---- Step 3: Current compliance measures ----

    @staticmethod
    def _build_step3_form():
        from django import forms

        class Step3Form(forms.Form):
            has_privacy_policy = forms.BooleanField(
                label=_('Has existing privacy policy'),
                required=False,
            )
            has_data_processing_agreement = forms.BooleanField(
                label=_('Has data processing agreements'),
                required=False,
            )
            has_consent_mechanism = forms.BooleanField(
                label=_('Has consent management mechanism'),
                required=False,
            )
            has_breach_plan = forms.BooleanField(
                label=_('Has data breach response plan'),
                required=False,
            )
            has_retention_policy = forms.BooleanField(
                label=_('Has data retention policy'),
                required=False,
            )
            has_dpo = forms.BooleanField(
                label=_('Has appointed a Data Protection Officer'),
                required=False,
            )
        return Step3Form

    # ---- Step 4: Review & confirm ----

    @staticmethod
    def _build_step4_form():
        from django import forms

        class Step4Form(forms.Form):
            confirm = forms.BooleanField(
                label=_('I confirm that the information provided is accurate and complete'),
                required=True,
            )
        return Step4Form

    # ------------------------------------------------------------------
    # Shared helpers
    # ------------------------------------------------------------------

    def _get_step(self):
        """Return the current onboarding step (1-4) from session."""
        return self.request.session.get(self.SESSION_KEY, {}).get('step', 1)

    def _set_step(self, step):
        """Persist the current step in the session."""
        data = self.request.session.get(self.SESSION_KEY, {})
        data['step'] = step
        self.request.session[self.SESSION_KEY] = data
        self.request.session.modified = True

    def _get_saved_data(self):
        """Return all data saved in session so far."""
        return self.request.session.get(self.SESSION_KEY, {})

    def _save_step_data(self, form_data):
        """Merge the validated form data for the current step into session."""
        data = self._get_saved_data()
        data.update({k: v for k, v in form_data.items() if k != 'step'})
        data['step'] = self._get_step()
        self.request.session[self.SESSION_KEY] = data
        self.request.session.modified = True

    def get_initial(self):
        """Pre-populate form with previously saved data."""
        saved = self._get_saved_data()
        step = self._get_step()

        field_map = {
            1: ['name', 'emirate', 'sector', 'company_size', 'employee_count'],
            2: [
                'processes_personal_data', 'processes_sensitive_data',
                'sensitive_data_types', 'data_subject_types',
                'estimated_data_subjects', 'cross_border_transfer',
            ],
            3: [
                'has_privacy_policy', 'has_data_processing_agreement',
                'has_consent_mechanism', 'has_breach_plan',
                'has_retention_policy', 'has_dpo',
            ],
        }

        initial = {}
        for field in field_map.get(step, []):
            if field in saved:
                initial[field] = saved[field]
        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['step'] = self._get_step()
        context['total_steps'] = self.ONBOARDING_STEPS
        context['step_progress'] = int(
            (context['step'] / context['total_steps']) * 100
        )
        if context['step'] == 4:
            context['review_data'] = self._get_saved_data()
        return context

    def form_valid(self, form):
        """Save step data and advance, or complete onboarding on step 4."""
        self._save_step_data(form.cleaned_data)
        step = self._get_step()

        if step < self.ONBOARDING_STEPS:
            self._set_step(step + 1)
            return HttpResponseRedirect(reverse('onboarding'))
        else:
            return self._complete_onboarding()

    def _complete_onboarding(self):
        """Apply session data to the Company, mark onboarded, seed records."""
        data = self._get_saved_data()
        company = self.request.user.company

        if company:
            # Step 1 fields
            for field in ('name', 'emirate', 'sector', 'company_size', 'employee_count'):
                if field in data and data[field] not in (None, ''):
                    setattr(company, field, data[field])

            # Step 2 fields
            for field in (
                'processes_personal_data', 'processes_sensitive_data',
                'estimated_data_subjects', 'cross_border_transfer',
            ):
                if field in data:
                    setattr(company, field, data[field])

            for json_field in ('sensitive_data_types', 'data_subject_types'):
                if json_field in data:
                    setattr(company, json_field, data[json_field])

            # Step 3 fields
            for field in (
                'has_privacy_policy', 'has_data_processing_agreement',
                'has_consent_mechanism', 'has_breach_plan',
                'has_retention_policy', 'has_dpo',
            ):
                if field in data:
                    setattr(company, field, data[field])

            # Mark onboarding complete
            company.onboarding_completed = True
            company.onboarding_completed_at = timezone.now()
            company.save()

        # Create initial compliance status entries
        self._seed_compliance_requirements(company)

        # Log the onboarding event
        ActivityLog.objects.create(
            company=company,
            actor=self.request.user,
            activity_type=ActivityLog.ActivityType.ONBOARDING,
            description=_('Company onboarding completed.'),
        )

        # Clean up session
        if self.SESSION_KEY in self.request.session:
            del self.request.session[self.SESSION_KEY]

        return HttpResponseRedirect(reverse('dashboard'))

    def _seed_compliance_requirements(self, company):
        """
        Create CompanyComplianceStatus records for every PDPLComplianceRequirement
        that is applicable to this company.
        """
        requirements = PDPLComplianceRequirement.objects.filter(
            Q(applicable_to='all') |
            Q(applicable_to=company.pdpl_role if company.pdpl_role in ('controller', 'processor') else '') |
            Q(applicable_to='large', company_size='large') |
            Q(applicable_to='sensitive', processes_sensitive_data=True))

        for req in requirements:
            CompanyComplianceStatus.objects.get_or_create(
                company=company,
                requirement=req,
                defaults={'status': 'not_started'},
            )


# ---------------------------------------------------------------------------
# Company Settings
# ---------------------------------------------------------------------------

class CompanySettingsView(DashboardContextMixin, UserPassesTestMixin, UpdateView):
    """
    View for updating company settings.

    Only accessible by company admins.
    """

    model = Company
    template_name = 'dashboard/settings.html'
    success_url = reverse_lazy('settings')

    # All editable Company fields
    fields = [
        'name', 'trade_license_number', 'established_year', 'website',
        'emirate', 'free_zone', 'company_size', 'employee_count',
        'annual_turnover_aed', 'sector',
        'processes_personal_data', 'processes_sensitive_data',
        'sensitive_data_types', 'data_subject_types',
        'estimated_data_subjects', 'cross_border_transfer',
        'transfer_countries',
        'has_dpo', 'dpo_name', 'dpo_email', 'dpo_phone', 'dpo_is_external',
        'has_privacy_policy', 'has_data_processing_agreement',
        'has_consent_mechanism', 'has_breach_plan', 'has_retention_policy',
        'pdpl_role', 'registered_with_data_office',
        'data_office_registration_number',
        'logo', 'primary_color',
    ]

    def test_func(self):
        """Only company admins may edit settings."""
        return self.request.user.is_company_admin or self.request.user.role == 'admin'

    def get_object(self, queryset=None):
        """Return the current user's company."""
        return self.request.user.company

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['company'] = self.request.user.company
        return context

    def form_valid(self, form):
        """Log the settings update activity."""
        response = super().form_valid(form)
        ActivityLog.objects.create(
            company=self.object,
            actor=self.request.user,
            activity_type=ActivityLog.ActivityType.SETTING,
            description=_('Company settings updated.'),
        )
        return response


# ---------------------------------------------------------------------------
# Activity List
# ---------------------------------------------------------------------------

class ActivityListView(DashboardContextMixin, ListView):
    """
    Paginated list of activity log entries for the current company.
    """

    model = ActivityLog
    template_name = 'dashboard/activity.html'
    context_object_name = 'activities'
    paginate_by = 25

    def get_queryset(self):
        return (
            ActivityLog.objects.filter(
                company=self.request.user.company,
            ).select_related('actor', 'company')
            .order_by('-created_at')
        )
