import uuid
import logging
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.template import Template, Context
from django.conf import settings
from core.models import AuditedModel

logger = logging.getLogger(__name__)


class EmailTemplate(AuditedModel):
    """
    Model for storing email templates with support for dynamic content.
    """
    TEMPLATE_TYPES = [
        ('WELCOME', _('Welcome Email')),
        ('VERIFICATION', _('Email Verification')),
        ('PASSWORD_RESET', _('Password Reset')),
        ('PASSWORD_CHANGE', _('Password Change')),
        ('INVITATION', _('Invitation Email')),
        ('APPOINTMENT_CONFIRMATION', _('Appointment Confirmation')),
        ('APPOINTMENT_REMINDER', _('Appointment Reminder')),
        ('APPOINTMENT_CANCELLATION', _('Appointment Cancellation')),
        ('PRESCRIPTION', _('Prescription')),
        ('LAB_RESULTS', _('Lab Results')),
        ('GENERAL', _('General Communication')),
    ]

    LANGUAGE_CHOICES = getattr(settings, 'SUPPORTED_LANGUAGES', [
        ('EN', 'English'),
        ('FR', 'French'),
    ])

    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    template_type = models.CharField(max_length=50, choices=TEMPLATE_TYPES)
    language = models.CharField(
        max_length=2,
        choices=LANGUAGE_CHOICES,
        default=getattr(settings, 'DEFAULT_ORGANIZATION_LANGUAGE', 'FR'),
        help_text=_('Language for this email template')
    )
    subject = models.CharField(max_length=255)
    html_content = models.TextField(help_text=_('HTML content of the email'))
    text_content = models.TextField(
        help_text=_('Plain text content of the email'))
    default_context = models.JSONField(
        default=dict,
        blank=True,
        help_text=_('Default context variables for the template')
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'email_templates'
        ordering = ['name', 'language']
        indexes = [
            models.Index(fields=['template_type']),
            models.Index(fields=['template_type', 'language']),
        ]
        unique_together = [('template_type', 'language')]

    def __str__(self):
        return f"{self.name} ({self.get_template_type_display()}) - {self.language}"

    def render(self, context_data=None):
        """
        Render the template with the given context data.
        """
        try:
            # Start with default context
            context = {}

            # Update with template's default context
            if self.default_context:
                context.update(self.default_context)

            # Update with provided context data
            if context_data:
                context.update(context_data)

            # Log the context data for debugging
            logger.info(
                f"Rendering template {self.template_type} with context: {context}")

            # Create Django template context
            ctx = Context(context)

            # Create templates
            subject_template = Template(self.subject)
            html_template = Template(self.html_content)
            text_template = Template(self.text_content)

            # Render all parts
            rendered = {
                'subject': subject_template.render(ctx),
                'html_content': html_template.render(ctx),
                'text_content': text_template.render(ctx)
            }

            # Log the rendered output for debugging
            logger.info(
                f"Template {self.template_type} rendered subject: {rendered['subject']}")
            logger.info(
                f"Template {self.template_type} rendered HTML sample: {rendered['html_content'][:100]}")

            # Check if verification_url is in context and in rendered HTML
            if 'verification_url' in context:
                logger.info(
                    f"Verification URL in context: {context['verification_url']}")
                if context['verification_url'] in rendered['html_content']:
                    logger.info("Verification URL found in rendered HTML")
                else:
                    logger.warning(
                        "Verification URL NOT found in rendered HTML")

            return rendered
        except Exception as e:
            logger.error(f"Error rendering template: {str(e)}")
            raise


class EmailLog(AuditedModel):
    """
    Model for logging all sent emails.
    """
    STATUS_CHOICES = [
        ('PENDING', _('Pending')),
        ('SENT', _('Sent')),
        ('FAILED', _('Failed')),
        ('DELIVERED', _('Delivered')),
        ('OPENED', _('Opened')),
        ('CLICKED', _('Clicked')),
        ('BOUNCED', _('Bounced')),
        ('SPAM', _('Marked as Spam')),
    ]

    template = models.ForeignKey(
        EmailTemplate,
        on_delete=models.PROTECT,
        null=True,
        related_name='email_logs'
    )
    recipient_email = models.EmailField()
    recipient_name = models.CharField(max_length=255, blank=True)
    subject = models.CharField(max_length=255)
    html_content = models.TextField()
    text_content = models.TextField()
    context_data = models.JSONField(default=dict, blank=True)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='PENDING')
    sent_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    tracking_id = models.UUIDField(default=uuid.uuid4, editable=False)

    class Meta:
        db_table = 'email_logs'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['recipient_email']),
            models.Index(fields=['sent_at']),
            models.Index(fields=['tracking_id']),
        ]

    def __str__(self):
        return f"Email to {self.recipient_email} ({self.status})"
