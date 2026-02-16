from django.urls import path
from .views import OrganizationDashboardView

app_name = 'organizations'

urlpatterns = [
    path('dashboard/', OrganizationDashboardView.as_view(), name='dashboard'),
]
