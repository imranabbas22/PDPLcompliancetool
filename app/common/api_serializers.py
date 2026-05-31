"""
API serializers for the PDPL Compliance Tool.
"""
from rest_framework import serializers
from app.core.models import Company, CompanyComplianceStatus, PDPLComplianceRequirement
from app.dsar.models import DataSubjectRequest


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = [
            'id', 'name', 'emirate', 'sector', 'company_size',
            'employee_count', 'processes_personal_data', 'processes_sensitive_data',
            'has_dpo', 'has_privacy_policy', 'has_breach_plan',
        ]
        read_only_fields = ['id']


class ComplianceStatusSerializer(serializers.ModelSerializer):
    requirement_title = serializers.CharField(source='requirement.title', read_only=True)
    article_number = serializers.CharField(source='requirement.article_number', read_only=True)

    class Meta:
        model = CompanyComplianceStatus
        fields = ['id', 'requirement', 'requirement_title', 'article_number', 'status', 'evidence', 'due_date', 'completed_at']
        read_only_fields = ['id']


class DataSubjectRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSubjectRequest
        fields = [
            'id', 'request_id', 'request_type', 'status', 'requester_name',
            'requester_email', 'date_received', 'deadline_date', 'date_completed',
        ]
        read_only_fields = ['id', 'request_id', 'deadline_date']
