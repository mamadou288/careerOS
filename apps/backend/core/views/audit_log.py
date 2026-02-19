from rest_framework import viewsets
from rest_framework.permissions import IsAdminUser
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter, SearchFilter
from auditlog.models import LogEntry

from core.serializers import (
    LogEntryListSerializer,
    LogEntryDetailSerializer,
)


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API ViewSet for viewing audit logs.

    Provides read-only access to audit log entries for administrators.
    Supports filtering, searching, and ordering.

    Endpoints:
        GET /api/audit-logs/ - List all audit log entries
        GET /api/audit-logs/{id}/ - Retrieve a specific audit log entry

    Filtering:
        - content_type: Filter by content type ID
        - action: Filter by action type (0=Create, 1=Update, 2=Delete, 3=Access)
        - actor: Filter by actor (user) ID

    Ordering:
        - timestamp (default: -timestamp for newest first)
        - action
        - content_type

    Search:
        - object_repr: Search by object representation
        - object_pk: Search by object primary key
    """
    queryset = LogEntry.objects.all().select_related(
        'content_type', 'actor'
    ).order_by('-timestamp')
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    filterset_fields = {
        'content_type': ['exact'],
        'action': ['exact'],
        'actor': ['exact', 'isnull'],
        'timestamp': ['exact', 'gte', 'lte', 'date'],
    }
    search_fields = ['object_repr', 'object_pk']
    ordering_fields = ['timestamp', 'action', 'content_type']
    ordering = ['-timestamp']

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'retrieve':
            return LogEntryDetailSerializer
        return LogEntryListSerializer
