from django.urls import path
from core.views import AuditLogViewSet

app_name = 'core'

urlpatterns = [
    # Audit log endpoints
    path('audit-logs/', AuditLogViewSet.as_view({'get': 'list'}), name='audit-log-list'),
    path('audit-logs/<int:pk>/', AuditLogViewSet.as_view({'get': 'retrieve'}), name='audit-log-detail'),
]
