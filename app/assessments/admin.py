"""
Assessments admin configuration.
"""
from django.contrib import admin
from app.assessments.models import (
    AssessmentQuestion, AssessmentSection, SelfAssessment,
    AssessmentAnswer, AssessmentRecommendation,
)


@admin.register(AssessmentQuestion)
class AssessmentQuestionAdmin(admin.ModelAdmin):
    list_display = ['question_text_preview', 'question_type', 'category', 'weight', 'is_active', 'order']
    list_filter = ['question_type', 'category', 'is_active']
    search_fields = ['question_text']

    def question_text_preview(self, obj):
        return obj.question_text[:100]
    question_text_preview.short_description = 'Question'


@admin.register(AssessmentSection)
class AssessmentSectionAdmin(admin.ModelAdmin):
    list_display = ['title', 'order', 'is_active', 'question_count']
    filter_horizontal = ['questions']

    def question_count(self, obj):
        return obj.questions.count()


@admin.register(SelfAssessment)
class SelfAssessmentAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'status', 'overall_score', 'risk_rating', 'created_at']
    list_filter = ['status', 'risk_rating']


@admin.register(AssessmentAnswer)
class AssessmentAnswerAdmin(admin.ModelAdmin):
    list_display = ['company', 'question', 'score', 'reviewed']


@admin.register(AssessmentRecommendation)
class AssessmentRecommendationAdmin(admin.ModelAdmin):
    list_display = ['title', 'self_assessment', 'priority', 'status']
    list_filter = ['priority', 'status']
