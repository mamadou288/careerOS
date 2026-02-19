from django.core.management.base import BaseCommand
from django.utils import timezone
from mails.models import EmailTemplate
from mails.notifications.translations import EMAIL_TRANSLATIONS, format_translation
from django.conf import settings

TARGET_COMPANY = getattr(settings, 'TARGET_COMPANY', 'Your Company')
SUPPORTED_LANGUAGE_CODES = getattr(
    settings, 'SUPPORTED_LANGUAGE_CODES', ['EN', 'FR'])

# Default theme values for email templates
DEFAULT_THEME_VALUES = {
    'brand_primary_color': '#3b82f6',
    'brand_secondary_color': '#10b981',
    'brand_accent_color': '#3b82f6',
    'brand_font_family': 'Inter, Arial, sans-serif',
    'brand_background_color': '#ffffff',
    'brand_text_color': '#333333',
}


class Command(BaseCommand):
    help = 'Initialize default email templates for all supported languages'

    def _create_template_for_language(self, template_type, language, name, description, translations_key, default_context):
        """Helper method to create a template for a specific language."""
        trans = EMAIL_TRANSLATIONS.get(language, {})
        template_trans = trans.get(translations_key, {})

        subject = format_translation(
            language, translations_key, 'subject', company_name='{{ company_name }}')
        title = format_translation(
            language, translations_key, 'title', company_name='{{ company_name }}')

        # Handle greeting - some templates have optional user_name
        greeting_template = template_trans.get('greeting', '')
        if '{user_name}' in greeting_template:
            if translations_key in ['verification', 'invitation']:
                # These use optional user_name
                greeting = greeting_template.replace(
                    '{user_name}', '{% if user_name %} {{ user_name }}{% endif %}')
            else:
                greeting = greeting_template.replace(
                    '{user_name}', '{{ user_name }}')
        else:
            greeting = greeting_template

        # Determine heading level (verification uses h2, others use h1)
        heading_tag = '<h2>' if translations_key == 'verification' else '<h1>'
        heading_close = '</h2>' if translations_key == 'verification' else '</h1>'

        # Build HTML content
        html_parts = [f'{heading_tag}{title}{heading_close}',
                      f'<p>{greeting}</p>']

        # Add body content
        if 'body' in template_trans:
            body = template_trans['body'].replace(
                '{company_name}', '{{ company_name }}').replace('{user_email}', '{{ user_email }}')
            if '{role_name}' in body:
                body = body.replace(
                    '{role_name}', '<strong>{{ role_name }}</strong>')
            html_parts.append(f'<p>{body}</p>')
        if 'body_2' in template_trans:
            html_parts.append(f'<p>{template_trans["body_2"]}</p>')
        if 'body_3' in template_trans:
            html_parts.append(f'<p>{template_trans["body_3"]}</p>')

        # Add button if exists - use brand_primary_color for theming
        if 'button' in template_trans:
            button_text = template_trans['button']
            # Use theme variable for button background color with fallback
            button_style = 'display: inline-block; padding: 10px 20px; background-color: {{ brand_primary_color|default:"#3b82f6" }}; color: white !important; text-decoration: none; border-radius: 5px; margin: 20px 0;'
            if translations_key == 'verification':
                html_parts.append(
                    f'<p><a href="{{{{ verification_url }}}}" style="{button_style}">{button_text}</a></p>')
            elif translations_key == 'password_reset':
                html_parts.append(
                    f'<p><a href="{{{{ reset_url }}}}" style="{button_style}">{button_text}</a></p>')
            elif translations_key == 'invitation':
                html_parts.append(
                    f'<p><a href="{{{{ invitation_url }}}}" style="{button_style}">{button_text}</a></p>')

        # Add link text if exists
        if 'link_text' in template_trans:
            html_parts.append(f'<p>{template_trans["link_text"]}</p>')
            if translations_key == 'verification':
                html_parts.append(
                    '<p style="word-break: break-all">{{ verification_url }}</p>')
            elif translations_key == 'password_reset':
                html_parts.append(
                    '<p style="word-break: break-all;">{{ reset_url }}</p>')

        # Add expiry if exists
        if 'expiry' in template_trans:
            expiry_text = template_trans['expiry']
            if translations_key == 'invitation':
                expiry_text = expiry_text.replace(
                    '{expiration_date}', '{{ expiration_date }}')
            html_parts.append(
                f'<p><strong>{expiry_text}</strong></p>' if translations_key == 'password_reset' else f'<p>{expiry_text}</p>')

        # Add footer if exists
        if 'footer' in template_trans:
            footer = template_trans['footer'].replace(
                '{company_name}', '{{ company_name }}')
            html_parts.append(f'<p>{footer}</p>')

        # Add security recommendations for password_change
        if translations_key == 'password_change' and 'security_1' in template_trans:
            body_3_text = template_trans.get(
                'body_3', 'For your security, we recommend:')
            html_parts.append(f'<p>{body_3_text}</p>')
            html_parts.append('<ul>')
            html_parts.append(f'<li>{template_trans["security_1"]}</li>')
            html_parts.append(f'<li>{template_trans["security_2"]}</li>')
            html_parts.append(f'<li>{template_trans["security_3"]}</li>')
            html_parts.append('</ul>')

        html_body = '\n                    '.join(html_parts)

        # Wrap HTML content with branded email layout using theme variables
        # The theme variables (brand_logo_url, brand_primary_color, etc.) are injected
        # by the email service's _inject_theme_context() method
        html_content = '''<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin: 0; padding: 0; font-family: {{ brand_font_family|default:"Inter, Arial, sans-serif" }}; background-color: {{ brand_background_color|default:"#ffffff" }}; color: {{ brand_text_color|default:"#333333" }}; line-height: 1.6;">
    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
        {% if brand_logo_url %}
        <div style="text-align: center; margin-bottom: 30px; padding-bottom: 20px; border-bottom: 2px solid {{ brand_primary_color|default:"#3b82f6" }};">
            <img src="{{ brand_logo_url }}" alt="{{ company_name }}" style="max-height: 60px; max-width: 200px;">
        </div>
        {% endif %}
        <div style="padding: 20px 0;">
            ''' + html_body + '''
        </div>
        <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee; font-size: 12px; color: #888;">
            <p>&copy; {{ company_name }}</p>
        </div>
    </div>
</body>
</html>'''

        # Build text content
        # Handle greeting for text version
        text_greeting = greeting.replace(
            '{% if user_name %} {{ user_name }}{% endif %}', '{% if user_name %} {{ user_name }}{% endif %}')
        text_parts = [f'{title} - {{ company_name }}' if translations_key ==
                      'password_reset' else title, '', text_greeting, '']
        if 'body' in template_trans:
            body = template_trans['body'].replace(
                '{company_name}', '{{ company_name }}').replace('{user_email}', '{{ user_email }}')
            if '{role_name}' in body:
                body = body.replace('{role_name}', '{{ role_name }}')
            text_parts.append(body)
            text_parts.append('')
        if 'body_2' in template_trans:
            text_parts.append(template_trans['body_2'])
            text_parts.append('')
        if 'body_3' in template_trans and translations_key != 'password_change':
            text_parts.append(template_trans['body_3'])

        # Add URL
        if translations_key == 'verification':
            text_parts.append('{{ verification_url }}')
        elif translations_key == 'password_reset':
            text_parts.append('{{ reset_url }}')
        elif translations_key == 'invitation':
            text_parts.append('{{ invitation_url }}')

        # Add expiry
        if 'expiry' in template_trans:
            expiry_text = template_trans['expiry']
            if translations_key == 'invitation':
                expiry_text = expiry_text.replace(
                    '{expiration_date}', '{{ expiration_date }}')
            text_parts.append('')
            text_parts.append(expiry_text)

        # Add footer
        if 'footer' in template_trans:
            footer = template_trans['footer'].replace(
                '{company_name}', '{{ company_name }}')
            text_parts.append('')
            text_parts.append(footer)

        # Add security recommendations for password_change
        if translations_key == 'password_change' and 'security_1' in template_trans:
            if 'body_3' in template_trans:
                text_parts.append('')
                text_parts.append(template_trans['body_3'])
            text_parts.append('')
            text_parts.append(f'- {template_trans["security_1"]}')
            text_parts.append(f'- {template_trans["security_2"]}')
            text_parts.append(f'- {template_trans["security_3"]}')

        text_content = '\n'.join(text_parts)

        template, created = EmailTemplate.objects.update_or_create(
            template_type=template_type,
            language=language,
            defaults={
                'name': f'{name} ({language})',
                'description': description,
                'subject': subject,
                'html_content': html_content,
                'text_content': text_content,
                'default_context': default_context,
                'is_active': True
            }
        )

        return template, created

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS(
            'Starting email templates initialization...'))

        # Create welcome email templates for all supported languages
        for lang in SUPPORTED_LANGUAGE_CODES:
            template, created = self._create_template_for_language(
                template_type='WELCOME',
                language=lang,
                name='Welcome Email',
                description='Email sent to new users after their email is verified. Supports theme variables: brand_logo_url, brand_primary_color, brand_secondary_color, brand_accent_color, brand_font_family, brand_background_color, brand_text_color',
                translations_key='welcome',
                default_context={
                    'company_name': TARGET_COMPANY,
                    'user_name': 'User',
                    'user_email': 'user@example.com',
                    # Theme variables (will be overridden by _inject_theme_context)
                    **DEFAULT_THEME_VALUES
                }
            )
            self.stdout.write(self.style.SUCCESS(
                f'{"Created" if created else "Updated"} welcome email template ({lang})'))

        # Create verification email templates for all supported languages
        for lang in SUPPORTED_LANGUAGE_CODES:
            template, created = self._create_template_for_language(
                template_type='VERIFICATION',
                language=lang,
                name='Email Verification',
                description='Email sent to new users to verify their email address. Supports theme variables: brand_logo_url, brand_primary_color, brand_secondary_color, brand_accent_color, brand_font_family, brand_background_color, brand_text_color',
                translations_key='verification',
                default_context={
                    'company_name': TARGET_COMPANY,
                    'user_name': 'User',
                    'user_email': 'user@example.com',
                    'verification_url': 'https://example.com/verify',
                    # Theme variables (will be overridden by _inject_theme_context)
                    **DEFAULT_THEME_VALUES
                }
            )
            self.stdout.write(self.style.SUCCESS(
                f'{"Created" if created else "Updated"} verification email template ({lang})'))

        # Create password reset email templates for all supported languages
        for lang in SUPPORTED_LANGUAGE_CODES:
            template, created = self._create_template_for_language(
                template_type='PASSWORD_RESET',
                language=lang,
                name='Password Reset Email',
                description='Email sent to users who request a password reset. Supports theme variables: brand_logo_url, brand_primary_color, brand_secondary_color, brand_accent_color, brand_font_family, brand_background_color, brand_text_color',
                translations_key='password_reset',
                default_context={
                    'company_name': TARGET_COMPANY,
                    'user_name': 'User',
                    'reset_url': 'https://example.com/reset-password',
                    # Theme variables (will be overridden by _inject_theme_context)
                    **DEFAULT_THEME_VALUES
                }
            )
            self.stdout.write(self.style.SUCCESS(
                f'{"Created" if created else "Updated"} password reset email template ({lang})'))

        # Create password change email templates for all supported languages
        for lang in SUPPORTED_LANGUAGE_CODES:
            template, created = self._create_template_for_language(
                template_type='PASSWORD_CHANGE',
                language=lang,
                name='Password Change Confirmation',
                description='Email sent to users after they change their password. Supports theme variables: brand_logo_url, brand_primary_color, brand_secondary_color, brand_accent_color, brand_font_family, brand_background_color, brand_text_color',
                translations_key='password_change',
                default_context={
                    'company_name': TARGET_COMPANY,
                    'user_name': 'User',
                    # Theme variables (will be overridden by _inject_theme_context)
                    **DEFAULT_THEME_VALUES
                }
            )
            self.stdout.write(self.style.SUCCESS(
                f'{"Created" if created else "Updated"} password change email template ({lang})'))

        # Create invitation email templates for all supported languages
        for lang in SUPPORTED_LANGUAGE_CODES:
            template, created = self._create_template_for_language(
                template_type='INVITATION',
                language=lang,
                name='Invitation Email',
                description='Email sent to invite new users to join the platform. Supports theme variables: brand_logo_url, brand_primary_color, brand_secondary_color, brand_accent_color, brand_font_family, brand_background_color, brand_text_color',
                translations_key='invitation',
                default_context={
                    'company_name': TARGET_COMPANY,
                    'user_name': '',
                    'role_name': 'User',
                    'invitation_url': 'https://example.com/register',
                    'expiration_date': '2023-12-31',
                    # Theme variables (will be overridden by _inject_theme_context)
                    **DEFAULT_THEME_VALUES
                }
            )
            self.stdout.write(self.style.SUCCESS(
                f'{"Created" if created else "Updated"} invitation email template ({lang})'))

        self.stdout.write(self.style.SUCCESS(
            'Email templates initialization completed successfully!'))
