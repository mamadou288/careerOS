# Cookbook: Add a New API Endpoint

This cookbook provides a step-by-step guide for adding new Django REST Framework API endpoints to the backend. We'll walk through creating a complete CRUD API for a new resource, following the patterns established in this codebase.

## Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Step 1: Create the Model](#step-1-create-the-model)
- [Step 2: Create Serializers](#step-2-create-serializers)
- [Step 3: Create Views](#step-3-create-views)
- [Step 4: Configure URLs](#step-4-configure-urls)
- [Step 5: Add Permissions](#step-5-add-permissions)
- [Step 6: Register with Admin](#step-6-register-with-admin)
- [Step 7: Add API Documentation](#step-7-add-api-documentation)
- [Step 8: Write Tests](#step-8-write-tests)
- [Complete Example](#complete-example)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)

---

## Overview

This guide demonstrates how to add a new API endpoint following the established patterns in this Django + DRF codebase. The example creates a "Task" resource with full CRUD operations.

### What You'll Learn

- Model creation with base classes
- Serializer patterns for different operations
- View patterns (APIView vs ViewSets)
- URL configuration in modular structure
- Permission integration with RBAC
- API documentation with drf-spectacular
- Testing patterns

---

## Prerequisites

Before starting, ensure you have:

- Backend service running (`make dev` or `docker-compose up`)
- Database migrations applied
- Understanding of Django and Django REST Framework basics
- Familiarity with the project structure

### Project Structure Reference

```
apps/backend/
├── app/                     # Main Django app (settings, urls)
├── app_users/               # User management
│   ├── models/
│   ├── serializers/
│   ├── views/
│   └── urls/
├── core/                    # Shared utilities and base models
│   └── models.py            # TimeStampedModel, AuditedModel, etc.
├── organizations/           # Multi-tenant organizations
└── your_new_app/           # Your new Django app
```

---

## Step 1: Create the Model

### 1.1 Create a New Django App (if needed)

If adding to a new domain, create a new Django app:

```bash
cd apps/backend
python manage.py startapp tasks
```

### 1.2 Create the Model File

Create your model using the base classes from `core/models.py`:

```python
# apps/backend/tasks/models.py

import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from auditlog.registry import auditlog

from core.models import TimeStampedModel, AuditedModel, OrganizationScopedMixin


@auditlog.register()
class Task(AuditedModel, OrganizationScopedMixin):
    """
    Task model for tracking work items within an organization.

    Inherits from:
    - AuditedModel: Provides id, created_at, updated_at, created_by, updated_by
    - OrganizationScopedMixin: Provides organization field for multi-tenancy
    """

    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        IN_PROGRESS = 'in_progress', _('In Progress')
        COMPLETED = 'completed', _('Completed')
        CANCELLED = 'cancelled', _('Cancelled')

    class Priority(models.TextChoices):
        LOW = 'low', _('Low')
        MEDIUM = 'medium', _('Medium')
        HIGH = 'high', _('High')
        URGENT = 'urgent', _('Urgent')

    # Core fields
    title = models.CharField(
        max_length=255,
        help_text=_('Title of the task')
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text=_('Detailed description of the task')
    )

    # Status and priority
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        help_text=_('Current status of the task')
    )
    priority = models.CharField(
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM,
        help_text=_('Priority level of the task')
    )

    # Dates
    due_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When the task is due')
    )
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When the task was completed')
    )

    # Relationships
    assignee = models.ForeignKey(
        'app_users.AppUser',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tasks',
        help_text=_('User assigned to this task')
    )

    class Meta:
        verbose_name = _('Task')
        verbose_name_plural = _('Tasks')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['priority']),
            models.Index(fields=['due_date']),
            models.Index(fields=['assignee']),
        ]

    def __str__(self):
        return self.title

    def mark_completed(self):
        """Mark the task as completed."""
        from django.utils import timezone
        self.status = self.Status.COMPLETED
        self.completed_at = timezone.now()
        self.save(update_fields=['status', 'completed_at', 'updated_at'])
```

### 1.3 Update App Configuration

```python
# apps/backend/tasks/apps.py

from django.apps import AppConfig


class TasksConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'tasks'
    verbose_name = 'Task Management'
```

### 1.4 Register the App

Add to `INSTALLED_APPS` in settings:

```python
# apps/backend/app/settings.py

INSTALLED_APPS = [
    # ... existing apps
    'tasks',
]
```

### 1.5 Create and Run Migrations

```bash
python manage.py makemigrations tasks
python manage.py migrate
```

---

## Step 2: Create Serializers

Create serializers following the modular pattern:

### 2.1 Create Serializers Directory Structure

```bash
mkdir -p apps/backend/tasks/serializers
touch apps/backend/tasks/serializers/__init__.py
```

### 2.2 Create Task Serializers

```python
# apps/backend/tasks/serializers/task_serializers.py

from rest_framework import serializers
from django.utils import timezone

from tasks.models import Task
from app_users.serializers import AppUserSerializer


class TaskSerializer(serializers.ModelSerializer):
    """
    Serializer for reading Task instances.
    Includes nested representations for related objects.
    """
    assignee = AppUserSerializer(read_only=True)
    created_by = AppUserSerializer(read_only=True)
    updated_by = AppUserSerializer(read_only=True)
    is_overdue = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = [
            'id',
            'title',
            'description',
            'status',
            'priority',
            'due_date',
            'completed_at',
            'assignee',
            'organization',
            'created_at',
            'updated_at',
            'created_by',
            'updated_by',
            'is_overdue',
        ]
        read_only_fields = [
            'id',
            'completed_at',
            'organization',
            'created_at',
            'updated_at',
            'created_by',
            'updated_by',
        ]

    def get_is_overdue(self, obj):
        """Check if the task is overdue."""
        if obj.due_date and obj.status != Task.Status.COMPLETED:
            return obj.due_date < timezone.now()
        return False


class TaskCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating Task instances.
    Handles assignee by ID and validates organization context.
    """
    assignee_id = serializers.UUIDField(required=False, allow_null=True)

    class Meta:
        model = Task
        fields = [
            'title',
            'description',
            'status',
            'priority',
            'due_date',
            'assignee_id',
        ]

    def validate_assignee_id(self, value):
        """Validate that assignee exists and is in the same organization."""
        if value is None:
            return None

        from app_users.models import AppUser

        organization = self.context.get('organization')
        if not organization:
            raise serializers.ValidationError(
                "Organization context is required."
            )

        # Check if user exists and has access to the organization
        try:
            user = AppUser.objects.get(id=value)
            # Verify user has a role in this organization
            if not user.get_organizations().filter(id=organization.id).exists():
                raise serializers.ValidationError(
                    "Assignee must be a member of the organization."
                )
            return value
        except AppUser.DoesNotExist:
            raise serializers.ValidationError("User not found.")

    def create(self, validated_data):
        """Create a task with organization context."""
        assignee_id = validated_data.pop('assignee_id', None)

        # Get organization from context
        organization = self.context.get('organization')
        if not organization:
            raise serializers.ValidationError(
                {"organization": "Organization context is required."}
            )

        # Get the creating user
        request = self.context.get('request')

        task = Task.objects.create(
            organization=organization,
            assignee_id=assignee_id,
            created_by=request.user if request else None,
            updated_by=request.user if request else None,
            **validated_data
        )

        return task


class TaskUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating Task instances.
    Allows partial updates and handles status transitions.
    """
    assignee_id = serializers.UUIDField(required=False, allow_null=True)

    class Meta:
        model = Task
        fields = [
            'title',
            'description',
            'status',
            'priority',
            'due_date',
            'assignee_id',
        ]

    def validate_status(self, value):
        """Validate status transitions."""
        if self.instance and self.instance.status == Task.Status.COMPLETED:
            if value != Task.Status.COMPLETED:
                raise serializers.ValidationError(
                    "Cannot change status of a completed task."
                )
        return value

    def update(self, instance, validated_data):
        """Update task with status transition handling."""
        assignee_id = validated_data.pop('assignee_id', None)

        # Handle assignee update
        if assignee_id is not None:
            from app_users.models import AppUser
            try:
                instance.assignee = AppUser.objects.get(id=assignee_id)
            except AppUser.DoesNotExist:
                raise serializers.ValidationError(
                    {"assignee_id": "User not found."}
                )

        # Check if task is being completed
        new_status = validated_data.get('status')
        if new_status == Task.Status.COMPLETED and instance.status != Task.Status.COMPLETED:
            instance.completed_at = timezone.now()

        # Update other fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        # Update audit field
        request = self.context.get('request')
        if request:
            instance.updated_by = request.user

        instance.save()
        return instance


class TaskListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for list views.
    Returns minimal data for performance.
    """
    assignee_name = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = [
            'id',
            'title',
            'status',
            'priority',
            'due_date',
            'assignee_name',
            'created_at',
        ]

    def get_assignee_name(self, obj):
        """Get assignee's display name."""
        if obj.assignee:
            return obj.assignee.get_full_name()
        return None
```

### 2.3 Export Serializers

```python
# apps/backend/tasks/serializers/__init__.py

from .task_serializers import (
    TaskSerializer,
    TaskCreateSerializer,
    TaskUpdateSerializer,
    TaskListSerializer,
)

__all__ = [
    'TaskSerializer',
    'TaskCreateSerializer',
    'TaskUpdateSerializer',
    'TaskListSerializer',
]
```

---

## Step 3: Create Views

Create views following the modular pattern:

### 3.1 Create Views Directory Structure

```bash
mkdir -p apps/backend/tasks/views
touch apps/backend/tasks/views/__init__.py
```

### 3.2 Create Task Views

```python
# apps/backend/tasks/views/task_views.py

from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import (
    ListAPIView,
    RetrieveUpdateDestroyAPIView,
    GenericAPIView,
)
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

from tasks.models import Task
from tasks.serializers import (
    TaskSerializer,
    TaskCreateSerializer,
    TaskUpdateSerializer,
    TaskListSerializer,
)
from app_users.permissions import DynamicResourcePermission


@extend_schema_view(
    get=extend_schema(
        summary="List all tasks",
        description="Returns a list of tasks for the current organization.",
        parameters=[
            OpenApiParameter(
                name='status',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description='Filter by status',
                enum=['pending', 'in_progress', 'completed', 'cancelled'],
            ),
            OpenApiParameter(
                name='priority',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description='Filter by priority',
                enum=['low', 'medium', 'high', 'urgent'],
            ),
            OpenApiParameter(
                name='assignee',
                type=OpenApiTypes.UUID,
                location=OpenApiParameter.QUERY,
                description='Filter by assignee ID',
            ),
        ],
        tags=['Tasks'],
    ),
    post=extend_schema(
        summary="Create a new task",
        description="Creates a new task in the current organization.",
        request=TaskCreateSerializer,
        responses={201: TaskSerializer},
        tags=['Tasks'],
    ),
)
class TaskListCreateAPIView(ListAPIView):
    """
    API view for listing and creating tasks.

    GET: Returns all tasks for the current organization.
    POST: Creates a new task.
    """
    permission_classes = [permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = Task

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TaskCreateSerializer
        return TaskListSerializer

    def get_queryset(self):
        """Filter tasks by organization and optional query parameters."""
        organization = getattr(self.request, 'organization', None)
        if not organization:
            return Task.objects.none()

        queryset = Task.objects.filter(organization=organization)

        # Apply filters
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        priority_filter = self.request.query_params.get('priority')
        if priority_filter:
            queryset = queryset.filter(priority=priority_filter)

        assignee_filter = self.request.query_params.get('assignee')
        if assignee_filter:
            queryset = queryset.filter(assignee_id=assignee_filter)

        return queryset.select_related('assignee', 'created_by')

    def get_serializer_context(self):
        """Add organization to serializer context."""
        context = super().get_serializer_context()
        context['organization'] = getattr(self.request, 'organization', None)
        return context

    def post(self, request, *args, **kwargs):
        """Create a new task."""
        serializer = TaskCreateSerializer(
            data=request.data,
            context=self.get_serializer_context()
        )

        if serializer.is_valid():
            task = serializer.save()
            return Response(
                TaskSerializer(task, context=self.get_serializer_context()).data,
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema_view(
    get=extend_schema(
        summary="Retrieve a task",
        description="Returns details of a specific task.",
        tags=['Tasks'],
    ),
    put=extend_schema(
        summary="Update a task",
        description="Updates all fields of a task.",
        request=TaskUpdateSerializer,
        responses={200: TaskSerializer},
        tags=['Tasks'],
    ),
    patch=extend_schema(
        summary="Partial update a task",
        description="Updates specific fields of a task.",
        request=TaskUpdateSerializer,
        responses={200: TaskSerializer},
        tags=['Tasks'],
    ),
    delete=extend_schema(
        summary="Delete a task",
        description="Deletes a task.",
        tags=['Tasks'],
    ),
)
class TaskDetailAPIView(RetrieveUpdateDestroyAPIView):
    """
    API view for retrieving, updating, and deleting a task.
    """
    permission_classes = [permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = Task

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return TaskUpdateSerializer
        return TaskSerializer

    def get_queryset(self):
        """Filter tasks by organization."""
        organization = getattr(self.request, 'organization', None)
        if not organization:
            return Task.objects.none()

        return Task.objects.filter(
            organization=organization
        ).select_related('assignee', 'created_by', 'updated_by')

    def get_serializer_context(self):
        """Add organization to serializer context."""
        context = super().get_serializer_context()
        context['organization'] = getattr(self.request, 'organization', None)
        return context

    def update(self, request, *args, **kwargs):
        """Update task with proper serializer."""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()

        serializer = TaskUpdateSerializer(
            instance,
            data=request.data,
            partial=partial,
            context=self.get_serializer_context()
        )

        if serializer.is_valid():
            task = serializer.save()
            return Response(
                TaskSerializer(task, context=self.get_serializer_context()).data
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    summary="Mark task as complete",
    description="Marks a task as completed with the current timestamp.",
    responses={200: TaskSerializer},
    tags=['Tasks'],
)
class TaskCompleteAPIView(GenericAPIView):
    """
    API view for marking a task as complete.
    """
    permission_classes = [permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = Task
    serializer_class = TaskSerializer

    def get_queryset(self):
        """Filter tasks by organization."""
        organization = getattr(self.request, 'organization', None)
        if not organization:
            return Task.objects.none()

        return Task.objects.filter(organization=organization)

    def get_serializer_context(self):
        """Add organization to serializer context."""
        context = super().get_serializer_context()
        context['organization'] = getattr(self.request, 'organization', None)
        return context

    def post(self, request, pk=None):
        """Mark the task as complete."""
        task = self.get_object()

        if task.status == Task.Status.COMPLETED:
            return Response(
                {'error': 'Task is already completed.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        task.mark_completed()
        task.updated_by = request.user
        task.save(update_fields=['updated_by'])

        return Response(
            TaskSerializer(task, context=self.get_serializer_context()).data
        )
```

### 3.3 Export Views

```python
# apps/backend/tasks/views/__init__.py

from .task_views import (
    TaskListCreateAPIView,
    TaskDetailAPIView,
    TaskCompleteAPIView,
)

__all__ = [
    'TaskListCreateAPIView',
    'TaskDetailAPIView',
    'TaskCompleteAPIView',
]
```

---

## Step 4: Configure URLs

Configure URLs following the modular pattern:

### 4.1 Create URLs Directory Structure

```bash
mkdir -p apps/backend/tasks/urls
touch apps/backend/tasks/urls/__init__.py
```

### 4.2 Create Task URLs

```python
# apps/backend/tasks/urls/tasks.py

from django.urls import path
from tasks.views import (
    TaskListCreateAPIView,
    TaskDetailAPIView,
    TaskCompleteAPIView,
)

urlpatterns = [
    path('tasks/', TaskListCreateAPIView.as_view(), name='task-list'),
    path('tasks/<uuid:pk>/', TaskDetailAPIView.as_view(), name='task-detail'),
    path('tasks/<uuid:pk>/complete/', TaskCompleteAPIView.as_view(), name='task-complete'),
]
```

### 4.3 Create URL Package Init

```python
# apps/backend/tasks/urls/__init__.py

from django.urls import include, path
from . import tasks

urlpatterns = [
    path('', include(tasks.urlpatterns)),
]
```

### 4.4 Register with Main URLs

Add to the main URL configuration:

```python
# apps/backend/app/urls.py

urlpatterns = [
    # ... existing patterns

    # Add tasks API
    path('api/', include('tasks.urls')),

    # ... rest of patterns
]
```

---

## Step 5: Add Permissions

### 5.1 Create Resource Permissions (via Migration or Management Command)

Create a data migration to add permissions:

```python
# apps/backend/tasks/migrations/0002_add_permissions.py

from django.db import migrations


def create_permissions(apps, schema_editor):
    """Create resource permissions for Task model."""
    ResourcePermission = apps.get_model('app_users', 'ResourcePermission')
    ContentType = apps.get_model('contenttypes', 'ContentType')

    # Get or create content type for Task
    task_ct, _ = ContentType.objects.get_or_create(
        app_label='tasks',
        model='task',
    )

    # Define permissions
    permissions = [
        ('view', 'view_tasks', 'Can view tasks'),
        ('create', 'create_tasks', 'Can create tasks'),
        ('edit', 'edit_tasks', 'Can edit tasks'),
        ('delete', 'delete_tasks', 'Can delete tasks'),
    ]

    for perm_type, codename, description in permissions:
        ResourcePermission.objects.get_or_create(
            content_type=task_ct,
            permission_type=perm_type,
            codename=codename,
            defaults={'description': description}
        )


def remove_permissions(apps, schema_editor):
    """Remove resource permissions for Task model."""
    ResourcePermission = apps.get_model('app_users', 'ResourcePermission')
    ContentType = apps.get_model('contenttypes', 'ContentType')

    try:
        task_ct = ContentType.objects.get(app_label='tasks', model='task')
        ResourcePermission.objects.filter(content_type=task_ct).delete()
    except ContentType.DoesNotExist:
        pass


class Migration(migrations.Migration):

    dependencies = [
        ('tasks', '0001_initial'),
        ('app_users', '0001_initial'),  # Ensure app_users migrations have run
        ('contenttypes', '0002_remove_content_type_name'),
    ]

    operations = [
        migrations.RunPython(create_permissions, remove_permissions),
    ]
```

### 5.2 Assign Permissions to Roles (Admin or Management Command)

You can assign permissions via Django Admin or a management command:

```python
# apps/backend/tasks/management/commands/setup_task_permissions.py

from django.core.management.base import BaseCommand
from app_users.models import Role


class Command(BaseCommand):
    help = 'Setup task permissions for default roles'

    def handle(self, *args, **options):
        from app_users.models import ResourcePermission
        from django.contrib.contenttypes.models import ContentType

        task_ct = ContentType.objects.get(app_label='tasks', model='task')

        # Get all task permissions
        task_permissions = ResourcePermission.objects.filter(content_type=task_ct)

        # Assign all permissions to Admin role
        admin_role = Role.objects.filter(code='admin').first()
        if admin_role:
            admin_role.permissions.add(*task_permissions)
            self.stdout.write(f'Added all task permissions to {admin_role.name}')

        # Assign view and create to Member role
        member_role = Role.objects.filter(code='member').first()
        if member_role:
            view_create = task_permissions.filter(
                permission_type__in=['view', 'create']
            )
            member_role.permissions.add(*view_create)
            self.stdout.write(f'Added view/create task permissions to {member_role.name}')

        self.stdout.write(self.style.SUCCESS('Task permissions setup complete'))
```

---

## Step 6: Register with Admin

### 6.1 Create Admin Configuration

```python
# apps/backend/tasks/admin.py

from django.contrib import admin
from unfold.admin import ModelAdmin

from tasks.models import Task


@admin.register(Task)
class TaskAdmin(ModelAdmin):
    """Admin configuration for Task model using Django Unfold."""

    list_display = [
        'title',
        'status',
        'priority',
        'assignee',
        'organization',
        'due_date',
        'created_at',
    ]

    list_filter = [
        'status',
        'priority',
        'organization',
        'created_at',
    ]

    search_fields = [
        'title',
        'description',
        'assignee__email',
    ]

    readonly_fields = [
        'id',
        'completed_at',
        'created_at',
        'updated_at',
        'created_by',
        'updated_by',
    ]

    fieldsets = [
        (None, {
            'fields': ('title', 'description')
        }),
        ('Status', {
            'fields': ('status', 'priority', 'due_date', 'completed_at')
        }),
        ('Assignment', {
            'fields': ('assignee', 'organization')
        }),
        ('Audit', {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        }),
    ]

    def save_model(self, request, obj, form, change):
        """Set audit fields on save."""
        if not change:
            obj.created_by = request.user
        obj.updated_by = request.user
        super().save_model(request, obj, form, change)
```

---

## Step 7: Add API Documentation

### 7.1 Add Schema Extensions

The views already include `@extend_schema` decorators. Additionally, you can customize the schema in settings:

```python
# apps/backend/app/settings.py

SPECTACULAR_SETTINGS = {
    'TITLE': 'Your API',
    'DESCRIPTION': 'API documentation',
    'VERSION': '1.0.0',
    'SCHEMA_PATH_PREFIX': '/api/',
    'TAGS': [
        {'name': 'Tasks', 'description': 'Task management endpoints'},
        # ... other tags
    ],
}
```

### 7.2 View API Documentation

After adding your endpoints, view them at:

- **Swagger UI**: http://localhost:8000/api/docs/
- **ReDoc**: http://localhost:8000/api/redoc/
- **OpenAPI Schema**: http://localhost:8000/api/schema/

---

## Step 8: Write Tests

### 8.1 Create Test Directory

```bash
mkdir -p apps/backend/tasks/tests
touch apps/backend/tasks/tests/__init__.py
touch apps/backend/tasks/tests/conftest.py
```

### 8.2 Create Test Fixtures

```python
# apps/backend/tasks/tests/conftest.py

import pytest
from rest_framework.test import APIClient
from django.utils import timezone

from app_users.models import AppUser, Role
from organizations.models import Organization
from tasks.models import Task


@pytest.fixture
def api_client():
    """Return an API client instance."""
    return APIClient()


@pytest.fixture
def organization(db):
    """Create a test organization."""
    return Organization.objects.create(
        name='Test Organization',
        slug='test-org',
        is_active=True
    )


@pytest.fixture
def user(db, organization):
    """Create a test user with organization access."""
    user = AppUser.objects.create_user(
        email='test@example.com',
        password='Test123!@#'
    )

    # Create a role and assign to user
    role = Role.objects.create(
        name='Test Role',
        code='test_role',
        is_active=True
    )
    user.assign_role(role, organization)

    return user


@pytest.fixture
def authenticated_client(api_client, user):
    """Return an authenticated API client."""
    api_client.force_authenticate(user=user)
    return api_client


@pytest.fixture
def task(db, organization, user):
    """Create a test task."""
    return Task.objects.create(
        title='Test Task',
        description='Test description',
        status=Task.Status.PENDING,
        priority=Task.Priority.MEDIUM,
        organization=organization,
        created_by=user
    )
```

### 8.3 Create View Tests

```python
# apps/backend/tasks/tests/test_views.py

import pytest
from django.urls import reverse
from rest_framework import status

from tasks.models import Task


@pytest.mark.django_db
class TestTaskListCreateView:
    """Tests for TaskListCreateAPIView."""

    def test_list_tasks_requires_authentication(self, api_client):
        """Test that listing tasks requires authentication."""
        url = reverse('task-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_list_tasks_returns_organization_tasks(
        self, authenticated_client, organization, task
    ):
        """Test that list returns only organization tasks."""
        url = reverse('task-list')
        authenticated_client.defaults['HTTP_ORGANIZATION_ID'] = str(organization.id)

        response = authenticated_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 1
        assert response.data['results'][0]['title'] == task.title

    def test_create_task(self, authenticated_client, organization):
        """Test creating a new task."""
        url = reverse('task-list')
        authenticated_client.defaults['HTTP_ORGANIZATION_ID'] = str(organization.id)

        data = {
            'title': 'New Task',
            'description': 'Task description',
            'priority': 'high'
        }

        response = authenticated_client.post(url, data)

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['title'] == 'New Task'
        assert Task.objects.filter(title='New Task').exists()

    def test_filter_tasks_by_status(
        self, authenticated_client, organization, task
    ):
        """Test filtering tasks by status."""
        url = reverse('task-list')
        authenticated_client.defaults['HTTP_ORGANIZATION_ID'] = str(organization.id)

        response = authenticated_client.get(url, {'status': 'pending'})

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 1

        response = authenticated_client.get(url, {'status': 'completed'})

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 0


@pytest.mark.django_db
class TestTaskDetailView:
    """Tests for TaskDetailAPIView."""

    def test_retrieve_task(self, authenticated_client, organization, task):
        """Test retrieving a task."""
        url = reverse('task-detail', kwargs={'pk': task.id})
        authenticated_client.defaults['HTTP_ORGANIZATION_ID'] = str(organization.id)

        response = authenticated_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data['title'] == task.title

    def test_update_task(self, authenticated_client, organization, task):
        """Test updating a task."""
        url = reverse('task-detail', kwargs={'pk': task.id})
        authenticated_client.defaults['HTTP_ORGANIZATION_ID'] = str(organization.id)

        data = {'title': 'Updated Task'}
        response = authenticated_client.patch(url, data)

        assert response.status_code == status.HTTP_200_OK
        assert response.data['title'] == 'Updated Task'

    def test_delete_task(self, authenticated_client, organization, task):
        """Test deleting a task."""
        url = reverse('task-detail', kwargs={'pk': task.id})
        authenticated_client.defaults['HTTP_ORGANIZATION_ID'] = str(organization.id)

        response = authenticated_client.delete(url)

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not Task.objects.filter(id=task.id).exists()


@pytest.mark.django_db
class TestTaskCompleteView:
    """Tests for TaskCompleteAPIView."""

    def test_complete_task(self, authenticated_client, organization, task):
        """Test marking a task as complete."""
        url = reverse('task-complete', kwargs={'pk': task.id})
        authenticated_client.defaults['HTTP_ORGANIZATION_ID'] = str(organization.id)

        response = authenticated_client.post(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data['status'] == 'completed'

        task.refresh_from_db()
        assert task.status == Task.Status.COMPLETED
        assert task.completed_at is not None

    def test_cannot_complete_already_completed_task(
        self, authenticated_client, organization, task
    ):
        """Test that completing an already completed task fails."""
        task.mark_completed()

        url = reverse('task-complete', kwargs={'pk': task.id})
        authenticated_client.defaults['HTTP_ORGANIZATION_ID'] = str(organization.id)

        response = authenticated_client.post(url)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
```

### 8.4 Run Tests

```bash
# Run all tests
pytest apps/backend/tasks/

# Run with coverage
pytest apps/backend/tasks/ --cov=tasks --cov-report=html

# Run specific test file
pytest apps/backend/tasks/tests/test_views.py -v
```

---

## Complete Example

Here's the complete file structure for the Tasks app:

```
apps/backend/tasks/
├── __init__.py
├── admin.py
├── apps.py
├── models.py
├── migrations/
│   ├── __init__.py
│   ├── 0001_initial.py
│   └── 0002_add_permissions.py
├── serializers/
│   ├── __init__.py
│   └── task_serializers.py
├── views/
│   ├── __init__.py
│   └── task_views.py
├── urls/
│   ├── __init__.py
│   └── tasks.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   └── test_views.py
└── management/
    └── commands/
        └── setup_task_permissions.py
```

---

## Best Practices

### Model Best Practices

1. **Use Base Classes**: Always inherit from `TimeStampedModel` or `AuditedModel`
2. **Add Indexes**: Include database indexes for frequently queried fields
3. **Use UUIDs**: Use UUID primary keys for security and uniqueness
4. **Register with Auditlog**: Use `@auditlog.register()` for automatic change tracking
5. **Use OrganizationScopedMixin**: For multi-tenant data isolation

### Serializer Best Practices

1. **Separate Read/Write Serializers**: Use different serializers for different operations
2. **Validate in Serializers**: Put validation logic in serializers, not views
3. **Use Nested Serializers**: For related objects in read serializers
4. **Include Context**: Pass organization context for multi-tenant validation

### View Best Practices

1. **Use DRF Generic Views**: Prefer `ListAPIView`, `RetrieveUpdateDestroyAPIView`, etc.
2. **Filter by Organization**: Always filter querysets by organization
3. **Use Permission Classes**: Apply `DynamicResourcePermission` for RBAC
4. **Document with drf-spectacular**: Add `@extend_schema` decorators
5. **Return Consistent Responses**: Use proper HTTP status codes

### URL Best Practices

1. **Use Modular Structure**: Organize URLs in separate files
2. **Use RESTful Naming**: `/tasks/`, `/tasks/<id>/`, `/tasks/<id>/complete/`
3. **Use Named URLs**: Always provide `name` parameter for reverse lookups
4. **Use UUIDs in URLs**: Use `<uuid:pk>` for type safety

### Testing Best Practices

1. **Use Fixtures**: Create reusable test fixtures in `conftest.py`
2. **Test Auth Requirements**: Verify authentication is required
3. **Test Permissions**: Verify RBAC is enforced
4. **Test Organization Isolation**: Verify multi-tenant data isolation
5. **Test Edge Cases**: Test error conditions and edge cases

---

## Troubleshooting

### Common Issues

#### 1. "Organization context is required" Error

**Problem**: API returns 400/403 error about missing organization.

**Solution**: Ensure the `Organization-ID` header is included in requests:

```bash
curl -H "Authorization: Bearer <token>" \
     -H "Organization-ID: <org-uuid>" \
     http://localhost:8000/api/tasks/
```

#### 2. Permission Denied Errors

**Problem**: User gets 403 Forbidden on valid resources.

**Solution**:
1. Check if ResourcePermission exists for the model
2. Verify user's role has the required permission
3. Check if role assignment is active and within date range

```python
# Debug in Django shell
from app_users.models import AppUser, ResourcePermission
user = AppUser.objects.get(email='user@example.com')
print(user.get_active_roles(organization))
```

#### 3. Empty List Returned

**Problem**: List endpoint returns empty results.

**Solution**:
1. Verify organization filter is correct
2. Check if data exists in the database
3. Ensure user has view permission

```python
# Debug queryset
Task.objects.filter(organization=organization).count()
```

#### 4. Serializer Validation Errors

**Problem**: Create/update returns validation errors.

**Solution**:
1. Check serializer's `validate_*` methods
2. Verify required fields are provided
3. Check context is passed correctly

```python
# Test serializer in shell
from tasks.serializers import TaskCreateSerializer
serializer = TaskCreateSerializer(data={'title': 'Test'})
print(serializer.is_valid())
print(serializer.errors)
```

#### 5. URL Not Found (404)

**Problem**: Endpoint returns 404.

**Solution**:
1. Check URL is registered in `app/urls.py`
2. Verify URL pattern matches request path
3. Use `python manage.py show_urls` to debug

---

## Related Documentation

- [API Documentation](../features/api-documentation.md) - API docs with drf-spectacular
- [RBAC System](../features/rbac.md) - Role-Based Access Control
- [Multi-Tenancy](../features/multi-tenancy.md) - Organization-based isolation
- [Backend Architecture](../architecture/backend.md) - Backend architecture overview
- [Add New Model](./add-new-model.md) - Tutorial for adding Django models
