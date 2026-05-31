"""
REST API views for the PDPL Compliance Tool.
"""
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from app.core.models import Company, CompanyComplianceStatus, PDPLComplianceRequirement
from app.dsar.models import DataSubjectRequest


class CompanyPermissions(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj == request.user.company


class CompanyViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated, CompanyPermissions]
    lookup_field = 'pk'

    def get_queryset(self):
        return Company.objects.filter(pk=self.request.user.company.pk)

    def get_serializer_class(self):
        from app.common.api_serializers import CompanySerializer
        return CompanySerializer


class ComplianceStatusViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'pk'

    def get_queryset(self):
        return CompanyComplianceStatus.objects.filter(
            company=self.request.user.company
        ).select_related('requirement')

    def get_serializer_class(self):
        from app.common.api_serializers import ComplianceStatusSerializer
        return ComplianceStatusSerializer


class DataSubjectRequestViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'pk'

    def get_queryset(self):
        return DataSubjectRequest.objects.filter(company=self.request.user.company)

    def get_serializer_class(self):
        from app.common.api_serializers import DataSubjectRequestSerializer
        return DataSubjectRequestSerializer


class DashboardStatsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        company = request.user.company
        from app.compliance.utils import calculate_compliance_score, assess_risk_level
        return Response({
            'compliance_score': calculate_compliance_score(company),
            'risk_level': assess_risk_level(company),
            'company_name': company.name,
        })


class PDPLArticlesView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        articles = PDPLComplianceRequirement.objects.filter(is_active=True).values(
            'article_number', 'title', 'description', 'category', 'is_mandatory'
        ).order_by('article_number')
        return Response(list(articles))
