"""
Health check and utility views.
"""
from django.http import JsonResponse
from django.views import View
from django.db import connection
from django.core.cache import cache


class HealthCheckView(View):
    """Health check endpoint for load balancers and monitoring."""

    def get(self, request):
        status = {'status': 'healthy', 'checks': {}}

        # Database check
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
            status['checks']['database'] = 'ok'
        except Exception as e:
            status['checks']['database'] = f'error: {str(e)}'
            status['status'] = 'unhealthy'

        # Cache check
        try:
            cache.set('health_check', 'ok', 10)
            if cache.get('health_check') == 'ok':
                status['checks']['cache'] = 'ok'
            else:
                status['checks']['cache'] = 'error: read/write mismatch'
                status['status'] = 'degraded'
        except Exception as e:
            status['checks']['cache'] = f'error: {str(e)}'
            status['status'] = 'degraded'

        http_status = 200 if status['status'] == 'healthy' else 503
        return JsonResponse(status, status=http_status)
