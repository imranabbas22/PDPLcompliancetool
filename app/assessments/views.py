"""
Assessments views for PDPL Compliance Tool.
"""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse
from django.views.generic import (
    CreateView, DetailView, ListView, TemplateView, UpdateView,
)
from app.assessments.models import (
    SelfAssessment, AssessmentAnswer, AssessmentQuestion,
    AssessmentRecommendation, AssessmentSection,
)
from app.assessments.forms import SelfAssessmentForm, AssessmentAnswerForm


class AssessmentContextMixin(LoginRequiredMixin):
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['company'] = self.request.user.company
        return ctx


class AssessmentDashboardView(AssessmentContextMixin, TemplateView):
    template_name = 'assessments/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        company = self.request.user.company
        ctx['assessments'] = SelfAssessment.objects.filter(company=company).order_by('-created_at')[:10]
        ctx['total_questions'] = AssessmentQuestion.objects.filter(is_active=True).count()
        ctx['sections'] = AssessmentSection.objects.filter(is_active=True).order_by('order')
        return ctx


class SelfAssessmentListView(AssessmentContextMixin, ListView):
    model = SelfAssessment
    template_name = 'assessments/list.html'
    context_object_name = 'assessments'
    paginate_by = 15

    def get_queryset(self):
        return SelfAssessment.objects.filter(company=self.request.user.company).order_by('-created_at')


class SelfAssessmentCreateView(AssessmentContextMixin, CreateView):
    model = SelfAssessment
    form_class = SelfAssessmentForm
    template_name = 'assessments/form.html'

    def form_valid(self, form):
        form.instance.company = self.request.user.company
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('assessments:answer', kwargs={'pk': self.object.pk})


class SelfAssessmentAnswerView(AssessmentContextMixin, TemplateView):
    template_name = 'assessments/answer.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        assessment = SelfAssessment.objects.get(pk=kwargs['pk'], company=self.request.user.company)
        ctx['assessment'] = assessment
        section = AssessmentSection.objects.filter(is_active=True).order_by('order').first()
        if section:
            ctx['questions'] = section.questions.filter(is_active=True).order_by('order')
            ctx['section'] = section
        return ctx

    def post(self, request, *args, **kwargs):
        assessment = SelfAssessment.objects.get(pk=kwargs['pk'], company=request.user.company)
        for key, value in request.POST.items():
            if key.startswith('question_'):
                q_id = key.replace('question_', '')
                try:
                    question = AssessmentQuestion.objects.get(pk=q_id)
                    answer, created = AssessmentAnswer.objects.get_or_create(
                        company=request.user.company,
                        question=question,
                        defaults={
                            'self_assessment': assessment,
                            'answer_value': value,
                            'answered_by': request.user,
                        },
                    )
                    if not created:
                        answer.answer_value = value
                        answer.answered_by = request.user
                        answer.save()
                except AssessmentQuestion.DoesNotExist:
                    pass
        return self.get(request, *args, **kwargs)


class SelfAssessmentDetailView(AssessmentContextMixin, DetailView):
    model = SelfAssessment
    template_name = 'assessments/detail.html'
    context_object_name = 'assessment'

    def get_queryset(self):
        return super().get_queryset().filter(company=self.request.user.company)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['answers'] = AssessmentAnswer.objects.filter(
            self_assessment=self.object
        ).select_related('question')
        ctx['recommendations'] = AssessmentRecommendation.objects.filter(
            self_assessment=self.object
        ).order_by('priority')
        return ctx
