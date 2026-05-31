from app.compliance.models import (
    ComplianceAssessment,
    AssessmentFinding,
    ComplianceTask,
    ComplianceCalendar,
    LawfulBasisAssessment,
)

from django.contrib import admin
from django.utils.translation import gettext_lazy as _


# --------------------------------------------------------------------------- #
# 1. ComplianceAssessment
# --------------------------------------------------------------------------- #

class AssessmentFindingInline(admin.TabularInline):
    model = AssessmentFinding
    extra = 0
    fields = ('finding_title', 'requirement', 'severity', 'status', 'due_date')
    readonly_fields = ('created_at',)


@admin.register(ComplianceAssessment)
class ComplianceAssessmentAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'company', 'assessment_type', 'status',
        'risk_level', 'overall_score', 'due_date', 'created_at',
    )
    list_filter = ('assessment_type', 'status', 'risk_level', 'company')
    search_fields = ('title', 'company__name', 'description')
    readonly_fields = ('id', 'created_at', 'updated_at')
    date_hierarchy = 'created_at'
    raw_id_fields = ('company', 'assessed_by')
    inlines = [AssessmentFindingInline]

    fieldsets = (
        (None, {
            'fields': ('id', 'company', 'title', 'description')
        }),
        (_('Assessment Details'), {
            'fields': ('assessment_type', 'status', 'start_date', 'due_date', 'completed_date')
        }),
        (_('Results'), {
            'fields': ('overall_score', 'risk_level', 'assessed_by', 'notes')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at')
        }),
    )


# --------------------------------------------------------------------------- #
# 2. AssessmentFinding
# --------------------------------------------------------------------------- #

@admin.register(AssessmentFinding)
class AssessmentFindingAdmin(admin.ModelAdmin):
    list_display = (
        'finding_title', 'assessment', 'requirement',
        'severity', 'status', 'due_date', 'resolved_date',
    )
    list_filter = ('severity', 'status', 'requirement__category')
    search_fields = ('finding_title', 'description', 'assessment__title')
    readonly_fields = ('id', 'created_at', 'updated_at')
    raw_id_fields = ('assessment', 'requirement', 'resolved_by')


# --------------------------------------------------------------------------- #
# 3. ComplianceTask
# --------------------------------------------------------------------------- #

@admin.register(ComplianceTask)
class ComplianceTaskAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'company', 'category', 'priority',
        'status', 'assigned_to', 'due_date', 'completed_date',
    )
    list_filter = ('priority', 'status', 'category', 'company')
    search_fields = ('title', 'description', 'company__name')
    readonly_fields = ('id', 'created_at', 'updated_at')
    date_hierarchy = 'due_date'
    raw_id_fields = ('company', 'assigned_to', 'related_requirement')


# --------------------------------------------------------------------------- #
# 4. ComplianceCalendar
# --------------------------------------------------------------------------- #

@admin.register(ComplianceCalendar)
class ComplianceCalendarAdmin(admin.ModelAdmin):
    list_display = (
        'event_title', 'company', 'event_type',
        'event_date', 'status', 'reminder_days',
    )
    list_filter = ('event_type', 'status', 'company')
    search_fields = ('event_title', 'company__name', 'description')
    readonly_fields = ('id', 'created_at', 'updated_at')
    date_hierarchy = 'event_date'
    raw_id_fields = ('company', 'created_by')


# --------------------------------------------------------------------------- #
# 5. LawfulBasisAssessment
# --------------------------------------------------------------------------- #

@admin.register(LawfulBasisAssessment)
class LawfulBasisAssessmentAdmin(admin.ModelAdmin):
    list_display = (
        'company', 'processing_activity', 'lawful_basis_used',
        'is_valid', 'assessed_by', 'assessed_at',
    )
    list_filter = ('lawful_basis_used', 'is_valid', 'company')
    search_fields = (
        'processing_activity__name', 'company__name', 'assessment_notes',
    )
    readonly_fields = ('id', 'created_at', 'updated_at')
    raw_id_fields = ('company', 'processing_activity', 'assessed_by')
