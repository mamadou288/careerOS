# Email System

This document covers the email system architecture, configuration, templates, and sending mechanisms for transactional emails.

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Configuration](#configuration)
- [Email Templates](#email-templates)
- [Email Service](#email-service)
- [Multi-Language Support](#multi-language-support)
- [Email Logging](#email-logging)
- [Admin Interface](#admin-interface)
- [Development Mode](#development-mode)
- [Sending Custom Emails](#sending-custom-emails)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)
- [Related Documentation](#related-documentation)

---

## Overview

The email system provides a robust infrastructure for sending transactional emails. Key features include:

- **Template-based emails** - Database-stored templates with Django template engine support
- **Multi-language support** - Built-in translations for English and French
- **Email logging** - Complete audit trail of all sent emails
- **Fallback mechanism** - Hardcoded templates when database templates are unavailable
- **Development mode** - Console output instead of actual email sending
- **Branding customization** - Company name, logo, and domain configuration

The system is implemented in the `mails` Django app and integrates with the authentication and user management features.

---

## Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Email System                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────────────┐  │
│  │  SimpleEmail    │───▶│  EmailTemplate  │───▶│  SMTP Server            │  │
│  │  Service        │    │  (Database)     │    │  (Production)           │  │
│  └────────┬────────┘    └─────────────────┘    └─────────────────────────┘  │
│           │                                                                  │
│           │             ┌─────────────────┐    ┌─────────────────────────┐  │
│           └────────────▶│  Hardcoded      │───▶│  Console Output         │  │
│           (fallback)    │  Templates      │    │  (Development)          │  │
│                         └─────────────────┘    └─────────────────────────┘  │
│                                                                              │
│  ┌─────────────────┐    ┌─────────────────┐                                 │
│  │  Translations   │    │  EmailLog       │                                 │
│  │  (EN/FR)        │    │  (Audit Trail)  │                                 │
│  └─────────────────┘    └─────────────────┘                                 │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Module Structure

```
apps/backend/mails/
├── models.py                    # EmailTemplate, EmailLog models
├── services.py                  # SimpleEmailService class
├── admin.py                     # Django admin configuration
├── signals.py                   # Email-related signals
├── views.py                     # Email-related views
├── notifications/
│   ├── common.py               # Email layout and footer
│   ├── translations.py         # Multi-language translations
│   └── auth/
│       ├── welcome.py          # Welcome email content
│       ├── verification.py     # Email verification content
│       ├── password_reset.py   # Password reset content
│       ├── password_change.py  # Password change content
│       └── invitation.py       # Invitation email content
└── management/commands/
    └── initialize_email_templates.py  # Template initialization command
```

---

## Configuration

### Environment Variables

Configure email settings in your `.env` file:

| Variable | Description | Default |
|----------|-------------|---------|
| `EMAIL_BACKEND` | Django email backend class | `django.core.mail.backends.console.EmailBackend` |
| `EMAIL_HOST` | SMTP server hostname | `smtp.example.com` |
| `EMAIL_PORT` | SMTP server port | `465` |
| `EMAIL_USE_SSL` | Use SSL for SMTP | `True` |
| `EMAIL_USE_TLS` | Use TLS for SMTP | `False` |
| `EMAIL_HOST_USER` | SMTP authentication username | (empty) |
| `EMAIL_HOST_PASSWORD` | SMTP authentication password | (empty) |
| `DEFAULT_FROM_EMAIL` | Default sender email address | `noreply@example.com` |
| `APP_SEND_EMAILS_IN_DEV` | Send actual emails in development | `False` |
| `APP_REQUIRE_EMAIL_VERIFICATION` | Require email verification for registration | `True` |

### Branding Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `SENDER_COMPANY` | Company name for email footer | `Your Company` |
| `TARGET_COMPANY` | Company name shown in emails | `Your Company` |
| `COMPANY_DOMAIN` | Company domain for links | `example.com` |
| `COMPANY_LOGO_URL` | URL to company logo | `https://example.com/logo.png` |
| `DEFAULT_ORGANIZATION_LANGUAGE` | Default language for emails | `FR` |

### Development Configuration

For local development, use the console backend:

```bash
# .env (development)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
APP_SEND_EMAILS_IN_DEV=False
```

### Production Configuration

For production, configure SMTP:

```bash
# .env (production)
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.your-provider.com
EMAIL_PORT=465
EMAIL_USE_SSL=True
EMAIL_HOST_USER=your-smtp-username
EMAIL_HOST_PASSWORD=your-smtp-password
DEFAULT_FROM_EMAIL=noreply@yourcompany.com
APP_SEND_EMAILS_IN_DEV=True

# Branding
SENDER_COMPANY=Your Company Name
TARGET_COMPANY=Your Company Name
COMPANY_DOMAIN=yourcompany.com
COMPANY_LOGO_URL=https://yourcompany.com/logo.png
```

---

## Email Templates

### Template Types

The system supports the following email template types:

| Type | Purpose | Trigger |
|------|---------|---------|
| `WELCOME` | Welcome new users | After email verification |
| `VERIFICATION` | Email address verification | During registration |
| `PASSWORD_RESET` | Password reset request | User requests reset |
| `PASSWORD_CHANGE` | Password change confirmation | After password change |
| `INVITATION` | User invitation | Admin invites new user |
| `APPOINTMENT_CONFIRMATION` | Appointment confirmation | Appointment created |
| `APPOINTMENT_REMINDER` | Appointment reminder | Before appointment |
| `APPOINTMENT_CANCELLATION` | Appointment cancellation | Appointment cancelled |
| `PRESCRIPTION` | Prescription notification | Prescription issued |
| `LAB_RESULTS` | Lab results notification | Results available |
| `GENERAL` | General communication | Manual sending |

### Template Model

Each template includes:

```python
class EmailTemplate(AuditedModel):
    name = models.CharField(max_length=100)           # Template name
    description = models.TextField(blank=True)        # Description
    template_type = models.CharField(max_length=50)   # Type (WELCOME, etc.)
    language = models.CharField(max_length=2)         # Language code (EN, FR)
    subject = models.CharField(max_length=255)        # Email subject
    html_content = models.TextField()                 # HTML body
    text_content = models.TextField()                 # Plain text body
    default_context = models.JSONField(default=dict)  # Default variables
    is_active = models.BooleanField(default=True)     # Active status
```

### Template Variables

Templates support Django template syntax with context variables:

| Variable | Description | Available In |
|----------|-------------|--------------|
| `{{ company_name }}` | Company name | All templates |
| `{{ user_name }}` | User's full name | All templates |
| `{{ user_email }}` | User's email address | WELCOME, VERIFICATION |
| `{{ verification_url }}` | Email verification URL | VERIFICATION |
| `{{ reset_url }}` | Password reset URL | PASSWORD_RESET |
| `{{ invitation_url }}` | Invitation acceptance URL | INVITATION |
| `{{ role_name }}` | Assigned role name | INVITATION |
| `{{ expiration_date }}` | Link expiration date | INVITATION |

### Creating Templates

**Option 1: Initialize default templates via command:**

```bash
python manage.py initialize_email_templates
```

This creates templates for all supported languages (EN, FR) with default content.

**Option 2: Create via Django Admin:**

1. Navigate to Django Admin → Mails → Email Templates
2. Click "Add Email Template"
3. Fill in the required fields
4. Use Django template syntax for dynamic content

**Example template HTML content:**

```html
<h2>Verify Your Email Address</h2>

<p>Hello{% if user_name %} {{ user_name }}{% endif %},</p>

<p>Thank you for registering with {{ company_name }}. To complete your registration,
please verify your email address by clicking the button below:</p>

<p>
    <a href="{{ verification_url }}" style="display: inline-block;
       padding: 10px 20px; background-color: #007bff;
       color: white; text-decoration: none; border-radius: 5px;">
        Verify Email Address
    </a>
</p>

<p>This verification link will expire in 24 hours.</p>

<p>If you did not create an account with {{ company_name }}, please disregard this email.</p>
```

---

## Email Service

### SimpleEmailService

The `SimpleEmailService` class handles all email sending operations:

```python
from mails.services import SimpleEmailService

email_service = SimpleEmailService()
```

### Available Methods

#### Send Welcome Email

Sent after email verification is complete:

```python
email_service.send_welcome_email(
    user=user_instance,
    organization=organization_instance  # Optional
)
```

#### Send Verification Email

Sent during registration to verify email ownership:

```python
email_service.send_verification_email(
    user=user_instance,
    verification_url="https://yourapp.com/verify?token=abc123",
    organization=organization_instance  # Optional
)
```

#### Send Password Reset Email

Sent when user requests password reset:

```python
email_service.send_password_reset_email(
    recipient_email="user@example.com",
    recipient_name="John Doe",
    reset_url="https://yourapp.com/reset?token=abc123",
    organization=organization_instance  # Optional
)

# Or use the legacy method with user object:
email_service.send_password_reset_email_to_user(
    user=user_instance,
    reset_url="https://yourapp.com/reset?token=abc123"
)
```

#### Send Password Change Notification

Sent after successful password change:

```python
email_service.send_password_change_email(
    recipient_email="user@example.com",
    recipient_name="John Doe",
    organization=organization_instance  # Optional
)

# Or use the legacy method with user object:
email_service.send_password_change_notification(user=user_instance)
```

#### Send Invitation Email

Sent when inviting new users:

```python
email_service.send_invitation_email(
    invitation=invitation_instance,
    invitation_url="https://yourapp.com/register?token=abc123"
)
```

### Template Resolution

The email service follows this resolution order:

1. **Database template** - Look for active template matching type and language
2. **Fallback template** - Use hardcoded templates from `notifications/auth/`

```python
def _send_email_from_template(self, template_type, to_email, to_name='',
                               context_data=None, language=None):
    try:
        template = EmailTemplate.objects.get(
            template_type=template_type,
            language=language,
            is_active=True
        )
        rendered = template.render(context_data)
        # Send using database template...
    except EmailTemplate.DoesNotExist:
        # Fall back to hardcoded template...
        return None
```

---

## Multi-Language Support

### Supported Languages

The system supports English (EN) and French (FR) by default:

```python
SUPPORTED_LANGUAGES = [
    ('EN', 'English'),
    ('FR', 'French'),
]
```

### Language Resolution

Email language is determined in this order:

1. **Explicit language parameter** - Passed to the service method
2. **Organization language** - From the organization's settings
3. **User's first organization** - Language from user's first organization
4. **Default language** - From `DEFAULT_ORGANIZATION_LANGUAGE` setting

```python
# Language resolution example
language = DEFAULT_LANGUAGE  # 'FR'
if organization:
    language = organization.language or DEFAULT_LANGUAGE
else:
    user_orgs = user.get_organizations()
    if user_orgs.exists():
        language = user_orgs.first().language or DEFAULT_LANGUAGE
```

### Translation System

Translations are defined in `notifications/translations.py`:

```python
EMAIL_TRANSLATIONS = {
    'EN': {
        'welcome': {
            'subject': 'Welcome to {company_name}',
            'title': 'Welcome to {company_name}',
            'greeting': 'Dear {user_name},',
            'body': 'Thank you for creating an account with us...',
        },
        'verification': {
            'subject': 'Verify Your Email Address - {company_name}',
            'title': 'Verify Your Email Address',
            'greeting': 'Hello{user_name},',
            'body': 'Thank you for registering with {company_name}...',
            'button': 'Verify Email Address',
            'link_text': 'If the button above doesn\'t work...',
            'expiry': 'This verification link will expire in 24 hours.',
            'footer': 'If you did not create an account...',
        },
        # ... more templates
    },
    'FR': {
        'welcome': {
            'subject': 'Bienvenue chez {company_name}',
            'title': 'Bienvenue chez {company_name}',
            'greeting': 'Cher/Chère {user_name},',
            'body': 'Merci d\'avoir créé un compte avec nous...',
        },
        # ... French translations
    },
}
```

### Using Translations

```python
from mails.notifications.translations import format_translation

# Get translated string with variable substitution
subject = format_translation(
    language='EN',
    category='verification',
    key='subject',
    company_name='Your Company'
)
# Result: "Verify Your Email Address - Your Company"
```

---

## Email Logging

### EmailLog Model

All sent emails are logged in the database:

```python
class EmailLog(AuditedModel):
    template = models.ForeignKey(EmailTemplate, null=True)
    recipient_email = models.EmailField()
    recipient_name = models.CharField(max_length=255, blank=True)
    subject = models.CharField(max_length=255)
    html_content = models.TextField()
    text_content = models.TextField()
    context_data = models.JSONField(default=dict)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    sent_at = models.DateTimeField(null=True)
    error_message = models.TextField(blank=True)
    tracking_id = models.UUIDField(default=uuid.uuid4)
```

### Log Status Types

| Status | Description |
|--------|-------------|
| `PENDING` | Email created but not yet sent |
| `SENT` | Email sent successfully |
| `FAILED` | Email sending failed |
| `DELIVERED` | Email confirmed delivered |
| `OPENED` | Email opened by recipient |
| `CLICKED` | Link in email was clicked |
| `BOUNCED` | Email bounced back |
| `SPAM` | Marked as spam |

### Querying Email Logs

```python
from mails.models import EmailLog

# Get all failed emails
failed_emails = EmailLog.objects.filter(status='FAILED')

# Get emails for a specific user
user_emails = EmailLog.objects.filter(recipient_email='user@example.com')

# Get emails sent in the last 24 hours
from django.utils import timezone
from datetime import timedelta

recent_emails = EmailLog.objects.filter(
    sent_at__gte=timezone.now() - timedelta(hours=24)
)
```

---

## Admin Interface

### Email Templates Admin

Access at: `/admin/mails/emailtemplate/`

**Features:**
- View, create, edit, and delete templates
- Filter by template type and active status
- Search by name, description, or subject
- Bulk actions: activate, deactivate, duplicate templates

**Admin Actions:**
- **Activate selected templates** - Enable templates for use
- **Deactivate selected templates** - Disable templates
- **Duplicate selected templates** - Create copies of templates

### Email Logs Admin

Access at: `/admin/mails/emaillog/`

**Features:**
- View email logs (read-only)
- Filter by status, sent date, and template
- Search by recipient email, name, or subject
- Date hierarchy for browsing by sent date
- Link to associated template

**Admin Actions:**
- **Delete selected old logs (30+ days)** - Clean up old entries
- **Delete selected failed logs** - Remove failed email records

**Note:** Email logs are read-only and cannot be created or edited through the admin interface.

---

## Development Mode

### Console Backend

In development, emails are printed to the console instead of being sent:

```bash
# .env
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
APP_SEND_EMAILS_IN_DEV=False
```

### Viewing Emails in Development

When an email is triggered, you'll see output like this in your terminal:

```
INFO - Email not sent (DEV_MODE): To: user@example.com, Subject: Verify Your Email Address
```

The email is logged in the database with status `SENT` even in dev mode for testing purposes.

### Forcing Email Sending in Development

To test actual email delivery in development:

```bash
# .env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
APP_SEND_EMAILS_IN_DEV=True
EMAIL_HOST=smtp.mailtrap.io  # Use a service like Mailtrap
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-mailtrap-user
EMAIL_HOST_PASSWORD=your-mailtrap-password
```

---

## Sending Custom Emails

### Creating a New Email Type

1. **Add template type** in `models.py`:

```python
class EmailTemplate(AuditedModel):
    TEMPLATE_TYPES = [
        # ... existing types
        ('CUSTOM_NOTIFICATION', _('Custom Notification')),
    ]
```

2. **Create translation entries** in `notifications/translations.py`:

```python
EMAIL_TRANSLATIONS = {
    'EN': {
        # ... existing translations
        'custom_notification': {
            'subject': 'Custom Notification - {company_name}',
            'title': 'Custom Notification',
            'greeting': 'Hello {user_name},',
            'body': 'This is a custom notification message.',
        },
    },
    'FR': {
        'custom_notification': {
            'subject': 'Notification personnalisée - {company_name}',
            'title': 'Notification personnalisée',
            'greeting': 'Bonjour {user_name},',
            'body': 'Ceci est un message de notification personnalisé.',
        },
    },
}
```

3. **Create content generator** in `notifications/`:

```python
# notifications/custom/notification.py
from ..common import get_email_layout, TARGET_COMPANY
from ..translations import format_translation, DEFAULT_LANGUAGE

def get_custom_notification_content(user_name, message, language=DEFAULT_LANGUAGE):
    subject = format_translation(
        language, 'custom_notification', 'subject', company_name=TARGET_COMPANY
    )

    html_content = f"""
    <h1>{format_translation(language, 'custom_notification', 'title')}</h1>
    <p>{format_translation(language, 'custom_notification', 'greeting', user_name=user_name)}</p>
    <p>{message}</p>
    """

    text_content = f"""
    {format_translation(language, 'custom_notification', 'title')}

    {format_translation(language, 'custom_notification', 'greeting', user_name=user_name)}

    {message}
    """

    email_content = get_email_layout({
        'html': html_content,
        'text': text_content
    }, language)

    return {
        'subject': subject,
        'html_content': email_content['html'],
        'text_content': email_content['text']
    }
```

4. **Add service method** in `services.py`:

```python
def send_custom_notification(self, user, message, organization=None):
    """Send a custom notification email."""
    user_name = user.get_full_name() or user.email
    language = self._get_language(user, organization)

    context_data = {
        'company_name': settings.TARGET_COMPANY,
        'user_name': user_name,
        'message': message
    }

    email_log = self._send_email_from_template(
        template_type='CUSTOM_NOTIFICATION',
        to_email=user.email,
        to_name=user_name,
        context_data=context_data,
        language=language
    )

    if email_log:
        return email_log

    # Fall back to hardcoded template
    from .notifications.custom.notification import get_custom_notification_content
    email_content = get_custom_notification_content(
        user_name=user_name,
        message=message,
        language=language
    )

    return self._create_and_send_email(
        to_email=user.email,
        subject=email_content['subject'],
        html_content=email_content['html_content'],
        text_content=email_content['text_content'],
        to_name=user_name
    )
```

5. **Run migrations** and initialize templates:

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py initialize_email_templates
```

---

## Best Practices

### Email Design

1. **Use both HTML and plain text** - Always provide both versions for accessibility
2. **Keep emails concise** - Focus on essential information
3. **Include clear CTAs** - Make action buttons prominent and obvious
4. **Test across email clients** - Check rendering in Gmail, Outlook, Apple Mail, etc.
5. **Use inline CSS** - Email clients strip external stylesheets

### Security

1. **Never include sensitive data** - Don't put passwords or tokens in email body text
2. **Use secure token links** - Include expiring, single-use tokens in URLs
3. **Validate email addresses** - Ensure valid email format before sending
4. **Log but don't expose** - Log sends but mask sensitive context data
5. **Use HTTPS links** - All links in emails should use HTTPS

### Performance

1. **Send asynchronously** - Use Celery tasks for email sending
2. **Batch processing** - Group multiple emails when possible
3. **Monitor delivery rates** - Track bounces and adjust
4. **Clean up logs** - Remove old email logs regularly

### Maintenance

1. **Review templates regularly** - Keep content fresh and accurate
2. **Test after updates** - Verify emails render correctly after template changes
3. **Monitor error logs** - Check for failed sends regularly
4. **Keep translations in sync** - Update all languages when changing content

---

## Troubleshooting

### Common Issues

**Emails not being sent:**
- Check `EMAIL_BACKEND` setting
- Verify `APP_SEND_EMAILS_IN_DEV` is `True` if in development
- Check SMTP credentials are correct
- Look for error messages in email logs

**Template not found:**
- Run `python manage.py initialize_email_templates`
- Verify template exists in database with correct language
- Check `is_active` is `True` for the template

**Wrong language in emails:**
- Check `DEFAULT_ORGANIZATION_LANGUAGE` setting
- Verify organization has correct language set
- Check user's organization assignment

**Variables not rendering:**
- Ensure context data includes all required variables
- Check variable names match template placeholders exactly
- Verify Django template syntax is correct

**SMTP connection errors:**
- Verify `EMAIL_HOST` and `EMAIL_PORT` are correct
- Check if SSL/TLS settings match your SMTP provider
- Ensure firewall allows outbound connection on SMTP port

### Debug Commands

```python
# Check if templates exist
from mails.models import EmailTemplate
print(EmailTemplate.objects.values_list('template_type', 'language', 'is_active'))

# Check recent email logs
from mails.models import EmailLog
logs = EmailLog.objects.order_by('-created_at')[:10]
for log in logs:
    print(f"{log.recipient_email} - {log.status} - {log.error_message}")

# Test email service
from mails.services import SimpleEmailService
service = SimpleEmailService()
# Check configuration
from django.conf import settings
print(f"Email Backend: {settings.EMAIL_BACKEND}")
print(f"Email Host: {settings.EMAIL_HOST}")
print(f"Dev Mode: {settings.DEV_MODE}")
print(f"Send in Dev: {settings.SEND_EMAILS_IN_DEV}")
```

### Log Locations

- **Application logs** - Check Django logs for email-related messages
- **Email logs database** - Query `EmailLog` model for status and errors
- **Console output** - In development mode, emails print to console

---

## Related Documentation

- [Authentication](./authentication.md) - JWT authentication and email verification
- [User Management](./user-management.md) - User registration and invitations
- [Multi-Tenancy](./multi-tenancy.md) - Organizations and language settings
- [Notifications](./notifications.md) - In-app notification system
- [Background Jobs](./background-jobs.md) - Celery tasks for async email sending
- [Configuration Guide](../configuration/environment-variables.md) - Complete environment variable reference
