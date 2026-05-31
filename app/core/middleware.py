"""
Middleware for PDPL Compliance Tool.

- AuditLogMiddleware: Logs authenticated user actions (create/update/delete)
  to the ActivityLog for auditable trail and dashboard activity feed.
- RateLimitMiddleware: Basic rate limiting backed by Django cache to prevent
  brute-force / enumeration abuse. Tracks requests per IP per minute.
"""
import logging

from django.conf import settings
from django.core.cache import cache
from django.http import HttpResponse
from django.utils.translation import gettext_lazy as _

import app.common.models as common_models

from app.core.models import Company

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Defaults (override via Django settings if desired)
# ---------------------------------------------------------------------------
RATE_LIMIT_REQUESTS = getattr(settings, 'RATE_LIMIT_REQUESTS_PER_MINUTE', 60)
RATE_LIMIT_TIMEOUT = getattr(settings, 'RATE_LIMIT_WINDOW_SECONDS', 60)
RATE_LIMIT_PATH_WHITELIST = getattr(settings, 'RATE_LIMIT_PATH_WHITELIST', ('/admin/', '/static/', '/media/'))

# Actions that are considered "write / mutation" operations
_WRITE_METHODS = {'POST', 'PUT', 'PATCH', 'DELETE'}


def _get_client_ip(request):
    """Return the client IP address, respecting common proxy headers."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        # First entry is the original client IP
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR', '0.0.0.0')
    return ip


# ---------------------------------------------------------------------------
# AuditLogMiddleware
# ---------------------------------------------------------------------------

class AuditLogMiddleware:
    """
    Log authenticated user mutations (create/update/delete) to ActivityLog.

    Middleware is instantiated once; ``__init__`` receives the next
    callable in the MRO.  ``process_view`` intercepts the view *before*
    it executes and records the action if the HTTP method indicates
    a data mutation.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        """Inspect the view and log modifications."""
        try:
            if not request.user.is_authenticated:
                return None

            if request.method not in _WRITE_METHODS:
                return None

            # Identify the actor, their company, and the target entity.
            actor = request.user

            # Resolve company - handle direct ForeignKey relation or fallback
            try:
                company = actor.company
            except Exception:
                company = None

            # Determine the target entity type and ID from view kwargs.
            entity_type = ''
            entity_id = None
            for key in ('pk', 'id', 'uuid', 'company_id'):
                if key in view_kwargs:
                    entity_id = view_kwargs.get(key)
                    break

            # Derive entity type from the view name or model when available.
            view_name = getattr(view_func, '__name__', '')
            model = getattr(view_func, 'model', None)
            if model is not None:
                entity_type = model.__name__
            elif view_name:
                entity_type = view_name

            # Build a human-readable description based on HTTP method.
            action_map = {
                'POST': _('created'),
                'PUT': _('updated'),
                'PATCH': _('partially updated'),
                'DELETE': _('deleted'),
            }
            verb = action_map.get(request.method, _('modified'))
            description = _('User "%(user)s" %(verb)s %(entity)s') % {
                'user': str(actor),
                'verb': verb,
                'entity': entity_type,
            }

            # Write the log.
            common_models.ActivityLog.objects.create(
                company=company,
                actor=actor,
                activity_type=common_models.ActivityLog.ActivityType.COMPLIANCE,
                description=description,
                entity_type=entity_type,
                entity_id=entity_id,
                is_public=True,
            )
        except Exception:
            # Never break user experience because a log write fails.
            logger.exception('AuditLogMiddleware: failed to create activity log entry')

        return None


# ---------------------------------------------------------------------------
# RateLimitMiddleware
# ---------------------------------------------------------------------------

class RateLimitMiddleware:
    """
    Basic rate limiting middleware using Django cache.

    Tracks the number of requests from each IP address within a
    configurable time window (default: 60 seconds).  Requests exceeding
    the limit receive a ``429 Too Many Responses`` with a Retry-After
    header.

    Paths matching ``RATE_LIMIT_PATH_WHITELIST`` are exempt.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        client_ip = _get_client_ip(request)

        # Skip whitelisted paths.
        for exempt in RATE_LIMIT_PATH_WHITELIST:
            if request.path.startswith(exempt):
                return self.get_response(request)

        # Skip non-rate-limited methods (read-only).
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return self.get_response(request)

        cache_key = f'ratelimit:{client_ip}'
        request_count = cache.get(cache_key)

        if request_count is None:
            cache.set(cache_key, 1, RATE_LIMIT_TIMEOUT)
            request_count = 1

        if request_count >= RATE_LIMIT_REQUESTS:
            response = HttpResponse(
                _('Too many requests. Please try again later.'),
                status=429,
                content_type='text/plain; charset=utf-8',
            )
            response['Retry-After'] = str(RATE_LIMIT_TIMEOUT)
            response['X-RateLimit-Limit'] = str(RATE_LIMIT_REQUESTS)
            response['X-RateLimit-Remaining'] = '0'
            return response

        # Increment counter (re-set to refresh TTL).
        cache.set(cache_key, request_count + 1, RATE_LIMIT_TIMEOUT)

        response = self.get_response(request)

        # Expose rate-limit headers on successful responses too.
        remaining = max(0, RATE_LIMIT_REQUESTS - (request_count + 1))
        response['X-RateLimit-Limit'] = str(RATE_LIMIT_REQUESTS)
        response['X-RateLimit-Remaining'] = str(remaining)

        return response
