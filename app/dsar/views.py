"""
DSAR (Data Subject Access Request) views for PDPL Compliance Tool.
Handles data subject rights requests, consent management, and breach records.
"""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.generic import (
    CreateView, DetailView, ListView, TemplateView, UpdateView,
)
from django.db.models import Q, Count

from app.core.models import Company
from app.dsar.models import (
    DataSubjectRequest, DSARCommunication, ConsentRecord, DataBreachRecord,
)
from app.dsar.forms import (
    DataSubjectRequestForm, DSARProcessForm, DSARCommunicationForm,
    ConsentRecordForm, DataBreachForm,
)
from app.dsar.utils import (
    calculate_deadline, get_overdue_requests, check_breach_notification_deadline,
)


class DSARContextMixin(LoginRequiredMixin):
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['company'] = self.request.user.company
        return ctx


class DSARDashboardView(DSARContextMixin, TemplateView):
    template_name = 'dsar/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        company = self.request.user.company
        today = timezone.now().date()

        all_requests = DataSubjectRequest.objects.filter(company=company)
        ctx['total_requests'] = all_requests.count()
        ctx['pending_requests'] = all_requests.filter(
            status__in=('received', 'acknowledged', 'in_review')
        ).count()
        ctx['overdue_requests'] = get_overdue_requests(company).count()
        ctx['fulfilled_requests'] = all_requests.filter(status='fulfilled').count()

        # By type
        ctx['requests_by_type'] = dict(
            all_requests.values_list('request_type').annotate(count=Count('id')).order_by('request_type')
        )

        # Recent requests
        ctx['recent_requests'] = all_requests.order_by('-date_received')[:10]

        # Breaches
        all_breaches = DataBreachRecord.objects.filter(company=company)
        ctx['total_breaches'] = all_breaches.count()
        ctx['open_breaches'] = all_breaches.exclude(status__in=('resolved', 'closed')).count()

        # Consent records
        ctx['active_consents'] = ConsentRecord.objects.filter(
            company=company, is_active=True
        ).count()

        return ctx


class DSARListView(DSARContextMixin, ListView):
    model = DataSubjectRequest
    template_name = 'dsar/list.html'
    context_object_name = 'requests'
    paginate_by = 25

    def get_queryset(self):
        qs = DataSubjectRequest.objects.filter(company=self.request.user.company)
        status = self.request.GET.get('status')
        req_type = self.request.GET.get('request_type')
        if status:
            qs = qs.filter(status=status)
        if req_type:
            qs = qs.filter(request_type=req_type)
        return qs.order_by('-date_received')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['request_statuses'] = DataSubjectRequest.STATUS_CHOICES
        ctx['request_types'] = DataSubjectRequest.REQUEST_TYPE_CHOICES
        return ctx


class DSARCreateView(DSARContextMixin, CreateView):
    model = DataSubjectRequest
    form_class = DataSubjectRequestForm
    template_name = 'dsar/form.html'

    def form_valid(self, form):
        form.instance.company = self.request.user.company
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('dsar:detail', kwargs={'pk': self.object.pk})


class DSARDetailView(DSARContextMixin, DetailView):
    model = DataSubjectRequest
    template_name = 'dsar/detail.html'
    context_object_name = 'dsar'

    def get_queryset(self):
        return super().get_queryset().filter(company=self.request.user.company)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['communications'] = self.object.communications.order_by('-sent_at')[:20]
        ctx['workflow_steps'] = self.object.workflow_steps.order_by('step_order')
        ctx['is_overdue'] = self.object.is_overdue()
        ctx['days_remaining'] = self.object.days_remaining()
        return ctx


class DSARProcessView(DSARContextMixin, UpdateView):
    model = DataSubjectRequest
    form_class = DSARProcessForm
    template_name = 'dsar/process.html'

    def get_queryset(self):
        return super().get_queryset().filter(company=self.request.user.company)

    def get_success_url(self):
        return reverse('dsar:detail', kwargs={'pk': self.object.pk})


class DSARCommunicateView(DSARContextMixin, CreateView):
    model = DSARCommunication
    form_class = DSARCommunicationForm
    template_name = 'dsar/communicate_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.dsar_obj = get_object_or_404(
            DataSubjectRequest,
            pk=kwargs['dsar_pk'],
            company=request.user.company,
        )
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.request = self.dsar_obj
        form.instance.sent_by = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('dsar:detail', kwargs={'pk': self.dsar_obj.pk})


class ConsentRecordListView(DSARContextMixin, ListView):
    model = ConsentRecord
    template_name = 'dsar/consent_list.html'
    context_object_name = 'consents'
    paginate_by = 25

    def get_queryset(self):
        qs = ConsentRecord.objects.filter(company=self.request.user.company)
        active = self.request.GET.get('active')
        if active == 'yes':
            qs = qs.filter(is_active=True)
        elif active == 'no':
            qs = qs.filter(is_active=False)
        return qs.order_by('-consent_date')


class ConsentRecordCreateView(DSARContextMixin, CreateView):
    model = ConsentRecord
    form_class = ConsentRecordForm
    template_name = 'dsar/consent_form.html'

    def form_valid(self, form):
        form.instance.company = self.request.user.company
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('dsar:consent_list')


class ConsentWithdrawView(DSARContextMixin, UpdateView):
    model = ConsentRecord
    fields = ['is_active', 'withdrawal_date', 'withdrawal_method']
    template_name = 'dsar/consent_withdraw.html'

    def get_queryset(self):
        return super().get_queryset().filter(company=self.request.user.company)

    def form_valid(self, form):
        form.instance.is_active = False
        form.instance.withdrawal_date = timezone.now()
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('dsar:consent_list')


class DataBreachListView(DSARContextMixin, ListView):
    model = DataBreachRecord
    template_name = 'dsar/breach_list.html'
    context_object_name = 'breaches'
    paginate_by = 25

    def get_queryset(self):
        return DataBreachRecord.objects.filter(
            company=self.request.user.company
        ).order_by('-breach_date')


class DataBreachCreateView(DSARContextMixin, CreateView):
    model = DataBreachRecord
    form_class = DataBreachForm
    template_name = 'dsar/breach_form.html'

    def form_valid(self, form):
        form.instance.company = self.request.user.company
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('dsar:breach_detail', kwargs={'pk': self.object.pk})


class DataBreachDetailView(DSARContextMixin, DetailView):
    model = DataBreachRecord
    template_name = 'dsar/breach_detail.html'
    context_object_name = 'breach'

    def get_queryset(self):
        return super().get_queryset().filter(company=self.request.user.company)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['notification_overdue'] = self.object.is_notification_overdue()
        ctx['hours_since_discovery'] = self.object.hours_since_discovery()
        return ctx
