# Cookbook: Add a New Django Model

This cookbook provides a step-by-step guide for adding new Django models with migrations to the backend. We'll walk through creating a model following the patterns and best practices established in this codebase.

## Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Step 1: Plan Your Model](#step-1-plan-your-model)
- [Step 2: Create the Model File](#step-2-create-the-model-file)
- [Step 3: Register the Model](#step-3-register-the-model)
- [Step 4: Create Migrations](#step-4-create-migrations)
- [Step 5: Apply Migrations](#step-5-apply-migrations)
- [Step 6: Register with Admin](#step-6-register-with-admin)
- [Step 7: Add Tests](#step-7-add-tests)
- [Complete Example](#complete-example)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)

---

## Overview

This guide demonstrates how to add a new Django model following the established patterns in this codebase. The template uses specific conventions for models including:

- UUID primary keys
- Base classes for timestamps and auditing
- Multi-tenancy via organization scoping
- Audit logging with django-auditlog
- Modular file structure

### What You'll Learn

- Choosing the right base class for your model
- Creating models with proper field types and constraints
- Using mixins for organization scoping
- Generating and managing migrations
- Admin registration patterns
- Testing model behavior

---

## Prerequisites

Before starting, ensure you have:

- Backend service set up (`make install-backend`)
- Database running (PostgreSQL via Docker or local)
- Understanding of Django models basics
- Familiarity with the project structure

### Base Classes Reference

The `core/models.py` module provides several base classes:

| Base Class | Use Case | Provides |
|------------|----------|----------|
| `TimeStampedModel` | Basic models with timestamps | `id` (UUID), `created_at`, `updated_at` |
| `AuditedModel` | Models that track who created/modified | Above + `created_by`, `updated_by` |
| `OrganizationScopedMixin` | Multi-tenant data | `organization` (required FK) |
| `GlobalWithOrganizationMixin` | Optionally tenant-specific | `organization` (optional FK) |
| `FriendlyIdMixin` | Human-readable identifiers | `friendly_id` field |

---

## Step 1: Plan Your Model

Before writing code, consider:

### 1.1 Determine Scope

**Questions to answer:**

1. **Is this organization-specific data?**
   - Yes → Use `OrganizationScopedMixin`
   - Optional → Use `GlobalWithOrganizationMixin`
   - No → Skip organization mixin

2. **Do you need to track who created/modified records?**
   - Yes → Use `AuditedModel`
   - No → Use `TimeStampedModel`

3. **Do you need audit logging (change history)?**
   - Yes → Register with `@auditlog.register()`

### 1.2 Define Fields

Plan your fields:

```text
Model: Article
- title: CharField (required, max 255)
- content: TextField (optional)
- status: CharField with choices (draft, published, archived)
- published_at: DateTimeField (optional)
- author: ForeignKey to AppUser
- organization: via OrganizationScopedMixin
```

### 1.3 Identify Relationships

- **ForeignKey**: Many-to-one (e.g., Article → Author)
- **OneToOneField**: One-to-one (e.g., User → Profile)
- **ManyToManyField**: Many-to-many (e.g., Article → Tags)

---

## Step 2: Create the Model File

### 2.1 File Location

Models go in the app's `models/` directory with modular structure:

```
apps/backend/your_app/
├── models/
│   ├── __init__.py
│   └── article.py          # Your new model file
```

### 2.2 Create the Model

```python
# apps/backend/your_app/models/article.py

import uuid
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from auditlog.registry import auditlog

from core.models import AuditedModel, OrganizationScopedMixin


@auditlog.register()
class Article(AuditedModel, OrganizationScopedMixin):
    """
    Article model for content management within an organization.

    Inherits from:
    - AuditedModel: Provides id (UUID), created_at, updated_at, created_by, updated_by
    - OrganizationScopedMixin: Provides organization field for multi-tenancy
    """

    class Status(models.TextChoices):
        """Article status choices."""
        DRAFT = 'draft', _('Draft')
        PUBLISHED = 'published', _('Published')
        ARCHIVED = 'archived', _('Archived')

    # Core fields
    title = models.CharField(
        max_length=255,
        help_text=_('Title of the article')
    )
    slug = models.SlugField(
        max_length=255,
        blank=True,
        help_text=_('URL-friendly version of the title')
    )
    content = models.TextField(
        blank=True,
        null=True,
        help_text=_('Main content of the article')
    )
    excerpt = models.CharField(
        max_length=500,
        blank=True,
        null=True,
        help_text=_('Short summary of the article')
    )

    # Status and dates
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        help_text=_('Publication status of the article')
    )
    published_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When the article was published')
    )

    # Relationships
    author = models.ForeignKey(
        'app_users.AppUser',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='articles',
        help_text=_('Author of the article')
    )

    # Optional: Category relationship
    # category = models.ForeignKey(
    #     'Category',
    #     on_delete=models.SET_NULL,
    #     null=True,
    #     blank=True,
    #     related_name='articles'
    # )

    class Meta:
        verbose_name = _('Article')
        verbose_name_plural = _('Articles')
        ordering = ['-created_at']
        # Unique constraint: slug must be unique per organization
        constraints = [
            models.UniqueConstraint(
                fields=['organization', 'slug'],
                name='unique_article_slug_per_org'
            )
        ]
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['published_at']),
            models.Index(fields=['slug']),
            models.Index(fields=['author']),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        """Generate slug from title if not provided."""
        if not self.slug:
            from django.utils.text import slugify
            base_slug = slugify(self.title)
            self.slug = base_slug

            # Ensure uniqueness within organization
            counter = 1
            while Article.objects.filter(
                organization=self.organization,
                slug=self.slug
            ).exclude(pk=self.pk).exists():
                self.slug = f"{base_slug}-{counter}"
                counter += 1

        super().save(*args, **kwargs)

    def publish(self):
        """Publish the article."""
        self.status = self.Status.PUBLISHED
        self.published_at = timezone.now()
        self.save(update_fields=['status', 'published_at', 'updated_at'])

    def archive(self):
        """Archive the article."""
        self.status = self.Status.ARCHIVED
        self.save(update_fields=['status', 'updated_at'])

    @property
    def is_published(self):
        """Check if article is published."""
        return self.status == self.Status.PUBLISHED

    @property
    def is_draft(self):
        """Check if article is a draft."""
        return self.status == self.Status.DRAFT
```

### 2.3 Field Types Reference

Common Django field types and when to use them:

| Field Type | Use Case | Example |
|------------|----------|---------|
| `CharField` | Short text (< 255 chars) | Names, titles |
| `TextField` | Long text | Descriptions, content |
| `IntegerField` | Whole numbers | Counts, quantities |
| `DecimalField` | Precise decimals | Prices, percentages |
| `BooleanField` | True/False | Flags, toggles |
| `DateTimeField` | Date and time | Timestamps |
| `DateField` | Date only | Birth dates |
| `UUIDField` | Unique identifiers | IDs, tokens |
| `ForeignKey` | Many-to-one relation | Author, Category |
| `ManyToManyField` | Many-to-many relation | Tags, Permissions |
| `JSONField` | JSON data | Settings, metadata |
| `EmailField` | Email addresses | Contact info |
| `URLField` | URLs | Links, websites |
| `FileField` | File uploads | Documents |
| `ImageField` | Image uploads | Photos, avatars |

---

## Step 3: Register the Model

### 3.1 Update the `__init__.py`

Export your model in the package's `__init__.py`:

```python
# apps/backend/your_app/models/__init__.py

from your_app.models.article import Article

__all__ = [
    'Article',
]
```

### 3.2 Register App (if new)

If this is a new app, add it to `INSTALLED_APPS`:

```python
# apps/backend/app/settings.py

INSTALLED_APPS = [
    # ... existing apps
    'your_app',
]
```

---

## Step 4: Create Migrations

### 4.1 Generate Migrations

Use the Makefile command or Django directly:

```bash
# Using Makefile (recommended)
make makemigrations

# Or directly with Django
cd apps/backend
python manage.py makemigrations your_app

# With a descriptive name
python manage.py makemigrations your_app --name create_article_model
```

### 4.2 Review the Migration

Always review generated migrations before applying:

```python
# apps/backend/your_app/migrations/0001_initial.py

from django.db import migrations, models
import django.db.models.deletion
import uuid


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('organizations', '0001_initial'),
        ('app_users', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Article',
            fields=[
                ('id', models.UUIDField(
                    default=uuid.uuid4,
                    editable=False,
                    primary_key=True,
                    serialize=False
                )),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('title', models.CharField(max_length=255)),
                ('slug', models.SlugField(blank=True, max_length=255)),
                ('content', models.TextField(blank=True, null=True)),
                ('status', models.CharField(
                    choices=[
                        ('draft', 'Draft'),
                        ('published', 'Published'),
                        ('archived', 'Archived')
                    ],
                    default='draft',
                    max_length=20
                )),
                ('published_at', models.DateTimeField(blank=True, null=True)),
                ('author', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='articles',
                    to='app_users.appuser'
                )),
                ('organization', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='article_set',
                    to='organizations.organization'
                )),
                ('created_by', models.ForeignKey(
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='%(class)s_created',
                    to='app_users.appuser'
                )),
                ('updated_by', models.ForeignKey(
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='%(class)s_updated',
                    to='app_users.appuser'
                )),
            ],
            options={
                'verbose_name': 'Article',
                'verbose_name_plural': 'Articles',
                'ordering': ['-created_at'],
            },
        ),
        migrations.AddIndex(
            model_name='article',
            index=models.Index(fields=['status'], name='article_status_idx'),
        ),
        migrations.AddConstraint(
            model_name='article',
            constraint=models.UniqueConstraint(
                fields=('organization', 'slug'),
                name='unique_article_slug_per_org'
            ),
        ),
    ]
```

### 4.3 Preview Migration (Optional)

See what SQL will be executed:

```bash
python manage.py sqlmigrate your_app 0001
```

---

## Step 5: Apply Migrations

### 5.1 Run Migrations

```bash
# Using Makefile (recommended)
make migrate

# Or directly with Django
cd apps/backend
python manage.py migrate

# Migrate specific app only
python manage.py migrate your_app
```

### 5.2 Verify Migration

```bash
# Check migration status
python manage.py showmigrations your_app

# Output should show:
# your_app
#  [X] 0001_initial
```

---

## Step 6: Register with Admin

### 6.1 Create Admin Configuration

```python
# apps/backend/your_app/admin.py

from django.contrib import admin
from unfold.admin import ModelAdmin

from your_app.models import Article


@admin.register(Article)
class ArticleAdmin(ModelAdmin):
    """Admin configuration for Article model using Django Unfold."""

    list_display = [
        'title',
        'status',
        'author',
        'organization',
        'published_at',
        'created_at',
    ]

    list_filter = [
        'status',
        'organization',
        'created_at',
        'published_at',
    ]

    search_fields = [
        'title',
        'content',
        'slug',
        'author__email',
    ]

    readonly_fields = [
        'id',
        'slug',
        'created_at',
        'updated_at',
        'created_by',
        'updated_by',
    ]

    prepopulated_fields = {
        'slug': ('title',),
    }

    fieldsets = [
        (None, {
            'fields': ('title', 'slug', 'excerpt', 'content')
        }),
        ('Publication', {
            'fields': ('status', 'published_at', 'author')
        }),
        ('Organization', {
            'fields': ('organization',)
        }),
        ('Audit', {
            'fields': ('id', 'created_at', 'updated_at', 'created_by', 'updated_by'),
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

## Step 7: Add Tests

### 7.1 Create Test File

```python
# apps/backend/your_app/tests/test_models.py

import pytest
from django.utils import timezone
from django.core.exceptions import ValidationError

from your_app.models import Article
from app_users.models import AppUser
from organizations.models import Organization


@pytest.fixture
def organization(db):
    """Create a test organization."""
    return Organization.objects.create(
        name='Test Organization',
        slug='test-org',
        is_active=True
    )


@pytest.fixture
def user(db):
    """Create a test user."""
    return AppUser.objects.create_user(
        email='test@example.com',
        password='Test123!@#'
    )


@pytest.fixture
def article(db, organization, user):
    """Create a test article."""
    return Article.objects.create(
        title='Test Article',
        content='Test content',
        organization=organization,
        author=user,
        created_by=user
    )


@pytest.mark.django_db
class TestArticleModel:
    """Tests for Article model."""

    def test_create_article(self, organization, user):
        """Test creating an article."""
        article = Article.objects.create(
            title='New Article',
            content='Article content',
            organization=organization,
            author=user
        )

        assert article.id is not None
        assert article.title == 'New Article'
        assert article.status == Article.Status.DRAFT
        assert article.slug == 'new-article'

    def test_article_str(self, article):
        """Test article string representation."""
        assert str(article) == 'Test Article'

    def test_auto_slug_generation(self, organization):
        """Test automatic slug generation from title."""
        article = Article.objects.create(
            title='My Great Article!',
            organization=organization
        )
        assert article.slug == 'my-great-article'

    def test_unique_slug_per_organization(self, organization):
        """Test that slugs are unique per organization."""
        Article.objects.create(
            title='Same Title',
            organization=organization
        )
        article2 = Article.objects.create(
            title='Same Title',
            organization=organization
        )

        # Second article should have a different slug
        assert article2.slug == 'same-title-1'

    def test_publish_article(self, article):
        """Test publishing an article."""
        assert article.status == Article.Status.DRAFT
        assert article.published_at is None

        article.publish()

        assert article.status == Article.Status.PUBLISHED
        assert article.published_at is not None

    def test_archive_article(self, article):
        """Test archiving an article."""
        article.archive()
        assert article.status == Article.Status.ARCHIVED

    def test_is_published_property(self, article):
        """Test is_published property."""
        assert article.is_published is False
        article.publish()
        assert article.is_published is True

    def test_is_draft_property(self, article):
        """Test is_draft property."""
        assert article.is_draft is True
        article.publish()
        assert article.is_draft is False

    def test_timestamps_auto_set(self, article):
        """Test that timestamps are automatically set."""
        assert article.created_at is not None
        assert article.updated_at is not None

    def test_organization_required(self, user):
        """Test that organization is required."""
        from django.db import IntegrityError

        with pytest.raises(IntegrityError):
            Article.objects.create(
                title='No Org Article',
                author=user
            )
```

### 7.2 Run Tests

```bash
# Run all tests for the app
pytest apps/backend/your_app/

# Run with coverage
pytest apps/backend/your_app/ --cov=your_app --cov-report=html

# Run specific test class
pytest apps/backend/your_app/tests/test_models.py::TestArticleModel -v
```

---

## Complete Example

Here's the complete file structure for adding an Article model:

```
apps/backend/your_app/
├── __init__.py
├── admin.py
├── apps.py
├── models/
│   ├── __init__.py
│   └── article.py
├── migrations/
│   ├── __init__.py
│   └── 0001_initial.py
└── tests/
    ├── __init__.py
    └── test_models.py
```

---

## Best Practices

### Model Design

1. **Use Base Classes**: Always inherit from `TimeStampedModel` or `AuditedModel`
2. **Use UUIDs**: Primary keys are UUIDs by default via base classes
3. **Add Indexes**: Include database indexes for frequently queried fields
4. **Use Constraints**: Add database-level constraints for data integrity
5. **Register with Auditlog**: Use `@auditlog.register()` for automatic change tracking
6. **Use OrganizationScopedMixin**: For multi-tenant data isolation

### Field Definitions

1. **Always Add `help_text`**: Document what each field is for
2. **Use `gettext_lazy`**: For translatable strings (`_('Field name')`)
3. **Set Sensible Defaults**: Provide defaults where appropriate
4. **Use Choices for Enums**: Define `TextChoices` classes for status fields
5. **Consider Null vs Blank**:
   - `null=True`: Database allows NULL
   - `blank=True`: Forms allow empty values
   - Usually set both together for optional fields

### Migrations

1. **Review Before Applying**: Always check generated migrations
2. **Use Descriptive Names**: `--name add_status_field`
3. **Keep Migrations Small**: One logical change per migration
4. **Never Edit Applied Migrations**: Create new migrations instead
5. **Test in Development First**: Apply to dev database before production

### Relationships

1. **Use `SET_NULL` for Optional FKs**: Prevents cascade deletes
2. **Use `CASCADE` for Required FKs**: Deletes related records
3. **Use `PROTECT` for Critical FKs**: Prevents deleting referenced records
4. **Always Set `related_name`**: Enables reverse lookups

### Performance

1. **Add Indexes on Foreign Keys**: Improves join performance
2. **Index Frequently Filtered Fields**: Status, dates, etc.
3. **Use `select_related()`**: For single-valued relationships
4. **Use `prefetch_related()`**: For multi-valued relationships

---

## Troubleshooting

### Common Issues

#### 1. Migration Conflicts

**Problem**: Multiple developers created migrations from the same base.

**Solution**: Merge migrations:

```bash
python manage.py makemigrations --merge
```

#### 2. "No Changes Detected"

**Problem**: `makemigrations` says no changes detected.

**Solutions**:
1. Ensure app is in `INSTALLED_APPS`
2. Check model is imported in `models/__init__.py`
3. Run with app name: `python manage.py makemigrations your_app`

#### 3. Foreign Key Errors

**Problem**: Cannot create migration due to missing related model.

**Solution**: Add dependencies in migration:

```python
dependencies = [
    ('app_users', '0001_initial'),
    ('organizations', '0001_initial'),
]
```

#### 4. Circular Import Errors

**Problem**: Import errors when models reference each other.

**Solution**: Use string references:

```python
# Instead of:
from app_users.models import AppUser
author = models.ForeignKey(AppUser, ...)

# Use:
author = models.ForeignKey('app_users.AppUser', ...)
```

#### 5. Database Schema Mismatch

**Problem**: Model doesn't match database schema.

**Solutions**:
1. Check for unapplied migrations: `python manage.py showmigrations`
2. Reset migrations (dev only):
   ```bash
   python manage.py migrate your_app zero
   rm apps/backend/your_app/migrations/0*.py
   python manage.py makemigrations your_app
   python manage.py migrate your_app
   ```

#### 6. "Table Already Exists"

**Problem**: Migration fails because table exists.

**Solutions**:
1. Fake the migration: `python manage.py migrate your_app --fake`
2. Or fake specific migration: `python manage.py migrate your_app 0001 --fake`

---

## Related Documentation

- [Backend Architecture](../architecture/backend.md) - Backend architecture overview
- [Add New API Endpoint](./add-new-api-endpoint.md) - Creating API endpoints for your model
- [Multi-Tenancy](../features/multi-tenancy.md) - Organization-based isolation
- [RBAC System](../features/rbac.md) - Role-Based Access Control
