# Background Jobs

This document covers the Celery background job system architecture, task scheduling, worker configuration, and common patterns for asynchronous task processing.

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Configuration](#configuration)
- [Creating Tasks](#creating-tasks)
- [Task Scheduling](#task-scheduling)
- [Monitoring and Management](#monitoring-and-management)
- [Docker Setup](#docker-setup)
- [Common Patterns](#common-patterns)
- [Error Handling](#error-handling)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)
- [Related Documentation](#related-documentation)

---

## Overview

The background job system provides a robust infrastructure for asynchronous task processing. Key features include:

- **Celery workers** - Distributed task execution with configurable concurrency
- **Redis broker** - High-performance message queue for task distribution
- **Celery Beat** - Periodic task scheduling with cron-like syntax
- **Django DB backend** - Persistent task result storage
- **Task routing** - Route tasks to specific queues based on task type
- **Retry mechanisms** - Automatic retry with exponential backoff

The system uses Celery with Redis as the message broker and Django's database as the result backend for reliable task processing.

---

## Architecture

### System Components

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                           Background Job System                               │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                               │
│  ┌───────────────────┐    ┌───────────────────┐    ┌─────────────────────┐   │
│  │  Django App       │───▶│  Redis Broker     │───▶│  Celery Worker      │   │
│  │  (Task Producer)  │    │  (Message Queue)  │    │  (Task Executor)    │   │
│  └───────────────────┘    └───────────────────┘    └─────────────────────┘   │
│           │                                                   │               │
│           │                                                   ▼               │
│           │               ┌───────────────────┐    ┌─────────────────────┐   │
│           └──────────────▶│  Celery Beat      │    │  Django Database    │   │
│                           │  (Scheduler)      │    │  (Result Backend)   │   │
│                           └───────────────────┘    └─────────────────────┘   │
│                                                                               │
│  ┌───────────────────────────────────────────────────────────────────────┐   │
│  │                         Task Flow                                      │   │
│  │  1. Producer enqueues task → Redis                                     │   │
│  │  2. Worker fetches task from Redis                                     │   │
│  │  3. Worker executes task                                               │   │
│  │  4. Result stored in Django DB                                         │   │
│  └───────────────────────────────────────────────────────────────────────┘   │
│                                                                               │
└──────────────────────────────────────────────────────────────────────────────┘
```

### Module Structure

```
apps/backend/app/
├── celery.py                        # Celery app configuration
├── settings.py                      # Celery settings (CELERY_* configs)
└── __init__.py                      # Celery app import

apps/backend/<app_name>/
├── tasks.py                         # App-specific Celery tasks
└── ...
```

---

## Configuration

### Environment Variables

Configure Celery settings in your `.env` file:

| Variable | Description | Default |
|----------|-------------|---------|
| `REDIS_HOST` | Redis server hostname | (required) |
| `REDIS_PORT` | Redis server port | `6379` |
| `REDIS_PASSWORD` | Redis authentication password | (required) |
| `ENVIRONMENT` | Environment name (`local`, `development`, `production`) | `local` |

### Django Settings

The Celery configuration is defined in `apps/backend/app/settings.py`:

```python
# Redis settings
REDIS_HOST = config('REDIS_HOST')
REDIS_PORT = config('REDIS_PORT', cast=int)
REDIS_PASSWORD = config('REDIS_PASSWORD')

# Celery Settings
if ENVIRONMENT != 'local':
    # Use SSL for non-local environments
    CELERY_BROKER_URL = f"rediss://:{REDIS_PASSWORD}@{REDIS_HOST}:{REDIS_PORT}/0"
else:
    CELERY_BROKER_URL = f"redis://:{REDIS_PASSWORD}@{REDIS_HOST}:{REDIS_PORT}/0"

CELERY_RESULT_BACKEND = 'django-db'
CELERY_ACCEPT_CONTENT = ['application/json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = TIME_ZONE
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 30 * 60  # 30 minutes
CELERY_WORKER_CONCURRENCY = 4  # Adjust based on available CPU cores
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

# Task routing (customize as needed)
CELERY_TASK_ROUTES = {}
```

### Configuration Options Explained

| Setting | Description |
|---------|-------------|
| `CELERY_BROKER_URL` | Connection URL for Redis message broker |
| `CELERY_RESULT_BACKEND` | Uses Django database for storing task results |
| `CELERY_ACCEPT_CONTENT` | Only accept JSON serialized messages |
| `CELERY_TASK_SERIALIZER` | Serialize tasks as JSON |
| `CELERY_RESULT_SERIALIZER` | Serialize results as JSON |
| `CELERY_TIMEZONE` | Timezone for scheduled tasks |
| `CELERY_TASK_TRACK_STARTED` | Track when tasks start execution |
| `CELERY_TASK_TIME_LIMIT` | Maximum task execution time (30 minutes) |
| `CELERY_WORKER_CONCURRENCY` | Number of concurrent worker processes |
| `CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP` | Retry broker connection on startup |

### Celery App Initialization

The Celery app is initialized in `apps/backend/app/celery.py`:

```python
import os
from celery import Celery
from django.conf import settings

# Set the default Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')

# Create the Celery app
app = Celery('starter-backend-django')

# Load configuration from Django settings
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks from all registered Django apps
app.autodiscover_tasks()

@app.task(bind=True)
def debug_task(self):
    """Debug task for testing Celery setup."""
    print(f'Request: {self.request!r}')
```

---

## Creating Tasks

### Basic Task Definition

Create tasks in your app's `tasks.py` file:

```python
# apps/backend/<app_name>/tasks.py
from celery import shared_task

@shared_task
def simple_task(arg1, arg2):
    """A simple background task."""
    result = arg1 + arg2
    return result
```

### Task with Retry Logic

```python
from celery import shared_task

@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=60,  # 60 seconds
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_backoff_max=600,
)
def task_with_retry(self, user_id):
    """Task with automatic retry on failure."""
    try:
        # Perform task
        process_user_data(user_id)
    except TemporaryError as exc:
        # Retry with exponential backoff
        raise self.retry(exc=exc)
```

### Task with Time Limit

```python
@shared_task(
    bind=True,
    soft_time_limit=300,  # 5 minutes soft limit
    time_limit=360,       # 6 minutes hard limit
)
def long_running_task(self, data):
    """Task with custom time limits."""
    from celery.exceptions import SoftTimeLimitExceeded

    try:
        for item in data:
            process_item(item)
    except SoftTimeLimitExceeded:
        # Clean up and save progress
        save_progress()
        raise
```

### Task with Custom Queue

```python
@shared_task(queue='high-priority')
def urgent_task(notification_id):
    """Task routed to high-priority queue."""
    send_urgent_notification(notification_id)
```

### Calling Tasks

```python
from myapp.tasks import simple_task, task_with_retry

# Asynchronous execution (returns AsyncResult)
result = simple_task.delay(1, 2)

# With arguments
result = simple_task.apply_async(
    args=(1, 2),
    countdown=10,  # Execute after 10 seconds
)

# With ETA (specific execution time)
from datetime import datetime, timedelta
result = simple_task.apply_async(
    args=(1, 2),
    eta=datetime.now() + timedelta(hours=1),
)

# Get result (blocks until complete)
value = result.get(timeout=30)

# Check task status
print(result.status)  # PENDING, STARTED, SUCCESS, FAILURE
print(result.ready())  # True if task completed
```

---

## Task Scheduling

### Celery Beat Configuration

Add periodic tasks in Django settings:

```python
# apps/backend/app/settings.py
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    # Run every hour
    'hourly-cleanup': {
        'task': 'myapp.tasks.cleanup_old_records',
        'schedule': crontab(minute=0),
    },

    # Run every day at midnight
    'daily-report': {
        'task': 'myapp.tasks.generate_daily_report',
        'schedule': crontab(minute=0, hour=0),
    },

    # Run every Monday at 9 AM
    'weekly-digest': {
        'task': 'myapp.tasks.send_weekly_digest',
        'schedule': crontab(minute=0, hour=9, day_of_week=1),
    },

    # Run every 5 minutes
    'check-pending-tasks': {
        'task': 'myapp.tasks.check_pending_tasks',
        'schedule': 300.0,  # 300 seconds
    },
}
```

### Crontab Examples

| Schedule | Crontab Expression |
|----------|-------------------|
| Every minute | `crontab()` |
| Every hour | `crontab(minute=0)` |
| Every day at midnight | `crontab(minute=0, hour=0)` |
| Every Monday at 9 AM | `crontab(minute=0, hour=9, day_of_week=1)` |
| First day of month | `crontab(minute=0, hour=0, day_of_month=1)` |
| Weekdays at 8:30 AM | `crontab(minute=30, hour=8, day_of_week='1-5')` |

### Dynamic Scheduling

For dynamic scheduling, use Django models with django-celery-beat:

```python
# Install django-celery-beat
# pip install django-celery-beat

# Add to INSTALLED_APPS
INSTALLED_APPS = [
    # ...
    'django_celery_beat',
]

# Run migrations
# python manage.py migrate django_celery_beat
```

Create schedules via Django admin or programmatically:

```python
from django_celery_beat.models import PeriodicTask, IntervalSchedule

# Create interval
schedule, _ = IntervalSchedule.objects.get_or_create(
    every=10,
    period=IntervalSchedule.MINUTES,
)

# Create periodic task
PeriodicTask.objects.create(
    interval=schedule,
    name='Check pending orders',
    task='orders.tasks.check_pending_orders',
    args='[]',
    kwargs='{}',
)
```

---

## Monitoring and Management

### Task Results

Query task results from Django:

```python
from django_celery_results.models import TaskResult

# Get recent task results
recent_tasks = TaskResult.objects.order_by('-date_done')[:10]

# Get failed tasks
failed_tasks = TaskResult.objects.filter(status='FAILURE')

# Get task by ID
task_result = TaskResult.objects.get(task_id='task-uuid')
print(task_result.status)
print(task_result.result)
print(task_result.traceback)
```

### Command Line Management

```bash
# Start worker
celery -A app worker -l info

# Start worker with specific concurrency
celery -A app worker -l info --concurrency=2

# Start Beat scheduler
celery -A app beat -l info

# Start combined worker and beat (development only)
celery -A app worker -l info -B

# Inspect active workers
celery -A app inspect active

# Inspect scheduled tasks
celery -A app inspect scheduled

# Inspect reserved tasks
celery -A app inspect reserved

# Purge all pending tasks
celery -A app purge
```

### Flower Monitoring (Optional)

For a web-based monitoring dashboard:

```bash
# Install Flower
pip install flower

# Start Flower
celery -A app flower --port=5555

# With basic auth
celery -A app flower --port=5555 --basic_auth=user:password
```

Access the dashboard at `http://localhost:5555`.

---

## Docker Setup

### Docker Compose Services

The background job services are defined in `docker-compose.yml`:

```yaml
services:
  # Celery Worker
  celery:
    build:
      context: ./apps/backend
      dockerfile: Dockerfile
    container_name: monorepo_celery
    restart: unless-stopped
    command: celery -A app worker -l info
    volumes:
      - ./apps/backend:/app
      - backend_media:/app/media
    env_file:
      - .env
    environment:
      - DJANGO_SETTINGS_MODULE=app.settings
      - POSTGRESQL_HOST=db
      - POSTGRESQL_PORT=5432
      - REDIS_HOST=redis
      - REDIS_PORT=6379
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
    networks:
      - monorepo_network

  # Celery Beat Scheduler
  celery-beat:
    build:
      context: ./apps/backend
      dockerfile: Dockerfile
    container_name: monorepo_celery_beat
    restart: unless-stopped
    command: celery -A app beat -l info
    volumes:
      - ./apps/backend:/app
    env_file:
      - .env
    environment:
      - DJANGO_SETTINGS_MODULE=app.settings
      - POSTGRESQL_HOST=db
      - POSTGRESQL_PORT=5432
      - REDIS_HOST=redis
      - REDIS_PORT=6379
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
    networks:
      - monorepo_network
```

### Starting Services

```bash
# Start all services including Celery
docker-compose up -d

# Start only Celery worker
docker-compose up -d celery

# Start only Celery Beat
docker-compose up -d celery-beat

# View Celery worker logs
docker-compose logs -f celery

# View Celery Beat logs
docker-compose logs -f celery-beat

# Restart Celery worker
docker-compose restart celery
```

### Scaling Workers

Scale Celery workers for increased throughput:

```bash
# Scale to 3 worker containers
docker-compose up -d --scale celery=3
```

---

## Common Patterns

### Sending Emails Asynchronously

```python
# mails/tasks.py
from celery import shared_task
from mails.services import SimpleEmailService

@shared_task
def send_email_async(email_type, recipient_email, context_data):
    """Send email asynchronously."""
    email_service = SimpleEmailService()

    if email_type == 'welcome':
        email_service.send_welcome_email_by_email(recipient_email, context_data)
    elif email_type == 'password_reset':
        email_service.send_password_reset_email(
            recipient_email=recipient_email,
            recipient_name=context_data.get('name', ''),
            reset_url=context_data.get('reset_url'),
        )

# Usage
send_email_async.delay('welcome', 'user@example.com', {'name': 'John'})
```

### Sending Notifications Asynchronously

```python
# notifications/tasks.py
from celery import shared_task

@shared_task
def send_notification_async(user_id, organization_id, title, message, notification_type='info', metadata=None):
    """Create and send notification asynchronously."""
    from notifications.models import Notification
    from notifications.services import NotificationService
    from django.contrib.auth import get_user_model
    from organizations.models import Organization

    User = get_user_model()
    user = User.objects.get(id=user_id)
    organization = Organization.objects.get(id=organization_id)

    notification = Notification.objects.create(
        organization=organization,
        recipient=user,
        title=title,
        message=message,
        notification_type=notification_type,
        metadata=metadata or {},
    )

    notification_service = NotificationService()
    notification_service.send_notification(notification)

    return str(notification.id)

# Usage
send_notification_async.delay(
    user_id=str(user.id),
    organization_id=str(org.id),
    title='Task Completed',
    message='Your export is ready for download.',
    notification_type='success',
    metadata={'download_url': '/exports/123'},
)
```

### Processing Bulk Data

```python
# myapp/tasks.py
from celery import shared_task, group, chain, chord

@shared_task
def process_single_item(item_id):
    """Process a single item."""
    # Process item
    return item_id

@shared_task
def process_batch(item_ids):
    """Process items in batch."""
    results = []
    for item_id in item_ids:
        result = process_item(item_id)
        results.append(result)
    return results

@shared_task
def finalize_processing(results):
    """Finalize after all items processed."""
    # Aggregate results
    return f"Processed {len(results)} items"

# Execute tasks in parallel
job = group(process_single_item.s(id) for id in item_ids)
result = job.apply_async()

# Chain tasks sequentially
chain(
    process_batch.s([1, 2, 3]),
    finalize_processing.s(),
).apply_async()

# Chord: parallel tasks then callback
chord(
    [process_single_item.s(id) for id in item_ids],
    finalize_processing.s(),
).apply_async()
```

### Scheduled Report Generation

```python
# reports/tasks.py
from celery import shared_task
from django.utils import timezone
from datetime import timedelta

@shared_task
def generate_daily_report():
    """Generate and send daily report."""
    from reports.services import ReportService

    yesterday = timezone.now().date() - timedelta(days=1)
    report_service = ReportService()
    report = report_service.generate_daily_summary(yesterday)

    # Send to admins
    send_report_email.delay(report.id)

    return f"Report generated for {yesterday}"

@shared_task
def cleanup_old_records():
    """Clean up records older than 90 days."""
    from myapp.models import TemporaryData

    cutoff = timezone.now() - timedelta(days=90)
    deleted, _ = TemporaryData.objects.filter(created_at__lt=cutoff).delete()

    return f"Deleted {deleted} old records"
```

---

## Error Handling

### Task Exception Handling

```python
from celery import shared_task
from celery.exceptions import Reject, Retry

@shared_task(bind=True)
def task_with_error_handling(self, data):
    """Task with comprehensive error handling."""
    try:
        result = process_data(data)
        return result
    except ValidationError as exc:
        # Reject task permanently (don't retry)
        raise Reject(exc, requeue=False)
    except TemporaryError as exc:
        # Retry with backoff
        raise self.retry(exc=exc, countdown=60 * (self.request.retries + 1))
    except Exception as exc:
        # Log and re-raise
        import logging
        logger = logging.getLogger(__name__)
        logger.exception(f"Task failed: {exc}")
        raise
```

### Error Callbacks

```python
from celery import shared_task

@shared_task
def error_handler(request, exc, traceback):
    """Handle task errors."""
    import logging
    logger = logging.getLogger(__name__)

    logger.error(
        f"Task {request.id} failed: {exc}\n"
        f"Args: {request.args}\n"
        f"Kwargs: {request.kwargs}\n"
        f"Traceback: {traceback}"
    )

    # Send alert notification
    send_alert_to_admins(
        f"Task {request.task} failed",
        str(exc),
    )

# Link error handler to task
main_task.apply_async(
    args=(data,),
    link_error=error_handler.s(),
)
```

### Dead Letter Queue Pattern

```python
from celery import shared_task

@shared_task(
    bind=True,
    max_retries=3,
)
def task_with_dlq(self, data):
    """Task that moves to DLQ after max retries."""
    try:
        process_data(data)
    except Exception as exc:
        if self.request.retries >= self.max_retries:
            # Move to dead letter queue
            move_to_dlq.delay({
                'task': 'task_with_dlq',
                'data': data,
                'error': str(exc),
                'retries': self.request.retries,
            })
            return
        raise self.retry(exc=exc)

@shared_task
def move_to_dlq(task_info):
    """Store failed task for manual review."""
    from myapp.models import FailedTask

    FailedTask.objects.create(
        task_name=task_info['task'],
        task_data=task_info['data'],
        error_message=task_info['error'],
        retry_count=task_info['retries'],
    )
```

---

## Best Practices

### Task Design

1. **Keep tasks small and focused** - Each task should do one thing well
2. **Make tasks idempotent** - Tasks should produce the same result if run multiple times
3. **Avoid passing complex objects** - Pass IDs and fetch objects inside the task
4. **Use meaningful task names** - Name tasks clearly to aid debugging

```python
# Good: Pass ID, fetch in task
@shared_task
def process_order(order_id):
    order = Order.objects.get(id=order_id)
    # Process order

# Bad: Pass complex object
@shared_task
def process_order(order):  # Don't do this!
    # Process order
```

### Performance

1. **Set appropriate time limits** - Prevent tasks from running forever
2. **Use task routing** - Route different task types to appropriate queues
3. **Batch operations** - Group related operations in a single task when possible
4. **Use prefetch multiplier** - Adjust `CELERY_WORKER_PREFETCH_MULTIPLIER` for throughput

```python
# settings.py
CELERY_TASK_ROUTES = {
    'myapp.tasks.urgent_*': {'queue': 'high-priority'},
    'myapp.tasks.bulk_*': {'queue': 'bulk-operations'},
    'mails.tasks.*': {'queue': 'emails'},
}

CELERY_WORKER_PREFETCH_MULTIPLIER = 4
```

### Security

1. **Validate input data** - Never trust task arguments blindly
2. **Use JSON serialization** - Avoid pickle for security
3. **Limit task permissions** - Run workers with minimal permissions
4. **Secure Redis connection** - Use authentication and SSL in production

### Monitoring

1. **Log task execution** - Use logging for debugging and auditing
2. **Monitor queue lengths** - Alert on growing queue backlogs
3. **Track task durations** - Identify slow tasks for optimization
4. **Set up alerts** - Monitor for task failures and timeouts

---

## Troubleshooting

### Common Issues

**Tasks not executing:**
- Verify Celery worker is running: `docker-compose ps celery`
- Check worker logs: `docker-compose logs -f celery`
- Ensure Redis is accessible: `docker-compose ps redis`
- Verify task is imported: check `app.autodiscover_tasks()` finds your tasks

**Tasks stuck in PENDING:**
- Check if worker is consuming from correct queue
- Verify broker connection: check `CELERY_BROKER_URL`
- Look for serialization errors in worker logs
- Ensure task arguments are JSON-serializable

**Scheduled tasks not running:**
- Verify Celery Beat is running: `docker-compose ps celery-beat`
- Check Beat logs: `docker-compose logs -f celery-beat`
- Ensure `CELERY_BEAT_SCHEDULE` is configured correctly
- Check timezone settings match expected schedule

**Worker running out of memory:**
- Reduce `CELERY_WORKER_CONCURRENCY`
- Set `CELERY_WORKER_MAX_TASKS_PER_CHILD` to restart workers periodically
- Profile and optimize memory-intensive tasks
- Use task time limits to prevent runaway tasks

### Debug Commands

```python
# Check Celery configuration
from django.conf import settings
print(f"Broker URL: {settings.CELERY_BROKER_URL}")
print(f"Result Backend: {settings.CELERY_RESULT_BACKEND}")
print(f"Time Limit: {settings.CELERY_TASK_TIME_LIMIT}")
print(f"Concurrency: {settings.CELERY_WORKER_CONCURRENCY}")

# Test task execution
from app.celery import debug_task
result = debug_task.delay()
print(f"Task ID: {result.id}")
print(f"Status: {result.status}")

# Check registered tasks
from app.celery import app
print(app.tasks.keys())

# Check active workers
from app.celery import app
i = app.control.inspect()
print(f"Active: {i.active()}")
print(f"Scheduled: {i.scheduled()}")
print(f"Reserved: {i.reserved()}")
```

### Log Locations

- **Worker logs** - `docker-compose logs celery`
- **Beat logs** - `docker-compose logs celery-beat`
- **Django logs** - Check configured logging handlers
- **Redis logs** - `docker-compose logs redis`

---

## Related Documentation

- [Email System](./email-system.md) - Sending emails via background tasks
- [Notifications](./notifications.md) - Sending notifications asynchronously
- [Multi-Tenancy](./multi-tenancy.md) - Organization context in tasks
- [Audit Logging](./audit-logging.md) - Task execution tracking
- [Configuration Guide](../configuration/environment-variables.md) - Redis and Celery settings
- [Docker Setup](../configuration/docker.md) - Container configuration and scaling
