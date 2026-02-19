import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from django.conf import settings
from django.utils import timezone
import logging

from .models import EmailLog, EmailTemplate
from .notifications.auth import (
    get_welcome_email_content,
    get_password_reset_email_content,
    get_password_change_email_content,
    get_invitation_email_content,
    get_verification_email_content
)
from organizations.models import Theme

logger = logging.getLogger(__name__)

DEFAULT_LANGUAGE = getattr(settings, 'DEFAULT_ORGANIZATION_LANGUAGE', 'FR')


class SimpleEmailService:
    def __init__(self):
        pass

    def _inject_theme_context(self, context_data, organization):
        """
        Inject organization theme variables into email context data.

        Args:
            context_data: The existing context dictionary to augment
            organization: The organization to get theme from (can be None)

        Returns:
            dict: Updated context_data with theme variables
        """
        context_data = context_data or {}

        # Try to get organization theme if available
        theme = None
        if organization:
            theme = getattr(organization, 'theme', None)

        if theme and theme.is_active:
            # Inject theme data from organization's active theme
            context_data['brand_logo_url'] = theme.get_logo_url()
            context_data['brand_primary_color'] = theme.primary_color
            context_data['brand_secondary_color'] = theme.secondary_color
            context_data['brand_accent_color'] = theme.accent_color or theme.primary_color
            context_data['brand_font_family'] = theme.font_family
            context_data['brand_background_color'] = theme.background_color or '#ffffff'
            context_data['brand_text_color'] = theme.text_color or '#333333'
        else:
            # Fallback to default theme values
            defaults = Theme.get_default_theme_values()
            context_data['brand_logo_url'] = None
            context_data['brand_primary_color'] = defaults['primary_color']
            context_data['brand_secondary_color'] = defaults['secondary_color']
            context_data['brand_accent_color'] = defaults['primary_color']
            context_data['brand_font_family'] = defaults['font_family']
            context_data['brand_background_color'] = '#ffffff'
            context_data['brand_text_color'] = '#333333'

        return context_data

    def _create_and_send_email(self, to_email, subject, html_content, text_content, to_name='', template=None, context_data=None):
        """Helper method to create and send an email."""
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = settings.DEFAULT_FROM_EMAIL
        msg['To'] = to_email
        msg.attach(MIMEText(text_content, 'plain'))
        msg.attach(MIMEText(html_content, 'html'))

        # Log the email
        log = EmailLog.objects.create(
            recipient_email=to_email,
            recipient_name=to_name,
            subject=subject,
            html_content=html_content,
            text_content=text_content,
            template=template,
            context_data=context_data or {}
        )

        # Check if we should send emails in development
        if settings.DEV_MODE and not settings.SEND_EMAILS_IN_DEV:
            logger.info(
                f"Email not sent (DEV_MODE): To: {to_email}, Subject: {subject}")
            log.status = 'SENT'  # Mark as sent in dev mode
            log.sent_at = timezone.now()
            log.save()
            return log

        try:
            # Send email
            with smtplib.SMTP_SSL(settings.EMAIL_HOST, settings.EMAIL_PORT) as server:
                server.login(settings.EMAIL_HOST_USER,
                             settings.EMAIL_HOST_PASSWORD)
                server.send_message(msg)

            log.status = 'SENT'
            log.sent_at = timezone.now()
            log.save()
            return log
        except Exception as e:
            log.status = 'FAILED'
            log.error_message = str(e)
            log.save()
            logger.error(f"Failed to send email: {str(e)}")
            raise

    def _send_email_from_template(self, template_type, to_email, to_name='', context_data=None, language=None, organization=None):
        """
        Send an email using a template from the database.

        Args:
            template_type: The type of email template to use
            to_email: Recipient email address
            to_name: Recipient name (optional)
            context_data: Template context variables (optional)
            language: Language code for template selection (optional)
            organization: Organization for theme branding (optional)

        Returns:
            EmailLog on success, None if template not found
        """
        try:
            language = language or DEFAULT_LANGUAGE
            template = EmailTemplate.objects.get(
                template_type=template_type,
                language=language,
                is_active=True)

            # Inject theme context from organization
            context_data = self._inject_theme_context(context_data, organization)

            rendered = template.render(context_data)

            return self._create_and_send_email(
                to_email=to_email,
                subject=rendered['subject'],
                html_content=rendered['html_content'],
                text_content=rendered['text_content'],
                to_name=to_name,
                template=template,
                context_data=context_data
            )
        except EmailTemplate.DoesNotExist:
            logger.warning(
                f"Email template '{template_type}' for language '{language}' not found, falling back to hardcoded template")
            return None

    def send_welcome_email(self, user, organization=None):
        """Send welcome email to new user after email verification."""
        user_name = user.get_full_name() or user.email

        # Get language from organization or user's first organization
        language = DEFAULT_LANGUAGE
        if organization:
            language = organization.language or DEFAULT_LANGUAGE
        else:
            # Try to get user's first organization
            user_orgs = user.get_organizations()
            if user_orgs.exists():
                language = user_orgs.first().language or DEFAULT_LANGUAGE

        # Debug logging
        logger.info(
            f"Sending welcome email to {user.email} in language {language}")

        # Try to use database template first
        context_data = {
            'company_name': settings.TARGET_COMPANY,
            'user_name': user_name,
            'user_email': user.email,
        }

        # Debug logging
        logger.info(f"Welcome email context data: {context_data}")

        email_log = self._send_email_from_template(
            template_type='WELCOME',
            to_email=user.email,
            to_name=user_name,
            context_data=context_data,
            language=language,
            organization=organization
        )

        if email_log:
            logger.info(
                f"Welcome email sent using template, log ID: {email_log.id}")
            return email_log

        # Fall back to hardcoded template
        logger.info("Falling back to hardcoded welcome email template")
        email_content = get_welcome_email_content(
            user_name=user_name,
            user_email=user.email,
            language=language
        )

        return self._create_and_send_email(
            to_email=user.email,
            subject=email_content['subject'],
            html_content=email_content['html_content'],
            text_content=email_content['text_content'],
            to_name=user_name
        )

    def send_verification_email(self, user, verification_url, organization=None):
        """Send email verification link to new user."""
        user_name = user.get_full_name() or user.email

        # Get language from organization or user's first organization
        language = DEFAULT_LANGUAGE
        if organization:
            language = organization.language or DEFAULT_LANGUAGE
        else:
            # Try to get user's first organization
            user_orgs = user.get_organizations()
            if user_orgs.exists():
                language = user_orgs.first().language or DEFAULT_LANGUAGE

        # Debug logging
        logger.info(
            f"Sending verification email to {user.email} with URL: {verification_url} in language {language}")

        # Try to use database template first
        context_data = {
            'company_name': settings.TARGET_COMPANY,
            'user_name': user_name,
            'user_email': user.email,
            'verification_url': verification_url
        }

        # Debug logging
        logger.info(f"Verification email context data: {context_data}")

        email_log = self._send_email_from_template(
            template_type='VERIFICATION',
            to_email=user.email,
            to_name=user_name,
            context_data=context_data,
            language=language,
            organization=organization
        )

        if email_log:
            logger.info(
                f"Verification email sent using template, log ID: {email_log.id}")
            return email_log

        # Fall back to hardcoded template
        logger.info("Falling back to hardcoded verification email template")
        email_content = get_verification_email_content(
            user_name=user_name,
            user_email=user.email,
            verification_url=verification_url,
            language=language
        )

        return self._create_and_send_email(
            to_email=user.email,
            subject=email_content['subject'],
            html_content=email_content['html_content'],
            text_content=email_content['text_content'],
            to_name=user_name
        )

    def send_password_reset_email(self, recipient_email, recipient_name, reset_url, organization=None):
        """Send password reset email."""
        # Get language from organization or try to get from user
        language = DEFAULT_LANGUAGE
        if organization:
            language = organization.language or DEFAULT_LANGUAGE
        else:
            # Try to get user's first organization
            try:
                from app_users.models import AppUser
                user = AppUser.objects.get(email=recipient_email)
                user_orgs = user.get_organizations()
                if user_orgs.exists():
                    language = user_orgs.first().language or DEFAULT_LANGUAGE
            except AppUser.DoesNotExist:
                pass

        # Try to use database template first
        context_data = {
            'company_name': settings.TARGET_COMPANY,
            'user_name': recipient_name,
            'reset_url': reset_url
        }

        email_log = self._send_email_from_template(
            template_type='PASSWORD_RESET',
            to_email=recipient_email,
            to_name=recipient_name,
            context_data=context_data,
            language=language,
            organization=organization
        )

        if email_log:
            return email_log

        # Fall back to hardcoded template
        email_content = get_password_reset_email_content(
            user_name=recipient_name,
            reset_url=reset_url,
            language=language
        )

        return self._create_and_send_email(
            to_email=recipient_email,
            subject=email_content['subject'],
            html_content=email_content['html_content'],
            text_content=email_content['text_content'],
            to_name=recipient_name
        )

    def send_password_change_email(self, recipient_email, recipient_name, organization=None):
        """Send password change notification email."""
        # Get language from organization or try to get from user
        language = DEFAULT_LANGUAGE
        if organization:
            language = organization.language or DEFAULT_LANGUAGE
        else:
            # Try to get user's first organization
            try:
                from app_users.models import AppUser
                user = AppUser.objects.get(email=recipient_email)
                user_orgs = user.get_organizations()
                if user_orgs.exists():
                    language = user_orgs.first().language or DEFAULT_LANGUAGE
            except AppUser.DoesNotExist:
                pass

        # Try to use database template first
        context_data = {
            'company_name': settings.TARGET_COMPANY,
            'user_name': recipient_name
        }

        email_log = self._send_email_from_template(
            template_type='PASSWORD_CHANGE',
            to_email=recipient_email,
            to_name=recipient_name,
            context_data=context_data,
            language=language,
            organization=organization
        )

        if email_log:
            return email_log

        # Fall back to hardcoded template
        email_content = get_password_change_email_content(
            user_name=recipient_name,
            language=language
        )

        return self._create_and_send_email(
            to_email=recipient_email,
            subject=email_content['subject'],
            html_content=email_content['html_content'],
            text_content=email_content['text_content'],
            to_name=recipient_name
        )

    # Keep the old method names for backward compatibility
    def send_password_reset_email_to_user(self, user, reset_url):
        """Send password reset email (legacy method)."""
        user_name = user.get_full_name() or user.email
        return self.send_password_reset_email(user.email, user_name, reset_url)

    def send_password_change_notification(self, user):
        """Send password change notification email (legacy method)."""
        user_name = user.get_full_name() or user.email
        return self.send_password_change_email(user.email, user_name)

    def send_invitation_email(self, invitation, invitation_url):
        """Send invitation email."""
        # Get organization and language from invitation
        organization = None
        language = DEFAULT_LANGUAGE
        if hasattr(invitation, 'organization') and invitation.organization:
            organization = invitation.organization
            language = organization.language or DEFAULT_LANGUAGE

        # Try to use database template first
        context_data = {
            'company_name': settings.TARGET_COMPANY,
            'user_name': '',
            'role_name': invitation.role.name,
            'invitation_url': invitation_url,
            'expiration_date': invitation.expires_at.strftime('%B %d, %Y')
        }

        email_log = self._send_email_from_template(
            template_type='INVITATION',
            to_email=invitation.email,
            context_data=context_data,
            language=language,
            organization=organization
        )

        if email_log:
            return email_log

        # Fall back to hardcoded template
        email_content = get_invitation_email_content(
            invitation=invitation,
            user_name="",
            invitation_url=invitation_url,
            language=language
        )

        return self._create_and_send_email(
            to_email=invitation.email,
            subject=email_content['subject'],
            html_content=email_content['html_content'],
            text_content=email_content['text_content']
        )
