"""
Policies views for PDPL Compliance Tool.
"""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views.generic import (
    CreateView, DetailView, ListView, TemplateView, UpdateView,
)
from django.db.models import Q

from app.core.models import Company
from app.policies.models import PolicyDocument, PolicyTemplate, ThirdPartyProcessor


class PolicyContextMixin(LoginRequiredMixin):
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['company'] = self.request.user.company
        return ctx


class PolicyDashboardView(PolicyContextMixin, TemplateView):
    template_name = 'policies/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        company = self.request.user.company
        ctx['policies'] = PolicyDocument.objects.filter(company=company).order_by('-updated_at')
        ctx['templates'] = PolicyTemplate.objects.filter(is_active=True)
        ctx['processors'] = ThirdPartyProcessor.objects.filter(company=company)
        ctx['expiring_policies'] = PolicyDocument.objects.filter(
            company=company, status='approved'
        ).order_by('review_date')[:5]
        return ctx


class PolicyListView(PolicyContextMixin, ListView):
    model = PolicyDocument
    template_name = 'policies/list.html'
    context_object_name = 'policies'
    paginate_by = 20

    def get_queryset(self):
        qs = PolicyDocument.objects.filter(company=self.request.user.company)
        ptype = self.request.GET.get('type')
        status = self.request.GET.get('status')
        if ptype:
            qs = qs.filter(policy_type=ptype)
        if status:
            qs = qs.filter(status=status)
        return qs.order_by('-updated_at')


class PolicyCreateView(PolicyContextMixin, CreateView):
    model = PolicyDocument
    template_name = 'policies/form.html'
    fields = ['title', 'policy_type', 'content', 'effective_date', 'review_date', 'language']

    def form_valid(self, form):
        form.instance.company = self.request.user.company
        form.instance.created_by = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('policies:detail', kwargs={'pk': self.object.pk})


class PolicyDetailView(PolicyContextMixin, DetailView):
    model = PolicyDocument
    template_name = 'policies/detail.html'
    context_object_name = 'policy'

    def get_queryset(self):
        return super().get_queryset().filter(company=self.request.user.company)


class PolicyUpdateView(PolicyContextMixin, UpdateView):
    model = PolicyDocument
    template_name = 'policies/form.html'
    fields = ['title', 'content', 'status', 'effective_date', 'review_date']

    def get_queryset(self):
        return super().get_queryset().filter(company=self.request.user.company)

    def get_success_url(self):
        return reverse('policies:detail', kwargs={'pk': self.object.pk})


class PolicyTemplateListView(PolicyContextMixin, ListView):
    model = PolicyTemplate
    template_name = 'policies/template_list.html'
    context_object_name = 'templates'

    def get_queryset(self):
        return PolicyTemplate.objects.filter(is_active=True)


class PolicyFromTemplateView(PolicyContextMixin, CreateView):
    model = PolicyDocument
    template_name = 'policies/form.html'
    fields = ['title', 'effective_date', 'review_date']

    def dispatch(self, request, *args, **kwargs):
        self.template_obj = get_object_or_404(PolicyTemplate, pk=kwargs['template_pk'], is_active=True)
        return super().dispatch(request, *args, **kwargs)

    def get_initial(self):
        company = self.request.user.company
        content = self.template_obj.template_content
        content = content.replace('{{company_name}}', company.name)
        content = content.replace('{{dpo_name}}', company.dpo_name or 'DPO')
        content = content.replace('{{dpo_email}}', company.dpo_email or '')
        return {
            'title': self.template_obj.title,
            'content': content,
            'policy_type': self.template_obj.policy_type,
        }

    def form_valid(self, form):
        form.instance.company = self.request.user.company
        form.instance.created_by = self.request.user
        form.instance.policy_type = self.template_obj.policy_type
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('policies:detail', kwargs={'pk': self.object.pk})


class ThirdPartyProcessorListView(PolicyContextMixin, ListView):
    model = ThirdPartyProcessor
    template_name = 'policies/processor_list.html'
    context_object_name = 'processors'

    def get_queryset(self):
        return ThirdPartyProcessor.objects.filter(company=self.request.user.company)


class ThirdPartyProcessorCreateView(PolicyContextMixin, CreateView):
    model = ThirdPartyProcessor
    template_name = 'policies/processor_form.html'
    fields = [
        'processor_name', 'processor_country', 'processor_website',
        'contact_person', 'contact_email', 'contact_phone',
        'services_description', 'data_categories_shared',
        'data_processing_agreement_signed', 'dpa_date', 'dpa_expiry',
        'security_certifications', 'risk_level', 'notes',
    ]

    def form_valid(self, form):
        form.instance.company = self.request.user.company
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('policies:processor_list')
