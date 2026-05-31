"""
DSAR app URLs.
"""
from django.urls import path
from app.dsar import views

app_name = 'dsar'

urlpatterns = [
    path('', views.DSARDashboardView.as_view(), name='dashboard'),
    path('requests/', views.DSARListView.as_view(), name='list'),
    path('requests/create/', views.DSARCreateView.as_view(), name='create'),
    path('requests/<uuid:pk>/', views.DSARDetailView.as_view(), name='detail'),
    path('requests/<uuid:pk>/process/', views.DSARProcessView.as_view(), name='process'),
    path('requests/<uuid:dsar_pk>/communicate/', views.DSARCommunicateView.as_view(), name='communicate'),
    path('consent/', views.ConsentRecordListView.as_view(), name='consent_list'),
    path('consent/create/', views.ConsentRecordCreateView.as_view(), name='consent_create'),
    path('consent/<uuid:pk>/withdraw/', views.ConsentWithdrawView.as_view(), name='consent_withdraw'),
    path('breaches/', views.DataBreachListView.as_view(), name='breach_list'),
    path('breaches/create/', views.DataBreachCreateView.as_view(), name='breach_create'),
    path('breaches/<uuid:pk>/', views.DataBreachDetailView.as_view(), name='breach_detail'),
]
