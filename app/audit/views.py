"""
Audit views for PDPL Compliance Tool.
"""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView, CreateView, TemplateView
from app.audit.models import AuditLog, EvidenceItem, AuditSchedule, DataRetentionSchedule


class AuditContextMixin(LoginRequiredMixin):
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['company'] = self.request.user.company
        return ctx


class AuditLogListView(AuditContextMixin, ListView):
    model = AuditLog
    template_name = 'audit/log_list.html'
    context_object_name = 'logs'
    paginate_by = 50

    def get_queryset(self):
        qs = AuditLog.objects.filter(company=self.request.user.company)
        action = self.request.GET.get('action')
        severity = self.request.GET.get('severity')
        if action:
            qs = qs.filter(action=action)
        if severity:
            qs = qs.filter(severity=severity)
        return qs.order_by('-created_at')


class EvidenceListView(AuditContextMixin, ListView):
    model = EvidenceItem
    template_name = 'audit/evidence_list.html'
    context_object_name = 'evidence_items'
    paginate_by = 25

    def get_queryset(self):
        return EvidenceItem.objects.filter(company=self.request.user.company).order_by('-created_at')


class EvidenceCreateView(AuditContextMixin, CreateView):
    model = EvidenceItem
    template_name = 'audit/evidence_form.html'
    fields = ['title', 'description', 'evidence_type', 'evidence_file', 'associated_requirement', 'expiry_date']

    def form_valid(self, form):
        form.instance.company = self.request.user.company
        form.instance.submitted_by = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('audit:evidence_list')


class AuditScheduleListView(AuditContextMixin, ListView):
    model = AuditSchedule
    template_name = 'audit/schedule_list.html'
    context_object_name = 'schedules'

    def get_queryset(self):
        return AuditSchedule.objects.filter(company=self.request.user.company).order_by('-scheduled_date')


class DataRetentionListView(AuditContextMixin, ListView):
    model = DataRetentionSchedule
    template_name = 'audit/retention_list.html'
    context_object_name = 'retention_items'

    def get_queryset(self):
        return DataRetentionSchedule.objects.filter(company=self.request.user.company).order_by('next_review_date')
