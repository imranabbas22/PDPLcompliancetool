from django.urls import path
from app.assessments import views

app_name = 'assessments'

urlpatterns = [
    path('', views.AssessmentDashboardView.as_view(), name='dashboard'),
    path('list/', views.SelfAssessmentListView.as_view(), name='list'),
    path('create/', views.SelfAssessmentCreateView.as_view(), name='create'),
    path('<uuid:pk>/answer/', views.SelfAssessmentAnswerView.as_view(), name='answer'),
    path('<uuid:pk>/', views.SelfAssessmentDetailView.as_view(), name='detail'),
]
