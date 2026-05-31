"""
Audit admin configuration.
"""
from django.contrib import admin
from app.audit.models import AuditLog, EvidenceItem, AuditSchedule, AuditFindingRecord, DataRetentionSchedule


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['created_at', 'company', 'user', 'action', 'entity_type', 'severity']
    list_filter = ['action', 'severity', 'entity_type']
    search_fields = ['entity_name', 'description']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'


@admin.register(EvidenceItem)
class EvidenceItemAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'evidence_type', 'verified', 'submitted_by', 'created_at']
    list_filter = ['evidence_type', 'verified']


@admin.register(AuditSchedule)
class AuditScheduleAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'audit_type', 'scheduled_date', 'status']
    list_filter = ['audit_type', 'status']


@admin.register(AuditFindingRecord)
class AuditFindingRecordAdmin(admin.ModelAdmin):
    list_display = ['finding_title', 'audit_schedule', 'severity', 'status']
    list_filter = ['severity', 'status']


@admin.register(DataRetentionSchedule)
class DataRetentionScheduleAdmin(admin.ModelAdmin):
    list_display = ['data_category', 'company', 'retention_period_months', 'next_review_date', 'status']
    list_filter = ['status']
