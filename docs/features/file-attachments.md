# File Attachments

This document covers the file attachment system in the Django backend, including file uploads, storage configuration, S3 integration, and the polymorphic attachment model.

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [File Attachment Model](#file-attachment-model)
- [File Storage](#file-storage)
- [S3 Configuration](#s3-configuration)
- [API Endpoints](#api-endpoints)
- [Backend Usage](#backend-usage)
- [Frontend Integration](#frontend-integration)
- [Security Features](#security-features)
- [Configuration](#configuration)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)
- [Related Documentation](#related-documentation)

---

## Overview

The file attachment system provides a flexible, multi-tenant file management solution with the following features:

- **Polymorphic attachments** - Attach files to any model using Django's GenericForeignKey
- **Multi-tenant isolation** - Files are scoped to organizations automatically
- **Dual storage backends** - Local filesystem for development, S3 for production
- **Security validation** - Forbidden file extension checking to prevent malicious uploads
- **Soft delete support** - Files can be deactivated without permanent deletion
- **Bulk uploads** - Upload multiple files in a single request

The system is built on Django's file handling with `django-storages` for S3 integration.

---

## Architecture

### Component Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  │
│  │  Upload Form    │  │  File List      │  │  Download Link  │  │
│  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘  │
└───────────┼─────────────────────┼─────────────────────┼─────────┘
            │                     │                     │
            ▼                     ▼                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                         API Layer                                │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  │
│  │  Create View    │  │  List View      │  │  Download View  │  │
│  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘  │
└───────────┼─────────────────────┼─────────────────────┼─────────┘
            │                     │                     │
            ▼                     ▼                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FileAttachment Model                        │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │  GenericForeignKey  │  Organization  │  File Path  │ Audit  ││
│  └─────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Storage Backend                             │
│  ┌────────────────────────┐  ┌────────────────────────────────┐ │
│  │  FileSystemStorage     │  │  S3Boto3Storage                │ │
│  │  (Development)         │  │  (Production)                  │ │
│  └────────────────────────┘  └────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### Design Principles

1. **Composition over Inheritance** - FileAttachment uses GenericForeignKey for maximum flexibility
2. **Multi-tenant by Default** - All files are scoped to an organization
3. **Environment-aware Storage** - Automatic storage backend selection based on environment
4. **Security First** - Extension validation and organization verification on all operations

---

## File Attachment Model

The `FileAttachment` model (`apps/backend/files/models/file.py`) is the core model for managing file uploads.

### Key Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Primary key (auto-generated) |
| `name` | CharField | Display name of the file |
| `file_path` | FileField | Path to the uploaded file |
| `is_active` | Boolean | Whether the attachment is active (soft delete) |
| `content_type` | ForeignKey | Django ContentType of the attached object |
| `object_id` | UUIDField | ID of the attached object |
| `organization` | ForeignKey | Organization this file belongs to |

### Audit Fields

| Field | Type | Description |
|-------|------|-------------|
| `created_at` | DateTime | Upload timestamp |
| `updated_at` | DateTime | Last modification timestamp |
| `created_by` | ForeignKey | User who uploaded the file |
| `updated_by` | ForeignKey | User who last modified the file |

### File Type Detection

The system automatically detects file types based on extension:

| File Type | Extensions |
|-----------|------------|
| `pdf` | `.pdf` |
| `word` | `.doc`, `.docx` |
| `excel` | `.xls`, `.xlsx` |
| `powerpoint` | `.ppt`, `.pptx` |
| `image` | `.jpg`, `.jpeg`, `.png`, `.gif` |
| `text` | `.txt` |
| `other` | All other allowed extensions |

### Example File Attachment Object

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "project-report.pdf",
  "file_path": "production/files/2024/01/project-report.pdf",
  "is_active": true,
  "organization": "660e8400-e29b-41d4-a716-446655440001",
  "organization_name": "Acme Corp",
  "content_type": 15,
  "content_type_name": "project",
  "object_id": "770e8400-e29b-41d4-a716-446655440002",
  "file_type": "pdf",
  "file_size": 1048576,
  "file_url": "https://bucket.s3.amazonaws.com/production/files/2024/01/project-report.pdf",
  "created_at": "2024-01-15T10:30:00Z",
  "created_by": "880e8400-e29b-41d4-a716-446655440003"
}
```

---

## File Storage

### Storage Backend Selection

The storage backend is automatically selected based on the `ENVIRONMENT` setting:

| Environment | Storage Backend | Description |
|-------------|-----------------|-------------|
| `local` | FileSystemStorage | Files stored in `media/` directory |
| `development` | FileSystemStorage | Files stored in `media/` directory |
| `staging` | S3Boto3Storage | Files stored in AWS S3 bucket |
| `production` | S3Boto3Storage | Files stored in AWS S3 bucket |

### Upload Path Structure

Files are organized using a date-based directory structure:

```
{environment}/files/{YYYY}/{MM}/{filename}
```

Example paths:
- Development: `local/files/2024/01/document.pdf`
- Production: `production/files/2024/01/document.pdf`

### Custom Upload Paths

Models can define custom upload paths by implementing `get_file_upload_path()`:

```python
class Project(OrganizationScopedMixin, AuditedModel, FileCapableMixin):
    name = models.CharField(max_length=255)

    def get_file_upload_path(self, filename):
        """Custom path for project files."""
        return f'{ENVIRONMENT}/projects/{self.id}/files/{filename}'
```

---

## S3 Configuration

### AWS Settings

Configure S3 storage using environment variables:

```bash
# .env

# S3 credentials and bucket
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_STORAGE_BUCKET_NAME=your-bucket-name
AWS_S3_REGION_NAME=us-east-1

# Custom domain (CloudFront or S3)
AWS_S3_CUSTOM_DOMAIN=cdn.yourdomain.com

# CloudFront signed URLs (optional)
AWS_CLOUDFRONT_KEY_ID=your-key-id
AWS_CLOUDFRONT_KEY=your-private-key-base64
```

### S3 Settings in Django

```python
# apps/backend/app/settings.py

# S3 configuration
AWS_ACCESS_KEY_ID = config('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = config('AWS_SECRET_ACCESS_KEY')
AWS_STORAGE_BUCKET_NAME = config('AWS_STORAGE_BUCKET_NAME')
AWS_S3_REGION_NAME = config('AWS_S3_REGION_NAME', default='us-east-1')
AWS_S3_CUSTOM_DOMAIN = config('AWS_S3_CUSTOM_DOMAIN', default=None)

# URL expiration for signed URLs
AWS_QUERYSTRING_EXPIRE = 120  # 2 minutes

# Additional S3 settings
AWS_S3_SIGNATURE_VERSION = 's3v4'
AWS_S3_ADDRESSING_STYLE = "virtual"
AWS_S3_FILE_OVERWRITE = False  # Don't overwrite existing files
AWS_DEFAULT_ACL = None  # Use bucket default ACL
AWS_S3_VERIFY = True  # Verify SSL certificates
```

### CloudFront Integration

For improved performance and security, configure CloudFront:

```bash
# .env
AWS_S3_CUSTOM_DOMAIN=dxxxxxxxxxxxxx.cloudfront.net
AWS_CLOUDFRONT_KEY_ID=KXXXXXXXXXX
AWS_CLOUDFRONT_KEY=base64-encoded-private-key
```

CloudFront provides:
- **Global CDN** - Faster file delivery worldwide
- **Signed URLs** - Time-limited access to files
- **HTTPS** - Secure file transfer
- **Caching** - Reduced S3 requests and costs

---

## API Endpoints

### List/Create File Attachments

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/file-attachments/` | GET | List file attachments (filtered by organization) |
| `/api/file-attachments/` | POST | Create a new file attachment |

**List Query Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `content_type_id` | Integer | Filter by content type ID |
| `object_id` | UUID | Filter by attached object ID |

**Create Request:**

```http
POST /api/file-attachments/
Authorization: Bearer <access_token>
Content-Type: multipart/form-data

{
  "name": "document.pdf",
  "file_path": <file>,
  "content_type": 15,
  "object_id": "770e8400-e29b-41d4-a716-446655440002",
  "is_active": true
}
```

**Success Response:**

- **Code**: 201 CREATED
- **Content**:

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "document.pdf",
  "file_path": "production/files/2024/01/document.pdf",
  "file_type": "pdf",
  "file_size": 1048576,
  "file_url": "https://bucket.s3.amazonaws.com/...",
  "is_active": true,
  "created_at": "2024-01-15T10:30:00Z"
}
```

---

### Retrieve/Update/Delete File Attachment

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/file-attachments/:id/` | GET | Retrieve file attachment details |
| `/api/file-attachments/:id/` | PUT | Update file attachment |
| `/api/file-attachments/:id/` | PATCH | Partial update file attachment |
| `/api/file-attachments/:id/` | DELETE | Soft delete file attachment |

**Update Request:**

```http
PATCH /api/file-attachments/550e8400-e29b-41d4-a716-446655440000/
Authorization: Bearer <access_token>
Content-Type: multipart/form-data

{
  "name": "updated-document.pdf",
  "file_path": <new_file>
}
```

**Delete Behavior:**

DELETE requests perform a **soft delete** (sets `is_active=false`) rather than permanently removing the file.

---

### Download File Attachment

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/file-attachments/:id/download/` | GET | Download file content |

**Request:**

```http
GET /api/file-attachments/550e8400-e29b-41d4-a716-446655440000/download/
Authorization: Bearer <access_token>
```

**Response:**

- **Code**: 200 OK
- **Content-Type**: `application/octet-stream`
- **Headers**: `Content-Disposition: attachment; filename="document.pdf"`

---

### Bulk Create File Attachments

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/file-attachments/bulk/` | POST | Create multiple file attachments |

**Request:**

```http
POST /api/file-attachments/bulk/
Authorization: Bearer <access_token>
Content-Type: multipart/form-data

{
  "files": [<file1>, <file2>, <file3>],
  "content_type": 15,
  "object_id": "770e8400-e29b-41d4-a716-446655440002",
  "is_active": true
}
```

**Success Response:**

- **Code**: 201 CREATED
- **Content**:

```json
{
  "message": "3 file attachment(s) created successfully",
  "attachments": [
    { "id": "...", "name": "file1.pdf", ... },
    { "id": "...", "name": "file2.pdf", ... },
    { "id": "...", "name": "file3.pdf", ... }
  ]
}
```

**Limits:**

- Maximum 100 files per bulk upload

---

### File Attachment Versioning

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/file-attachments/:id/versions/` | POST | Create new version (placeholder) |

> **Note:** File versioning is currently a placeholder for future implementation. The endpoint returns 501 Not Implemented.

---

## Backend Usage

### Using FileCapableMixin

Add file attachment capability to any model:

```python
from django.contrib.contenttypes.fields import GenericRelation
from core.models import OrganizationScopedMixin, AuditedModel
from files.models import FileAttachment, FileCapableMixin

class Project(OrganizationScopedMixin, AuditedModel, FileCapableMixin):
    name = models.CharField(max_length=255)

    # Add GenericRelation for easy access to attachments
    file_attachments = GenericRelation(
        FileAttachment,
        related_query_name='project'
    )

    def get_file_upload_path(self, filename):
        """Optional: customize upload path for project files."""
        return f'{ENVIRONMENT}/projects/{self.id}/files/{filename}'
```

### Adding File Attachments

```python
# Using the mixin helper method
project = Project.objects.get(id=project_id)
attachment = project.add_file_attachment(
    name="document.pdf",
    file_path=uploaded_file,
    created_by=request.user
)

# Using FileAttachment directly
from files.models import FileAttachment
from django.contrib.contenttypes.models import ContentType

content_type = ContentType.objects.get_for_model(Project)
attachment = FileAttachment.objects.create(
    content_type=content_type,
    object_id=project.id,
    name="document.pdf",
    file_path=uploaded_file,
    organization=project.organization,
    created_by=request.user
)
```

### Retrieving File Attachments

```python
# Using the mixin helper method
project = Project.objects.get(id=project_id)
active_files = project.get_file_attachments(active_only=True)
all_files = project.get_file_attachments(active_only=False)

# Using GenericRelation
project.file_attachments.filter(is_active=True)

# Using FileAttachment queryset
from django.contrib.contenttypes.models import ContentType

content_type = ContentType.objects.get_for_model(Project)
attachments = FileAttachment.objects.filter(
    content_type=content_type,
    object_id=project.id,
    organization=project.organization,
    is_active=True
)
```

### Soft Deleting Files

```python
# Soft delete (recommended)
attachment.soft_delete(deleted_by=request.user)

# This sets is_active=False and updates updated_by
# The file remains in storage for audit purposes
```

### Getting File Metadata

```python
attachment = FileAttachment.objects.get(id=attachment_id)

# Get file type
file_type = attachment.get_file_type()  # Returns 'pdf', 'image', etc.

# Get file size in bytes
file_size = attachment.get_file_size()

# Get file URL
file_url = attachment.file_path.url
```

---

## Frontend Integration

### Uploading Files

```typescript
// Single file upload
const uploadFile = async (file: File, objectId: string, contentTypeId: number) => {
  const formData = new FormData();
  formData.append('file_path', file);
  formData.append('name', file.name);
  formData.append('content_type', contentTypeId.toString());
  formData.append('object_id', objectId);

  const response = await fetch('/api/file-attachments/', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${authStore.access}`,
      // Note: Don't set Content-Type for FormData
    },
    body: formData,
  });

  if (!response.ok) {
    throw new Error('Upload failed');
  }

  return response.json();
};
```

### Bulk Upload

```typescript
// Multiple file upload
const uploadFiles = async (
  files: File[],
  objectId: string,
  contentTypeId: number
) => {
  const formData = new FormData();

  files.forEach((file) => {
    formData.append('files', file);
  });
  formData.append('content_type', contentTypeId.toString());
  formData.append('object_id', objectId);

  const response = await fetch('/api/file-attachments/bulk/', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${authStore.access}`,
    },
    body: formData,
  });

  return response.json();
};
```

### Listing Files

```typescript
// List files for an object
const listFiles = async (contentTypeId: number, objectId: string) => {
  const params = new URLSearchParams({
    content_type_id: contentTypeId.toString(),
    object_id: objectId,
  });

  const response = await fetch(`/api/file-attachments/?${params}`, {
    headers: {
      'Authorization': `Bearer ${authStore.access}`,
    },
  });

  return response.json();
};
```

### Downloading Files

```typescript
// Download file
const downloadFile = async (attachmentId: string, filename: string) => {
  const response = await fetch(`/api/file-attachments/${attachmentId}/download/`, {
    headers: {
      'Authorization': `Bearer ${authStore.access}`,
    },
  });

  if (!response.ok) {
    throw new Error('Download failed');
  }

  // Create download link
  const blob = await response.blob();
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  window.URL.revokeObjectURL(url);
};

// Or use the file_url directly for S3 files
const openFile = (fileUrl: string) => {
  window.open(fileUrl, '_blank');
};
```

### Deleting Files

```typescript
// Soft delete file
const deleteFile = async (attachmentId: string) => {
  const response = await fetch(`/api/file-attachments/${attachmentId}/`, {
    method: 'DELETE',
    headers: {
      'Authorization': `Bearer ${authStore.access}`,
    },
  });

  if (!response.ok) {
    throw new Error('Delete failed');
  }

  return true;
};
```

---

## Security Features

### Forbidden File Extensions

The following file extensions are blocked for security:

| Category | Extensions |
|----------|------------|
| **Executables** | `.exe`, `.dll`, `.so`, `.bin`, `.bat`, `.cmd`, `.msi`, `.sh` |
| **Scripts** | `.js`, `.py`, `.php`, `.rb`, `.pl` |
| **Windows** | `.app`, `.jar`, `.com`, `.gadget`, `.ws`, `.wsf`, `.vb`, `.vbs` |
| **PowerShell** | `.ps1`, `.ps1xml`, `.ps2`, `.ps2xml`, `.psc1`, `.psc2` |
| **Shell** | `.msh`, `.msh1`, `.msh2`, `.mshxml`, `.msh1xml`, `.msh2xml` |

Attempting to upload a file with a forbidden extension returns:

```json
{
  "file_path": ["Files with extension .exe are not allowed for security reasons."]
}
```

### Organization Isolation

All file operations are scoped to the current organization:

1. Files are automatically assigned to the request's organization
2. List/retrieve operations filter by organization
3. Attachments can only be linked to objects within the same organization
4. Cross-organization access is prevented at the serializer level

### Permission Checks

File operations require appropriate permissions:

| Operation | Required Permission |
|-----------|---------------------|
| List | `view_fileattachment` |
| Create | `add_fileattachment` |
| Update | `change_fileattachment` |
| Delete | `delete_fileattachment` |
| Download | `view_fileattachment` |

### Content Object Validation

When creating attachments, the system validates:

1. The content type exists and is valid
2. The referenced object exists
3. The object belongs to the current organization

---

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `ENVIRONMENT` | Environment name (local, development, staging, production) | `local` |
| `AWS_ACCESS_KEY_ID` | AWS access key for S3 | Required in production |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key for S3 | Required in production |
| `AWS_STORAGE_BUCKET_NAME` | S3 bucket name | Required in production |
| `AWS_S3_REGION_NAME` | AWS region | `us-east-1` |
| `AWS_S3_CUSTOM_DOMAIN` | Custom domain (CloudFront) | Optional |
| `AWS_CLOUDFRONT_KEY_ID` | CloudFront key pair ID | Optional |
| `AWS_CLOUDFRONT_KEY` | CloudFront private key (base64) | Optional |

### Storage Settings

```python
# Development storage (automatic when ENVIRONMENT is local/development)
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
}
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
MEDIA_URL = '/media/'

# Production storage (automatic when ENVIRONMENT is staging/production)
STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
    },
}
```

---

## Best Practices

### File Uploads

1. **Validate file size** - Implement client-side and server-side file size limits
2. **Use bulk uploads** - Upload multiple files in one request when possible
3. **Show progress** - Provide upload progress indicators for large files
4. **Handle errors gracefully** - Display user-friendly error messages

### Storage

1. **Use environment-appropriate storage** - Local for dev, S3 for production
2. **Configure CloudFront** - Use CDN for better performance in production
3. **Set appropriate bucket policies** - Restrict public access to S3 buckets
4. **Enable versioning** - Turn on S3 versioning for file recovery

### Security

1. **Never trust file extensions alone** - Consider content-type validation
2. **Scan uploaded files** - Implement virus scanning for production
3. **Use signed URLs** - Configure CloudFront signed URLs for sensitive files
4. **Audit file access** - Log file downloads for compliance

### Organization

1. **Use custom upload paths** - Organize files by model/entity
2. **Implement soft deletes** - Preserve files for audit trails
3. **Clean up orphaned files** - Periodically remove inactive attachments
4. **Monitor storage usage** - Track S3 costs and storage growth

---

## Troubleshooting

### Common Issues

**File upload fails with "Organization context is required":**
- Ensure the organization middleware is properly configured
- Check that the request includes valid authentication
- Verify the organization is set on the request

**File not found on download:**
- Check if the file exists in storage (S3 or local)
- Verify the file_path field is not empty
- Ensure S3 credentials are configured correctly

**Extension validation error:**
- Check if the file extension is in the forbidden list
- Rename the file to an allowed extension
- Contact admin if the extension should be allowed

**Access denied to S3 files:**
- Verify AWS credentials in environment variables
- Check S3 bucket permissions and policies
- Ensure the IAM user has appropriate S3 permissions

**Files not appearing in list:**
- Check if files are marked as `is_active=True`
- Verify the organization filter is correct
- Confirm the content_type and object_id parameters

### Debug Tips

```python
# Check file attachment status
attachment = FileAttachment.objects.get(id=attachment_id)
print(f"File path: {attachment.file_path}")
print(f"File URL: {attachment.file_path.url if attachment.file_path else 'None'}")
print(f"Is active: {attachment.is_active}")
print(f"Organization: {attachment.organization}")
print(f"Content type: {attachment.content_type}")
print(f"Object ID: {attachment.object_id}")

# Verify storage backend
from django.conf import settings
print(f"Storage backend: {settings.STORAGES['default']['BACKEND']}")
print(f"Environment: {settings.ENVIRONMENT}")
```

```bash
# Test S3 connectivity
aws s3 ls s3://your-bucket-name/ --region us-east-1

# Check file exists in S3
aws s3 ls s3://your-bucket-name/production/files/2024/01/document.pdf
```

### Admin Interface

The Django admin interface provides:

- List view with filters for organization, content type, and status
- Bulk actions to activate/deactivate files
- Search by file name and organization
- Inline file preview and download links

Access at: `/admin/files/fileattachment/`

---

## Related Documentation

- [Multi-Tenancy](./multi-tenancy.md) - Organizations and tenant isolation
- [Authentication](./authentication.md) - JWT authentication for API access
- [Role-Based Access Control](./rbac.md) - Permissions for file operations
- [Audit Logging](./audit-logging.md) - File operation tracking
- [Environment Variables](../configuration/environment-variables.md) - Complete configuration reference
- [Docker Configuration](../configuration/docker.md) - Container setup for file storage
