"""
Compliance views for PDPL Compliance Tool.
"""
import io
from datetime import timedelta

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.generic import (
    CreateView, DetailView, ListView, TemplateView, UpdateView, View,
)
from django.db.models import Q, Count, Case, When, IntegerField

from app.core.models import Company, CompanyComplianceStatus, PDPLComplianceRequirement
from app.compliance.models import (
    ComplianceAssessment, AssessmentFinding, ComplianceTask,
    ComplianceCalendar, LawfulBasisAssessment,
)
from app.compliance.forms import (
    ComplianceAssessmentForm, AssessmentFindingForm, ComplianceTaskForm,
)
from app.compliance.utils import (
    calculate_compliance_score, generate_gap_analysis,
    get_upcoming_deadlines, assess_risk_level,
)


class ComplianceContextMixin(LoginRequiredMixin):
    """Mixin that adds company to context."""
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['company'] = self.request.user.company
        return ctx


class ComplianceOverviewView(ComplianceContextMixin, TemplateView):
    template_name = 'compliance/overview.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        company = self.request.user.company

        statuses = CompanyComplianceStatus.objects.filter(
            company=company
        ).select_related('requirement')
        ctx['compliance_statuses'] = statuses
        ctx['compliance_score'] = calculate_compliance_score(company)
        ctx['risk_level'] = assess_risk_level(company)

        # Group by category
        categories = {}
        for cat_key, cat_label in PDPLComplianceRequirement.CATEGORY_CHOICES:
            reqs = PDPLComplianceRequirement.objects.filter(category=cat_key, is_active=True)
            total = reqs.count()
            if total == 0:
                continue
            compliant = statuses.filter(
                requirement__category=cat_key, status='compliant'
            ).count()
            categories[cat_label] = {
                'total': total,
                'compliant': compliant,
                'pct': round((compliant / total) * 100) if total else 0,
            }
        ctx['requirements_by_category'] = categories
        ctx['gap_count'] = statuses.filter(status__in=('non_compliant', 'not_started')).count()
        ctx['gaps'] = generate_gap_analysis(company)[:10]
        ctx['upcoming'] = get_upcoming_deadlines(company)[:8]
        return ctx


class ComplianceRequirementDetailView(ComplianceContextMixin, DetailView):
    model = PDPLComplianceRequirement
    template_name = 'compliance/requirement_detail.html'
    context_object_name = 'requirement'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        company = self.request.user.company
        try:
            ctx['status'] = CompanyComplianceStatus.objects.get(
                company=company, requirement=self.object
            )
        except CompanyComplianceStatus.DoesNotExist:
            ctx['status'] = None
        ctx['company'] = company
        return ctx


class ComplianceAssessmentCreateView(ComplianceContextMixin, CreateView):
    model = ComplianceAssessment
    form_class = ComplianceAssessmentForm
    template_name = 'compliance/assessment_form.html'

    def form_valid(self, form):
        form.instance.company = self.request.user.company
        form.instance.assessed_by = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('compliance:assessment_detail', kwargs={'pk': self.object.pk})


class ComplianceAssessmentDetailView(ComplianceContextMixin, DetailView):
    model = ComplianceAssessment
    template_name = 'compliance/assessment_detail.html'
    context_object_name = 'assessment'

    def get_queryset(self):
        return super().get_queryset().filter(company=self.request.user.company)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['findings'] = self.object.findings.all()
        ctx['tasks'] = ComplianceTask.objects.filter(
            company=self.request.user.company
        ).order_by('due_date')[:20]
        return ctx


class ComplianceAssessmentListView(ComplianceContextMixin, ListView):
    model = ComplianceAssessment
    template_name = 'compliance/assessment_list.html'
    context_object_name = 'assessments'
    paginate_by = 15

    def get_queryset(self):
        return ComplianceAssessment.objects.filter(
            company=self.request.user.company
        ).order_by('-created_at')


class ComplianceTaskListView(ComplianceContextMixin, ListView):
    model = ComplianceTask
    template_name = 'compliance/task_list.html'
    context_object_name = 'tasks'
    paginate_by = 25

    def get_queryset(self):
        qs = ComplianceTask.objects.filter(company=self.request.user.company)
        status = self.request.GET.get('status')
        priority = self.request.GET.get('priority')
        if status:
            qs = qs.filter(status=status)
        if priority:
            qs = qs.filter(priority=priority)
        return qs.order_by('due_date')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['task_statuses'] = ComplianceTask.STATUS_CHOICES
        ctx['task_priorities'] = ComplianceTask.PRIORITY_CHOICES
        return ctx


class ComplianceTaskUpdateView(ComplianceContextMixin, UpdateView):
    model = ComplianceTask
    form_class = ComplianceTaskForm
    template_name = 'compliance/task_form.html'

    def get_queryset(self):
        return super().get_queryset().filter(company=self.request.user.company)

    def get_success_url(self):
        return reverse('compliance:task_list')


class GapAnalysisView(ComplianceContextMixin, TemplateView):
    template_name = 'compliance/gap_analysis.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        company = self.request.user.company
        gaps = generate_gap_analysis(company)
        ctx['gaps'] = gaps
        ctx['gap_count'] = len(gaps)
        ctx['critical_gaps'] = [g for g in gaps if g['priority'] == 'critical']
        ctx['high_gaps'] = [g for g in gaps if g['priority'] == 'high']
        ctx['compliance_score'] = calculate_compliance_score(company)
        ctx['risk_level'] = assess_risk_level(company)
        return ctx


class ExportComplianceReportView(ComplianceContextMixin, View):
    """Generate a PDF compliance report."""

    def get(self, request, *args, **kwargs):
        company = request.user.company
        score = calculate_compliance_score(company)
        risk = assess_risk_level(company)
        gaps = generate_gap_analysis(company)
        statuses = CompanyComplianceStatus.objects.filter(
            company=company
        ).select_related('requirement')

        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib import colors

            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4)
            styles = getSampleStyleSheet()
            story = []

            title_style = ParagraphStyle('CustomTitle', parent=styles['Title'], fontSize=18)
            story.append(Paragraph(f"PDPL Compliance Report - {company.name}", title_style))
            story.append(Paragraph(f"Generated: {timezone.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
            story.append(Spacer(1, 0.3 * inch))
            story.append(Paragraph(f"Overall Compliance Score: {score}%", styles['Heading2']))
            story.append(Paragraph(f"Risk Level: {risk.upper()}", styles['Heading3']))
            story.append(Spacer(1, 0.2 * inch))

            # Status summary table
            table_data = [['Article', 'Requirement', 'Status']]
            for s in statuses:
                table_data.append([
                    s.requirement.article_number,
                    s.requirement.title[:80],
                    s.get_status_display(),
                ])
            if len(table_data) > 1:
                table = Table(table_data, colWidths=[1 * inch, 4 * inch, 1.5 * inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('FONTSIZE', (0, 0), (-1, -1), 8),
                    'GRID',
                ]))
                story.append(table)

            doc.build(story)
            buffer.seek(0)
            return FileResponse(buffer, as_attachment=True, filename=f'pdpl_report_{company.name}.pdf')
        except ImportError:
            # Fallback: plain text
            content = f"PDPL Compliance Report\nCompany: {company.name}\nScore: {score}%\nRisk: {risk}\n\nGaps:\n"
            for g in gaps:
                content += f"[{g['priority'].upper()}] {g['recommendation']}\n"
            buffer = io.BytesIO(content.encode('utf-8'))
            return FileResponse(buffer, as_attachment=True, filename=f'pdpl_report_{company.name}.txt')
