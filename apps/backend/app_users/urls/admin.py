from django.urls import path
from app_users.views import AdminDashboardAPIView

urlpatterns = [
    # Admin dashboard
    path('admin/dashboard/', AdminDashboardAPIView.as_view(),
         name='admin-dashboard'),
]
