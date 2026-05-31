"""
Company registration view - creates company and first admin user.
"""
from django.contrib.auth import login
from django.views.generic import CreateView
from django.urls import reverse_lazy
from app.core.forms import CompanyRegistrationForm


class CompanyRegistrationView(CreateView):
    form_class = CompanyRegistrationForm
    template_name = 'auth/register.html'
    success_url = reverse_lazy('core:onboarding')

    def form_valid(self, form):
        response = super().form_valid(form)
        # Auto-login the newly created user
        login(self.request, self.object)
        return response
