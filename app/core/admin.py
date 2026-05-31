"""
Django admin configuration for PDPL Compliance Tool core models.

Registers Company, User, DataProcessingActivity, PDPLComplianceRequirement,
and CompanyComplianceStatus with tailored ModelAdmin classes for efficient
administrative management.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _

from app.core.models import (
    Company,
    CompanyComplianceStatus,
    DataProcessingActivity,
    PDPLComplianceRequirement,
    User,
)


# ---------------------------------------------------------------------------
# Company Admin
# ---------------------------------------------------------------------------

@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    """Admin for Company model."""

    list_display = (
        'name',
        'emirate',
        'sector',
        'company_size',
        'pdpl_role',
        'onboarding_completed',
        'created_at',
    )
    list_filter = (
        'emirate',
        'sector',
        'company_size',
        'pdpl_role',
        'onboarding_completed',
        'processes_sensitive_data',
        'cross_border_transfer',
        'registered_with_data_office',
    )
    search_fields = (
        'name',
        'trade_license_number',
        'data_office_registration_number',
        'dpo_name',
        'dpo_email',
    )
    readonly_fields = ('id', 'created_at', 'updated_at', 'get_compliance_gap_count', 'get_risk_level')
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('id', 'name', 'trade_license_number', 'established_year', 'logo', 'primary_color'),
        }),
        (_('Location & Sector'), {
            'fields': ('emirate', 'free_zone', 'sector'),
        }),
        (_('Company Size'), {
            'fields': ('company_size', 'employee_count', 'annual_turnover_aed'),
        }),
        (_('PDPL Role & Scope'), {
            'fields': (
                'pdpl_role', 'processes_personal_data', 'processes_sensitive_data',
                'sensitive_data_types', 'data_subject_types', 'estimated_data_subjects',
            ),
        }),
        (_('Cross-Border Transfer'), {
            'fields': ('cross_border_transfer', 'transfer_countries'),
        }),
        (_('Data Protection Officer'), {
            'fields': ('has_dpo', 'dpo_name', 'dpo_email', 'dpo_phone', 'dpo_is_external'),
        }),
        (_('Existing Compliance Measures'), {
            'fields': (
                'has_privacy_policy', 'has_data_processing_agreement',
                'has_consent_mechanism', 'has_breach_plan', 'has_retention_policy',
            ),
        }),
        (_('UAE Data Office Registration'), {
            'fields': ('registered_with_data_office', 'data_office_registration_number'),
        }),
        (_('Metadata'), {
            'fields': ('onboarding_completed', 'onboarding_completed_at',
                       'get_compliance_gap_count', 'get_risk_level', 'created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


# ---------------------------------------------------------------------------
# User Admin
# ---------------------------------------------------------------------------

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Admin for the extended User model."""

    list_display = (
        'username', 'email', 'first_name', 'last_name',
        'company', 'role', 'is_company_admin', 'is_staff', 'is_active',
    )
    list_filter = ('role', 'is_company_admin', 'is_staff', 'is_active', 'company__sector')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'company__name', 'phone')
    list_select_related = ('company',)
    fieldsets = UserAdmin.fieldsets + (
        (_('Company Profile'), {
            'fields': ('company', 'role', 'phone', 'is_company_admin'),
        }),
        (_('Security'), {
            'fields': ('two_factor_enabled', 'last_password_change', 'password_expiry_days'),
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (_('Company'), {
            'fields': ('company', 'role'),
        }),
    )


# ---------------------------------------------------------------------------
# DataProcessingActivity Admin
# ---------------------------------------------------------------------------

@admin.register(DataProcessingActivity)
class DataProcessingActivityAdmin(admin.ModelAdmin):
    """Admin for DataProcessingActivity (ROPA) model."""

    list_display = (
        'name',
        'company',
        'purpose',
        'legal_basis',
        'sensitive_data_included',
        'cross_border',
        'is_active',
        'approved_by_dpo',
        'updated_at',
    )
    list_filter = (
        'purpose',
        'legal_basis',
        'sensitive_data_included',
        'cross_border',
        'is_active',
        'approved_by_dpo',
        'dpia_required',
        'dpia_completed',
    )
    search_fields = ('name', 'description', 'company__name')
    list_select_related = ('company',)
    readonly_fields = ('id', 'created_at', 'updated_at')
    fieldsets = (
        (_('General'), {
            'fields': ('id', 'company', 'name', 'description', 'is_active'),
        }),
        (_('Legal Basis'), {
            'fields': ('purpose', 'legal_basis', 'legal_basis_detail'),
        }),
        (_('Data'), {
            'fields': ('data_categories', 'sensitive_data_included', 'sensitive_data_categories'),
        }),
        (_('Data Subjects & Recipients'), {
            'fields': (
                'data_subject_categories', 'internal_recipients',
                'external_recipients', 'processor_used', 'processor_details',
            ),
        }),
        (_('Cross-Border Transfer'), {
            'fields': ('cross_border', 'transfer_mechanism', 'transfer_countries'),
        }),
        (_('Retention & Security'), {
            'fields': ('retention_period', 'retention_justification', 'security_measures'),
        }),
        (_('DPIA'), {
            'fields': ('dpia_required', 'dpia_completed', 'dpia_date'),
        }),
        (_('Approval'), {
            'fields': ('approved_by_dpo',),
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


# ---------------------------------------------------------------------------
# PDPLComplianceRequirement Admin
# ---------------------------------------------------------------------------

@admin.register(PDPLComplianceRequirement)
class PDPLComplianceRequirementAdmin(admin.ModelAdmin):
    """Admin for PDPLComplianceRequirement model."""

    list_display = (
        'article_number',
        'title',
        'category',
        'applicable_to',
        'is_mandatory',
        'is_recommended',
    )
    list_filter = (
        'category',
        'applicable_to',
        'is_mandatory',
        'is_recommended',
    )
    search_fields = ('article_number', 'title', 'description', 'penalty_reference')
    readonly_fields = ('id', 'created_at', 'updated_at')
    fieldsets = (
        (_('Identification'), {
            'fields': ('id', 'article_number', 'title'),
        }),
        (_('Details'), {
            'fields': ('description', 'category', 'guidance_notes', 'checklist_items'),
        }),
        (_('Applicability'), {
            'fields': ('applicable_to', 'is_mandatory', 'is_recommended'),
        }),
        (_('Enforcement'), {
            'fields': ('penalty_reference',),
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


# ---------------------------------------------------------------------------
# CompanyComplianceStatus Admin
# ---------------------------------------------------------------------------

@admin.register(CompanyComplianceStatus)
class CompanyComplianceStatusAdmin(admin.ModelAdmin):
    """Admin for CompanyComplianceStatus model."""

    list_display = (
        'company',
        'requirement',
        'status',
        'due_date',
        'assigned_to',
        'reviewed_by_dpo',
    )
    list_filter = (
        'status',
        'reviewed_by_dpo',
        'requirement__category',
    )
    search_fields = (
        'company__name',
        'requirement__title',
        'requirement__article_number',
        'evidence',
        'dpo_notes',
    )
    list_select_related = ('company', 'requirement', 'assigned_to')
    readonly_fields = ('id', 'created_at', 'updated_at', 'completed_at')
    fieldsets = (
        (_('Linkage'), {
            'fields': ('id', 'company', 'requirement'),
        }),
        (_('Status'), {
            'fields': ('status', 'evidence', 'evidence_file', 'action_items'),
        }),
        (_('Tracking'), {
            'fields': ('due_date', 'assigned_to', 'reviewed_by_dpo', 'dpo_notes'),
        }),
        (_('Completion'), {
            'fields': ('completed_at',),
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
