"""
DSAR forms for PDPL Compliance Tool.
"""
from django import forms
from django.utils.translation import gettext_lazy as _
from app.dsar.models import DataSubjectRequest, DSARCommunication, ConsentRecord, DataBreachRecord


class DataSubjectRequestForm(forms.ModelForm):
    class Meta:
        model = DataSubjectRequest
        fields = [
            'request_type', 'requester_name', 'requester_email',
            'requester_phone', 'requester_relationship', 'description',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }


class DSARProcessForm(forms.ModelForm):
    class Meta:
        model = DataSubjectRequest
        fields = [
            'status', 'identity_verified', 'identity_method',
            'response_notes', 'rejection_reason', 'rejection_legal_basis',
        ]
        widgets = {
            'response_notes': forms.Textarea(attrs={'rows': 4}),
            'rejection_reason': forms.Textarea(attrs={'rows': 3}),
        }


class DSARCommunicationForm(forms.ModelForm):
    class Meta:
        model = DSARCommunication
        fields = ['communication_type', 'direction', 'subject', 'message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 5}),
        }


class ConsentRecordForm(forms.ModelForm):
    class Meta:
        model = ConsentRecord
        fields = [
            'data_subject_name', 'data_subject_email', 'consent_type',
            'purpose', 'consent_given', 'consent_method', 'consent_text',
        ]
        widgets = {
            'consent_text': forms.Textarea(attrs={'rows': 4}),
        }


class DataBreachForm(forms.ModelForm):
    class Meta:
        model = DataBreachRecord
        fields = [
            'title', 'description', 'breach_date', 'date_discovered',
            'breach_type', 'severity', 'data_categories_affected',
            'estimated_records_affected', 'root_cause', 'containment_actions',
            'remediation_actions', 'risk_to_subjects',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'breach_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'date_discovered': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'root_cause': forms.Textarea(attrs={'rows': 3}),
            'remediation_actions': forms.Textarea(attrs={'rows': 3}),
            'risk_to_subjects': forms.Textarea(attrs={'rows': 3}),
        }
