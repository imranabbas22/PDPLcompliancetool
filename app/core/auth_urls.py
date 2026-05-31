"""
Authentication URL patterns for PDPL Compliance Tool.

Handles login, logout, password change, and company registration.
"""
from django.urls import path
from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordChangeView,
)

from .registration_view import CompanyRegistrationView


app_name = 'core_auth'

urlpatterns = [
    path(
        'login/',
        LoginView.as_view(
            template_name='auth/login.html',
            redirect_authenticated_user=True,
        ),
        name='login',
    ),
    path('logout/', LogoutView.as_view(), name='logout'),
    path(
        'password-change/',
        PasswordChangeView.as_view(
            template_name='auth/password_change.html',
        ),
        name='password_change',
    ),
    path('register/', CompanyRegistrationView.as_view(), name='register'),
]
