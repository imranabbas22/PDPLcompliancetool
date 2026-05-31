"""
Policies admin configuration.
"""
from django.contrib import admin
from app.policies.models import PolicyDocument, PolicyTemplate, PolicyApproval, PolicyAcknowledgment, ThirdPartyProcessor


@admin.register(PolicyDocument)
class PolicyDocumentAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'policy_type', 'version', 'status', 'effective_date', 'review_date']
    list_filter = ['policy_type', 'status', 'language', 'company']
    search_fields = ['title']


@admin.register(PolicyTemplate)
class PolicyTemplateAdmin(admin.ModelAdmin):
    list_display = ['title', 'policy_type', 'version', 'is_active']
    list_filter = ['policy_type', 'is_active']


@admin.register(PolicyApproval)
class PolicyApprovalAdmin(admin.ModelAdmin):
    list_display = ['policy', 'approver', 'approval_role', 'status', 'approved_at']
    list_filter = ['status', 'approval_role']


@admin.register(PolicyAcknowledgment)
class PolicyAcknowledgmentAdmin(admin.ModelAdmin):
    list_display = ['policy', 'user', 'acknowledged_at']
    list_filter = ['acknowledgment_method']


@admin.register(ThirdPartyProcessor)
class ThirdPartyProcessorAdmin(admin.ModelAdmin):
    list_display = ['processor_name', 'company', 'processor_country', 'risk_level', 'status', 'last_audit_date']
    list_filter = ['risk_level', 'status', 'processor_country']
    search_fields = ['processor_name']
