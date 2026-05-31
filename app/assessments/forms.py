"""
Forms for the assessments app.
"""
from django import forms
from app.assessments.models import SelfAssessment, AssessmentAnswer


class SelfAssessmentForm(forms.ModelForm):
    class Meta:
        model = SelfAssessment
        fields = ['title', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class AssessmentAnswerForm(forms.ModelForm):
    class Meta:
        model = AssessmentAnswer
        fields = ['answer_value', 'evidence_notes', 'evidence_file']
        widgets = {
            'evidence_notes': forms.Textarea(attrs={'rows': 3}),
            'answer_value': forms.Textarea(attrs={'rows': 2}),
        }
