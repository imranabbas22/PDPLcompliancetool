from django.urls import path
from app.policies import views

app_name = 'policies'

urlpatterns = [
    path('', views.PolicyDashboardView.as_view(), name='dashboard'),
    path('list/', views.PolicyListView.as_view(), name='list'),
    path('create/', views.PolicyCreateView.as_view(), name='create'),
    path('<uuid:pk>/', views.PolicyDetailView.as_view(), name='detail'),
    path('<uuid:pk>/edit/', views.PolicyUpdateView.as_view(), name='edit'),
    path('templates/', views.PolicyTemplateListView.as_view(), name='templates'),
    path('from-template/<uuid:template_pk>/', views.PolicyFromTemplateView.as_view(), name='from_template'),
    path('processors/', views.ThirdPartyProcessorListView.as_view(), name='processor_list'),
    path('processors/create/', views.ThirdPartyProcessorCreateView.as_view(), name='processor_create'),
]
