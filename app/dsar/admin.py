"""
DSAR admin configuration.
"""
from django.contrib import admin
from app.dsar.models import DataSubjectRequest, DSARCommunication, DSARWorkflowStep, ConsentRecord, DataBreachRecord


@admin.register(DataSubjectRequest)
class DataSubjectRequestAdmin(admin.ModelAdmin):
    list_display = ['request_id', 'company', 'request_type', 'requester_name', 'status', 'date_received', 'deadline_date']
    list_filter = ['status', 'request_type', 'company']
    search_fields = ['request_id', 'requester_name', 'requester_email']
    readonly_fields = ['request_id', 'created_at', 'updated_at']
    date_hierarchy = 'date_received'


@admin.register(DSARCommunication)
class DSARCommunicationAdmin(admin.ModelAdmin):
    list_display = ['request', 'communication_type', 'direction', 'sent_by', 'sent_at']
    list_filter = ['communication_type', 'direction']


@admin.register(DSARWorkflowStep)
class DSARWorkflowStepAdmin(admin.ModelAdmin):
    list_display = ['request', 'step_name', 'step_order', 'status', 'due_date']
    list_filter = ['status']


@admin.register(ConsentRecord)
class ConsentRecordAdmin(admin.ModelAdmin):
    list_display = ['company', 'data_subject_email', 'consent_type', 'consent_given', 'consent_date', 'is_active']
    list_filter = ['is_active', 'consent_type', 'consent_method']
    search_fields = ['data_subject_name', 'data_subject_email']


@admin.register(DataBreachRecord)
class DataBreachRecordAdmin(admin.ModelAdmin):
    list_display = ['breach_id', 'company', 'title', 'severity', 'breach_date', 'status']
    list_filter = ['severity', 'status', 'breach_type']
    search_fields = ['title', 'description']
    readonly_fields = ['breach_id']
