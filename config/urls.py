"""
URL Configuration for PDPL Compliance Tool
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

from app.common.health import HealthCheckView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('health/', HealthCheckView.as_view(), name='health_check'),
    path('', RedirectView.as_view(url='/dashboard/', permanent=False)),
    path('dashboard/', include('app.core.urls')),
    path('auth/', include('app.core.auth_urls')),
    path('compliance/', include('app.compliance.urls')),
    path('assessments/', include('app.assessments.urls')),
    path('policies/', include('app.policies.urls')),
    path('dsar/', include('app.dsar.urls')),
    path('audit/', include('app.audit.urls')),
    path('api/', include('app.common.api_urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
