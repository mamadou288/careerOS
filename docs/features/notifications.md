# Notification System

This document covers the in-app notification system architecture, real-time delivery via WebSockets, REST API endpoints, and integration patterns.

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Notification Model](#notification-model)
- [REST API](#rest-api)
- [Real-Time Delivery](#real-time-delivery)
- [Service Layer](#service-layer)
- [Creating Notifications](#creating-notifications)
- [Admin Interface](#admin-interface)
- [Frontend Integration](#frontend-integration)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)
- [Related Documentation](#related-documentation)

---

## Overview

The notification system provides a comprehensive infrastructure for in-app notifications. Key features include:

- **Organization-scoped notifications** - Notifications are isolated per organization
- **Real-time delivery** - WebSocket support for instant notification delivery
- **Read/unread tracking** - Track notification read status with timestamps
- **Notification types** - Categorize notifications by type (info, success, warning, error, system)
- **Metadata support** - Attach custom JSON metadata to notifications
- **Audit trail** - Full audit logging with created/updated timestamps and user tracking

The system is implemented in the `notifications` Django app and integrates with the multi-tenant organization system.

---

## Architecture

### System Components

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                           Notification System                                 │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                               │
│  ┌───────────────────┐    ┌───────────────────┐    ┌─────────────────────┐   │
│  │  REST API         │───▶│  Notification     │───▶│  Database           │   │
│  │  (CRUD Operations)│    │  Model            │    │  (PostgreSQL)       │   │
│  └───────────────────┘    └───────────────────┘    └─────────────────────┘   │
│           │                                                                   │
│           ▼                                                                   │
│  ┌───────────────────┐    ┌───────────────────┐    ┌─────────────────────┐   │
│  │  Notification     │───▶│  Channel Layer    │───▶│  WebSocket          │   │
│  │  Service          │    │  (Redis)          │    │  Consumer           │   │
│  └───────────────────┘    └───────────────────┘    └─────────────────────┘   │
│                                                              │                │
│                                                              ▼                │
│                                                    ┌─────────────────────┐   │
│                                                    │  Frontend Client    │   │
│                                                    │  (Real-time)        │   │
│                                                    └─────────────────────┘   │
│                                                                               │
└──────────────────────────────────────────────────────────────────────────────┘
```

### Module Structure

```
apps/backend/notifications/
├── admin.py                           # Django admin configuration
├── apps.py                            # App configuration
├── urls.py                            # URL routing entry point
├── models/
│   ├── __init__.py
│   ├── notification.py               # Notification model
│   └── choices.py                    # Notification type choices
├── views/
│   ├── __init__.py
│   └── notification_views.py         # REST API views
├── serializers/
│   ├── __init__.py
│   └── notification_serializers.py   # DRF serializers
├── services/
│   ├── __init__.py
│   └── notification_service.py       # WebSocket delivery service
├── consumers/
│   ├── __init__.py
│   └── notification_consumer.py      # WebSocket consumer
└── urls/
    ├── __init__.py
    └── notifications.py              # URL patterns
```

---

## Notification Model

### Model Definition

The `Notification` model extends `AuditedModel` and `OrganizationScopedMixin` for full audit trail and multi-tenant support:

```python
class Notification(AuditedModel, OrganizationScopedMixin):
    recipient = models.ForeignKey('app_users.AppUser', on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPE_CHOICES)
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)
```

### Notification Types

| Type | Description | Use Case |
|------|-------------|----------|
| `info` | Informational message | General updates, status changes |
| `success` | Success confirmation | Completed actions, successful operations |
| `warning` | Warning alert | Potential issues, expiring items |
| `error` | Error notification | Failed operations, system errors |
| `system` | System notification | Maintenance, announcements |

### Model Methods

```python
# Mark notification as read
notification.mark_as_read()

# Mark notification as unread
notification.mark_as_unread()
```

### Database Indexes

The model includes optimized indexes for common queries:

- `(recipient, is_read, -created_at)` - For fetching user's notifications
- `(organization, recipient, is_read)` - For organization-scoped queries
- `(created_at)` - For time-based queries

---

## REST API

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/notifications/` | List user's notifications |
| `POST` | `/api/notifications/` | Create a new notification |
| `GET` | `/api/notifications/{id}/` | Get notification details |
| `PATCH` | `/api/notifications/{id}/` | Update notification |
| `DELETE` | `/api/notifications/{id}/` | Delete notification |
| `POST` | `/api/notifications/{id}/mark-read/` | Mark as read |
| `POST` | `/api/notifications/{id}/mark-unread/` | Mark as unread |
| `GET` | `/api/notifications/unread-count/` | Get unread count |

### List Notifications

```bash
GET /api/notifications/
Authorization: Bearer <token>
X-Organization-Id: <organization-id>
```

**Query Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `is_read` | boolean | Filter by read status (`true`/`false`) |
| `notification_type` | string | Filter by notification type |

**Response:**

```json
[
  {
    "id": "uuid",
    "organization": "uuid",
    "recipient": "uuid",
    "title": "New Message",
    "message": "You have a new message from John.",
    "notification_type": "info",
    "is_read": false,
    "read_at": null,
    "metadata": {"sender_id": "uuid"},
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-15T10:30:00Z",
    "created_by": "uuid",
    "updated_by": "uuid"
  }
]
```

### Create Notification

```bash
POST /api/notifications/
Authorization: Bearer <token>
X-Organization-Id: <organization-id>
Content-Type: application/json

{
  "recipient": "uuid",
  "title": "Task Assigned",
  "message": "You have been assigned a new task.",
  "notification_type": "info",
  "metadata": {
    "task_id": "uuid",
    "priority": "high"
  }
}
```

**Response:** `201 Created`

```json
{
  "id": "uuid",
  "organization": "uuid",
  "recipient": "uuid",
  "title": "Task Assigned",
  "message": "You have been assigned a new task.",
  "notification_type": "info",
  "is_read": false,
  "read_at": null,
  "metadata": {"task_id": "uuid", "priority": "high"},
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z",
  "created_by": "uuid",
  "updated_by": "uuid"
}
```

### Mark as Read

```bash
POST /api/notifications/{id}/mark-read/
Authorization: Bearer <token>
X-Organization-Id: <organization-id>
```

**Response:** `200 OK`

```json
{
  "id": "uuid",
  "is_read": true,
  "read_at": "2024-01-15T10:35:00Z",
  // ... other fields
}
```

### Get Unread Count

```bash
GET /api/notifications/unread-count/
Authorization: Bearer <token>
X-Organization-Id: <organization-id>
```

**Response:**

```json
{
  "count": 5
}
```

---

## Real-Time Delivery

### WebSocket Connection

The notification system uses Django Channels for real-time WebSocket communication.

**WebSocket Endpoint:**

```
ws://localhost:8000/ws/notifications/?token=<jwt-token>&organization_id=<org-id>
```

**Connection Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `token` | Yes | JWT access token for authentication |
| `organization_id` | Yes | Organization UUID for context |

### Connection Flow

1. **Connect** - Client connects with JWT token and organization ID
2. **Authenticate** - Server validates JWT token
3. **Authorize** - Server validates user has access to organization
4. **Subscribe** - Client joins organization-specific channel group
5. **Initial State** - Server sends current unread count
6. **Listen** - Client receives real-time updates

### Message Types

**Incoming Messages (Server → Client):**

```javascript
// New notification
{
  "type": "notification",
  "notification": {
    "id": "uuid",
    "title": "New Message",
    "message": "You have a new message.",
    "notification_type": "info",
    "is_read": false,
    // ... other fields
  }
}

// Notification updated
{
  "type": "notification_update",
  "notification": {
    "id": "uuid",
    "is_read": true,
    "read_at": "2024-01-15T10:35:00Z",
    // ... other fields
  }
}

// Unread count changed
{
  "type": "unread_count_update",
  "count": 5
}

// Ping/Pong for keep-alive
{
  "type": "pong"
}
```

**Outgoing Messages (Client → Server):**

```javascript
// Keep-alive ping
{
  "type": "ping"
}
```

### JavaScript Client Example

```javascript
class NotificationWebSocket {
  constructor(token, organizationId) {
    this.token = token;
    this.organizationId = organizationId;
    this.socket = null;
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 5;
  }

  connect() {
    const wsUrl = `ws://localhost:8000/ws/notifications/?token=${this.token}&organization_id=${this.organizationId}`;
    this.socket = new WebSocket(wsUrl);

    this.socket.onopen = () => {
      console.log('WebSocket connected');
      this.reconnectAttempts = 0;
      this.startPingInterval();
    };

    this.socket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      this.handleMessage(data);
    };

    this.socket.onclose = (event) => {
      console.log('WebSocket disconnected', event.code);
      this.attemptReconnect();
    };

    this.socket.onerror = (error) => {
      console.error('WebSocket error:', error);
    };
  }

  handleMessage(data) {
    switch (data.type) {
      case 'notification':
        this.onNewNotification(data.notification);
        break;
      case 'notification_update':
        this.onNotificationUpdate(data.notification);
        break;
      case 'unread_count_update':
        this.onUnreadCountUpdate(data.count);
        break;
      case 'pong':
        // Keep-alive response
        break;
    }
  }

  startPingInterval() {
    this.pingInterval = setInterval(() => {
      if (this.socket.readyState === WebSocket.OPEN) {
        this.socket.send(JSON.stringify({ type: 'ping' }));
      }
    }, 30000); // Ping every 30 seconds
  }

  attemptReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      setTimeout(() => this.connect(), 1000 * this.reconnectAttempts);
    }
  }

  disconnect() {
    clearInterval(this.pingInterval);
    if (this.socket) {
      this.socket.close();
    }
  }

  // Override these methods in your implementation
  onNewNotification(notification) {
    console.log('New notification:', notification);
  }

  onNotificationUpdate(notification) {
    console.log('Notification updated:', notification);
  }

  onUnreadCountUpdate(count) {
    console.log('Unread count:', count);
  }
}

// Usage
const ws = new NotificationWebSocket(accessToken, organizationId);
ws.onNewNotification = (notification) => {
  // Show toast notification
  showToast(notification.title, notification.message);
};
ws.onUnreadCountUpdate = (count) => {
  // Update badge count
  updateNotificationBadge(count);
};
ws.connect();
```

---

## Service Layer

### NotificationService

The `NotificationService` class handles WebSocket communication for notifications:

```python
from notifications.services import NotificationService

notification_service = NotificationService()
```

### Available Methods

#### Send Notification

Send a new notification via WebSocket:

```python
notification_service.send_notification(notification)
```

This method:
1. Serializes the notification
2. Sends to user's channel group
3. Updates unread count

#### Send Notification Update

Send notification update (e.g., read status change):

```python
notification_service.send_notification_update(notification)
```

#### Send Unread Count Update

Send unread count update:

```python
notification_service.send_unread_count_update(user, organization, count)
```

### Channel Group Naming

Notifications are routed to user-specific channel groups:

```python
channel_name = f"user_notifications_{user.id}_{organization.id}"
```

This ensures notifications are isolated by both user and organization.

---

## Creating Notifications

### Via API

Create notifications through the REST API:

```python
import requests

response = requests.post(
    'http://localhost:8000/api/notifications/',
    headers={
        'Authorization': f'Bearer {access_token}',
        'X-Organization-Id': str(organization_id),
        'Content-Type': 'application/json',
    },
    json={
        'recipient': str(user_id),
        'title': 'Task Completed',
        'message': 'Your task has been completed successfully.',
        'notification_type': 'success',
        'metadata': {'task_id': str(task_id)},
    }
)
```

### Via Code (Backend)

Create notifications directly in Django:

```python
from notifications.models import Notification
from notifications.services import NotificationService

# Create notification
notification = Notification.objects.create(
    organization=organization,
    recipient=user,
    title='New Assignment',
    message='You have been assigned to Project X.',
    notification_type='info',
    metadata={'project_id': str(project.id)},
)

# Send via WebSocket
notification_service = NotificationService()
notification_service.send_notification(notification)
```

### In Celery Tasks

Send notifications from background tasks:

```python
from celery import shared_task
from notifications.models import Notification
from notifications.services import NotificationService

@shared_task
def send_reminder_notification(user_id, organization_id, message):
    from django.contrib.auth import get_user_model
    from organizations.models import Organization

    User = get_user_model()
    user = User.objects.get(id=user_id)
    organization = Organization.objects.get(id=organization_id)

    notification = Notification.objects.create(
        organization=organization,
        recipient=user,
        title='Reminder',
        message=message,
        notification_type='warning',
    )

    notification_service = NotificationService()
    notification_service.send_notification(notification)
```

### With Signals

Trigger notifications on model events:

```python
from django.db.models.signals import post_save
from django.dispatch import receiver
from notifications.models import Notification
from notifications.services import NotificationService

@receiver(post_save, sender=Task)
def notify_task_assigned(sender, instance, created, **kwargs):
    if created and instance.assignee:
        notification = Notification.objects.create(
            organization=instance.organization,
            recipient=instance.assignee,
            title='Task Assigned',
            message=f'You have been assigned to: {instance.title}',
            notification_type='info',
            metadata={'task_id': str(instance.id)},
        )

        notification_service = NotificationService()
        notification_service.send_notification(notification)
```

---

## Admin Interface

### Notification Admin

Access at: `/admin/notifications/notification/`

**Features:**
- View, create, edit, and delete notifications
- Filter by notification type, read status, organization, and creation date
- Search by title, message, or recipient email
- Bulk actions for marking read/unread

**Admin Actions:**
- **Mark selected notifications as read** - Bulk mark as read
- **Mark selected notifications as unread** - Bulk mark as unread

**Fieldsets:**
- Basic Information (organization, recipient, title, message, type)
- Status (read status, read timestamp)
- Metadata (JSON metadata - collapsible)
- Audit Information (created/updated timestamps and users - collapsible)

---

## Frontend Integration

### Vue/Nuxt Composable Example

```typescript
// composables/useNotifications.ts
import { ref, onMounted, onUnmounted } from 'vue';

export function useNotifications() {
  const notifications = ref([]);
  const unreadCount = ref(0);
  let socket = null;

  const connect = (token: string, organizationId: string) => {
    const wsUrl = `ws://localhost:8000/ws/notifications/?token=${token}&organization_id=${organizationId}`;
    socket = new WebSocket(wsUrl);

    socket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      handleMessage(data);
    };
  };

  const handleMessage = (data) => {
    switch (data.type) {
      case 'notification':
        notifications.value.unshift(data.notification);
        break;
      case 'notification_update':
        const index = notifications.value.findIndex(n => n.id === data.notification.id);
        if (index !== -1) {
          notifications.value[index] = data.notification;
        }
        break;
      case 'unread_count_update':
        unreadCount.value = data.count;
        break;
    }
  };

  const markAsRead = async (notificationId: string) => {
    await $fetch(`/api/notifications/${notificationId}/mark-read/`, {
      method: 'POST',
    });
  };

  const disconnect = () => {
    if (socket) {
      socket.close();
    }
  };

  return {
    notifications,
    unreadCount,
    connect,
    disconnect,
    markAsRead,
  };
}
```

### Pinia Store Example

```typescript
// stores/notifications.ts
import { defineStore } from 'pinia';

export const useNotificationStore = defineStore('notifications', {
  state: () => ({
    notifications: [],
    unreadCount: 0,
    socket: null,
  }),

  actions: {
    async fetchNotifications() {
      const data = await $fetch('/api/notifications/');
      this.notifications = data;
    },

    async fetchUnreadCount() {
      const data = await $fetch('/api/notifications/unread-count/');
      this.unreadCount = data.count;
    },

    connectWebSocket(token: string, organizationId: string) {
      // WebSocket connection logic
    },

    handleNotification(notification) {
      this.notifications.unshift(notification);
    },

    handleUnreadCountUpdate(count: number) {
      this.unreadCount = count;
    },
  },
});
```

---

## Best Practices

### Notification Design

1. **Keep titles concise** - Use clear, actionable titles (under 50 characters)
2. **Provide context in message** - Include enough detail for users to understand the notification
3. **Use appropriate types** - Choose notification types that match the urgency and nature of the message
4. **Include actionable metadata** - Add IDs and context in metadata for navigation

### Performance

1. **Batch notifications** - Group related notifications when possible
2. **Clean up old notifications** - Archive or delete old notifications periodically
3. **Use pagination** - Paginate notification lists for better performance
4. **Optimize queries** - Use the provided indexes effectively

### Security

1. **Validate recipients** - Ensure recipients have access to the organization
2. **Sanitize content** - Validate notification content before storing
3. **Authenticate WebSocket connections** - Always require valid JWT tokens
4. **Scope to organization** - Never leak notifications across organizations

### User Experience

1. **Real-time updates** - Use WebSockets for immediate feedback
2. **Visual indicators** - Show unread counts and badges
3. **Mark as read on view** - Automatically mark notifications as read when viewed
4. **Allow dismissal** - Let users mark notifications as read or delete them

---

## Troubleshooting

### Common Issues

**WebSocket connection fails:**
- Verify JWT token is valid and not expired
- Check organization ID exists and user has access
- Ensure Redis is running for channel layer
- Check ASGI server is running (not just WSGI)

**Notifications not appearing:**
- Check notification was created in database
- Verify WebSocket connection is established
- Check channel layer configuration in settings
- Review logs for WebSocket delivery errors

**Unread count not updating:**
- Ensure `NotificationService.send_unread_count_update()` is called
- Verify WebSocket message handling on frontend
- Check for JavaScript console errors

**Organization context missing:**
- Ensure `X-Organization-Id` header is included in requests
- Verify organization middleware is configured
- Check user has active role assignment in organization

### Debug Commands

```python
# Check notifications exist
from notifications.models import Notification
print(Notification.objects.filter(recipient_id=user_id).count())

# Check unread count
unread = Notification.objects.filter(
    recipient_id=user_id,
    organization_id=org_id,
    is_read=False
).count()
print(f"Unread: {unread}")

# Check channel layer configuration
from django.conf import settings
print(f"Channel Layer: {settings.CHANNEL_LAYERS}")

# Test WebSocket service
from notifications.services import NotificationService
service = NotificationService()
print(f"Channel layer available: {service.channel_layer is not None}")
```

### Log Locations

- **Application logs** - Check Django logs for notification-related messages
- **WebSocket logs** - Monitor Channels/ASGI server logs for connection issues
- **Redis logs** - Check Redis for channel layer issues

---

## Related Documentation

- [Multi-Tenancy](./multi-tenancy.md) - Organizations and tenant isolation
- [Authentication](./authentication.md) - JWT tokens for WebSocket authentication
- [Background Jobs](./background-jobs.md) - Sending notifications from Celery tasks
- [Email System](./email-system.md) - Email notifications as alternative to in-app
- [Configuration Guide](../configuration/environment-variables.md) - Redis and Channels configuration
