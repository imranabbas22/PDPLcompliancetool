"""
Forms for the compliance app.
"""
from django import forms
from django.utils.translation import gettext_lazy as _
from app.compliance.models import ComplianceAssessment, AssessmentFinding, ComplianceTask


class ComplianceAssessmentForm(forms.ModelForm):
    class Meta:
        model = ComplianceAssessment
        fields = ['title', 'description', 'assessment_type', 'due_date']
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class AssessmentFindingForm(forms.ModelForm):
    class Meta:
        model = AssessmentFinding
        fields = [
            'requirement', 'finding_title', 'description',
            'severity', 'recommendation', 'evidence', 'due_date',
        ]
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
            'recommendation': forms.Textarea(attrs={'rows': 3}),
            'evidence': forms.Textarea(attrs={'rows': 3}),
        }


class ComplianceTaskForm(forms.ModelForm):
    class Meta:
        model = ComplianceTask
        fields = ['title', 'description', 'priority', 'status', 'category', 'assigned_to', 'due_date', 'notes']
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }
