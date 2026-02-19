"""
Tests for email template theme variable support.

These tests verify that email templates can use the following theme variables:
- brand_logo_url
- brand_primary_color
- brand_secondary_color
- brand_accent_color
- brand_font_family
- brand_background_color
- brand_text_color
"""
from django.template import Template, Context
from django.test import TestCase
from unittest.mock import MagicMock


class EmailTemplateThemeVariablesTest(TestCase):
    """Test that email templates correctly render theme variables."""

    def setUp(self):
        """Set up test template similar to what initialize_email_templates.py generates."""
        self.html_template_str = '''<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
</head>
<body style="font-family: {{ brand_font_family|default:"Inter, Arial, sans-serif" }}; background-color: {{ brand_background_color|default:"#ffffff" }}; color: {{ brand_text_color|default:"#333333" }};">
    {% if brand_logo_url %}
    <div style="text-align: center; border-bottom: 2px solid {{ brand_primary_color|default:"#3b82f6" }};">
        <img src="{{ brand_logo_url }}" alt="Logo">
    </div>
    {% endif %}
    <p>Hello {{ user_name }}!</p>
    <a href="{{ verification_url }}" style="background-color: {{ brand_primary_color|default:"#3b82f6" }};">Click here</a>
</body>
</html>'''

    def test_template_renders_with_theme_data(self):
        """Test that template renders correctly when theme data is provided."""
        context_with_theme = {
            'brand_logo_url': 'https://example.com/logo.png',
            'brand_primary_color': '#ff0000',
            'brand_secondary_color': '#00ff00',
            'brand_accent_color': '#0000ff',
            'brand_font_family': 'Roboto, sans-serif',
            'brand_background_color': '#f5f5f5',
            'brand_text_color': '#222222',
            'user_name': 'John Doe',
            'verification_url': 'https://example.com/verify/123'
        }

        template = Template(self.html_template_str)
        rendered = template.render(Context(context_with_theme))

        # Verify theme variables are rendered
        self.assertIn('https://example.com/logo.png', rendered)
        self.assertIn('#ff0000', rendered)
        self.assertIn('Roboto, sans-serif', rendered)
        self.assertIn('#f5f5f5', rendered)
        self.assertIn('#222222', rendered)
        self.assertIn('John Doe', rendered)

    def test_template_uses_defaults_without_theme_data(self):
        """Test that template uses default values when theme data is not provided."""
        context_no_theme = {
            'user_name': 'Jane Doe',
            'verification_url': 'https://example.com/verify/456'
        }

        template = Template(self.html_template_str)
        rendered = template.render(Context(context_no_theme))

        # Verify default values are used
        self.assertIn('Inter, Arial, sans-serif', rendered)
        self.assertIn('#3b82f6', rendered)
        self.assertIn('#ffffff', rendered)
        self.assertIn('#333333', rendered)
        # Logo should not be present when brand_logo_url is not provided
        self.assertNotIn('img src=', rendered)

    def test_logo_section_conditionally_rendered(self):
        """Test that logo section only renders when brand_logo_url is provided."""
        # Without logo
        context_no_logo = {'user_name': 'Test'}
        template = Template(self.html_template_str)
        rendered_no_logo = template.render(Context(context_no_logo))
        self.assertNotIn('<img src=', rendered_no_logo)

        # With logo
        context_with_logo = {
            'user_name': 'Test',
            'brand_logo_url': 'https://example.com/logo.png'
        }
        rendered_with_logo = template.render(Context(context_with_logo))
        self.assertIn('<img src="https://example.com/logo.png"', rendered_with_logo)

    def test_button_uses_primary_color(self):
        """Test that button uses brand_primary_color for styling."""
        context = {
            'user_name': 'Test',
            'verification_url': 'https://example.com/verify',
            'brand_primary_color': '#custom123'
        }

        template = Template(self.html_template_str)
        rendered = template.render(Context(context))

        self.assertIn('background-color: #custom123', rendered)


class EmailServiceThemeInjectionTest(TestCase):
    """Test that email service correctly injects theme context."""

    def test_inject_theme_context_with_active_theme(self):
        """Test theme context injection when organization has active theme."""
        from mails.services import SimpleEmailService

        service = SimpleEmailService()

        # Mock organization with active theme
        mock_theme = MagicMock()
        mock_theme.is_active = True
        mock_theme.get_logo_url.return_value = 'https://example.com/logo.png'
        mock_theme.primary_color = '#ff0000'
        mock_theme.secondary_color = '#00ff00'
        mock_theme.accent_color = '#0000ff'
        mock_theme.font_family = 'Roboto'
        mock_theme.background_color = '#ffffff'
        mock_theme.text_color = '#333333'

        mock_org = MagicMock()
        mock_org.theme = mock_theme

        context = {}
        result = service._inject_theme_context(context, mock_org)

        self.assertEqual(result['brand_logo_url'], 'https://example.com/logo.png')
        self.assertEqual(result['brand_primary_color'], '#ff0000')
        self.assertEqual(result['brand_secondary_color'], '#00ff00')
        self.assertEqual(result['brand_accent_color'], '#0000ff')
        self.assertEqual(result['brand_font_family'], 'Roboto')

    def test_inject_theme_context_without_organization(self):
        """Test theme context injection uses defaults when no organization."""
        from mails.services import SimpleEmailService

        service = SimpleEmailService()

        context = {}
        result = service._inject_theme_context(context, None)

        # Should have default theme values
        self.assertIn('brand_primary_color', result)
        self.assertIn('brand_secondary_color', result)
        self.assertIn('brand_font_family', result)
        self.assertIsNone(result['brand_logo_url'])

    def test_inject_theme_context_with_inactive_theme(self):
        """Test theme context injection uses defaults when theme is inactive."""
        from mails.services import SimpleEmailService

        service = SimpleEmailService()

        # Mock organization with inactive theme
        mock_theme = MagicMock()
        mock_theme.is_active = False

        mock_org = MagicMock()
        mock_org.theme = mock_theme

        context = {}
        result = service._inject_theme_context(context, mock_org)

        # Should use defaults, not theme values
        self.assertIsNone(result['brand_logo_url'])


class EmailLayoutThemeSupportTest(TestCase):
    """Test that email layout functions support theme parameters."""

    def test_get_email_layout_with_theme(self):
        """Test get_email_layout correctly applies theme parameters."""
        from mails.notifications.common import get_email_layout

        content = {
            'html': '<p>Test content</p>',
            'text': 'Test content'
        }

        theme = {
            'brand_logo_url': 'https://example.com/logo.png',
            'brand_primary_color': '#ff0000',
            'brand_font_family': 'Roboto, sans-serif',
            'brand_background_color': '#f0f0f0',
            'brand_text_color': '#111111'
        }

        result = get_email_layout(content, theme=theme)

        # Verify theme is applied
        self.assertIn('Roboto, sans-serif', result['html'])
        self.assertIn('#f0f0f0', result['html'])
        self.assertIn('#111111', result['html'])
        self.assertIn('https://example.com/logo.png', result['html'])
        self.assertIn('#ff0000', result['html'])  # Primary color in logo border

    def test_get_email_layout_without_theme(self):
        """Test get_email_layout uses defaults when theme is not provided."""
        from mails.notifications.common import get_email_layout, DEFAULT_THEME

        content = {
            'html': '<p>Test content</p>',
            'text': 'Test content'
        }

        result = get_email_layout(content)

        # Verify defaults are used
        self.assertIn(DEFAULT_THEME['brand_font_family'], result['html'])
        # Logo should not be present when brand_logo_url is None
        self.assertNotIn('logo.png', result['html'].split('Logo')[0] if 'Logo' in result['html'] else result['html'])

    def test_get_email_footer_with_theme(self):
        """Test get_email_footer correctly applies theme primary color."""
        from mails.notifications.common import get_email_footer

        theme = {
            'brand_primary_color': '#custom123'
        }

        result = get_email_footer(theme=theme)

        # Verify primary color is used in footer links
        self.assertIn('#custom123', result['html'])


class SampleEmailBrandingTest(TestCase):
    """
    Comprehensive tests for sample emails with theme branding.

    These tests verify that welcome, password reset, and invitation emails
    correctly apply theme branding:
    1. Logo renders in emails
    2. Colors apply to email elements
    3. Fonts are used
    4. Fallback works when theme is missing
    5. Inactive themes are ignored
    """

    def setUp(self):
        """Set up mock theme data for tests."""
        self.active_theme_data = {
            'brand_logo_url': 'https://acme.com/logo.png',
            'brand_primary_color': '#e74c3c',
            'brand_secondary_color': '#3498db',
            'brand_accent_color': '#9b59b6',
            'brand_font_family': 'Poppins, Georgia, serif',
            'brand_background_color': '#fafafa',
            'brand_text_color': '#2c3e50'
        }

    def _create_mock_organization_with_theme(self, is_active=True):
        """Helper to create mock organization with theme."""
        mock_theme = MagicMock()
        mock_theme.is_active = is_active
        mock_theme.get_logo_url.return_value = 'https://acme.com/logo.png'
        mock_theme.primary_color = '#e74c3c'
        mock_theme.secondary_color = '#3498db'
        mock_theme.accent_color = '#9b59b6'
        mock_theme.font_family = 'Poppins, Georgia, serif'
        mock_theme.background_color = '#fafafa'
        mock_theme.text_color = '#2c3e50'

        mock_org = MagicMock()
        mock_org.theme = mock_theme
        mock_org.language = 'EN'
        return mock_org

    def test_welcome_email_with_theme_branding(self):
        """Test welcome email includes all theme branding elements."""
        from mails.notifications.common import get_email_layout

        # Simulate welcome email content
        welcome_content = {
            'html': '<h1>Welcome!</h1><p>Thanks for joining.</p>',
            'text': 'Welcome! Thanks for joining.'
        }

        result = get_email_layout(welcome_content, theme=self.active_theme_data)

        # Verify logo renders
        self.assertIn('https://acme.com/logo.png', result['html'])
        self.assertIn('<img src="https://acme.com/logo.png"', result['html'])

        # Verify colors apply
        self.assertIn('#e74c3c', result['html'])  # Primary color
        self.assertIn('#fafafa', result['html'])  # Background color
        self.assertIn('#2c3e50', result['html'])  # Text color

        # Verify font is used
        self.assertIn('Poppins, Georgia, serif', result['html'])

    def test_password_reset_email_with_theme_branding(self):
        """Test password reset email includes all theme branding elements."""
        from mails.notifications.common import get_email_layout

        # Simulate password reset email content
        reset_content = {
            'html': '<h1>Password Reset</h1><p>Click the link to reset your password.</p><a href="#">Reset Password</a>',
            'text': 'Password Reset\nClick the link to reset your password.'
        }

        result = get_email_layout(reset_content, theme=self.active_theme_data)

        # Verify logo renders
        self.assertIn('https://acme.com/logo.png', result['html'])

        # Verify colors apply
        self.assertIn('#e74c3c', result['html'])  # Primary color for links/buttons
        self.assertIn('#fafafa', result['html'])  # Background color
        self.assertIn('#2c3e50', result['html'])  # Text color

        # Verify font is used
        self.assertIn('Poppins, Georgia, serif', result['html'])

    def test_invitation_email_with_theme_branding(self):
        """Test invitation email includes all theme branding elements."""
        from mails.notifications.common import get_email_layout

        # Simulate invitation email content
        invitation_content = {
            'html': '<h1>You\'re Invited!</h1><p>You have been invited to join our organization.</p><a href="#">Accept Invitation</a>',
            'text': 'You\'re Invited!\nYou have been invited to join our organization.'
        }

        result = get_email_layout(invitation_content, theme=self.active_theme_data)

        # Verify logo renders
        self.assertIn('https://acme.com/logo.png', result['html'])

        # Verify colors apply
        self.assertIn('#e74c3c', result['html'])  # Primary color
        self.assertIn('#fafafa', result['html'])  # Background color
        self.assertIn('#2c3e50', result['html'])  # Text color

        # Verify font is used
        self.assertIn('Poppins, Georgia, serif', result['html'])

    def test_email_fallback_when_theme_missing(self):
        """Test emails use default theme when theme is missing."""
        from mails.notifications.common import get_email_layout, DEFAULT_THEME

        content = {
            'html': '<h1>Test Email</h1><p>Content here.</p>',
            'text': 'Test Email\nContent here.'
        }

        # No theme provided
        result = get_email_layout(content)

        # Verify default font is used
        self.assertIn(DEFAULT_THEME['brand_font_family'], result['html'])

        # Verify default background color is used
        self.assertIn(DEFAULT_THEME['brand_background_color'], result['html'])

        # Verify default text color is used
        self.assertIn(DEFAULT_THEME['brand_text_color'], result['html'])

        # Verify default primary color is used
        self.assertIn(DEFAULT_THEME['brand_primary_color'], result['html'])

        # Verify no custom logo appears (default is None)
        self.assertNotIn('https://acme.com/logo.png', result['html'])

    def test_email_fallback_when_theme_data_empty(self):
        """Test emails use defaults when theme data is empty dict."""
        from mails.notifications.common import get_email_layout, DEFAULT_THEME

        content = {
            'html': '<h1>Test Email</h1>',
            'text': 'Test Email'
        }

        # Empty theme dict
        result = get_email_layout(content, theme={})

        # Should fall back to defaults
        self.assertIn(DEFAULT_THEME['brand_font_family'], result['html'])
        self.assertIn(DEFAULT_THEME['brand_primary_color'], result['html'])

    def test_email_service_ignores_inactive_theme(self):
        """Test that email service ignores inactive themes and uses defaults."""
        from mails.services import SimpleEmailService

        service = SimpleEmailService()
        mock_org = self._create_mock_organization_with_theme(is_active=False)

        context = {}
        result = service._inject_theme_context(context, mock_org)

        # Should use defaults, not theme values
        self.assertIsNone(result['brand_logo_url'])
        # Should have default primary color, not theme's custom color
        self.assertNotEqual(result['brand_primary_color'], '#e74c3c')
        self.assertEqual(result['brand_primary_color'], '#3b82f6')  # Default

    def test_email_service_uses_active_theme(self):
        """Test that email service correctly uses active theme."""
        from mails.services import SimpleEmailService

        service = SimpleEmailService()
        mock_org = self._create_mock_organization_with_theme(is_active=True)

        context = {}
        result = service._inject_theme_context(context, mock_org)

        # Should use theme values
        self.assertEqual(result['brand_logo_url'], 'https://acme.com/logo.png')
        self.assertEqual(result['brand_primary_color'], '#e74c3c')
        self.assertEqual(result['brand_secondary_color'], '#3498db')
        self.assertEqual(result['brand_accent_color'], '#9b59b6')
        self.assertEqual(result['brand_font_family'], 'Poppins, Georgia, serif')

    def test_logo_border_uses_primary_color(self):
        """Test that logo border uses the primary brand color."""
        from mails.notifications.common import get_email_layout

        content = {
            'html': '<p>Content</p>',
            'text': 'Content'
        }

        result = get_email_layout(content, theme=self.active_theme_data)

        # Logo header should have border with primary color
        self.assertIn('border-bottom: 2px solid #e74c3c', result['html'])

    def test_footer_links_use_primary_color(self):
        """Test that footer links use the primary brand color."""
        from mails.notifications.common import get_email_footer

        theme = {
            'brand_primary_color': '#e74c3c'
        }

        result = get_email_footer(theme=theme)

        # Footer should contain link with primary color
        self.assertIn('color: #e74c3c', result['html'])

    def test_partial_theme_data_uses_defaults_for_missing(self):
        """Test that partial theme data uses defaults for missing values."""
        from mails.notifications.common import get_email_layout, DEFAULT_THEME

        content = {
            'html': '<p>Content</p>',
            'text': 'Content'
        }

        # Only provide primary color, missing other theme values
        partial_theme = {
            'brand_primary_color': '#e74c3c'
        }

        result = get_email_layout(content, theme=partial_theme)

        # Provided value should be used
        self.assertIn('#e74c3c', result['html'])

        # Missing values should use defaults
        self.assertIn(DEFAULT_THEME['brand_font_family'], result['html'])
        self.assertIn(DEFAULT_THEME['brand_background_color'], result['html'])
        self.assertIn(DEFAULT_THEME['brand_text_color'], result['html'])

    def test_no_logo_section_when_logo_url_none(self):
        """Test that logo section is not rendered when logo URL is None."""
        from mails.notifications.common import get_email_layout

        content = {
            'html': '<p>Content</p>',
            'text': 'Content'
        }

        theme_without_logo = {
            'brand_primary_color': '#e74c3c',
            'brand_font_family': 'Poppins',
            'brand_logo_url': None
        }

        result = get_email_layout(content, theme=theme_without_logo)

        # Logo section should not be present
        self.assertNotIn('<img src=', result['html'])


class EmailThemeIntegrationTest(TestCase):
    """
    Integration tests for complete email rendering with theme support.

    Tests the full flow from theme injection through template rendering.
    """

    def test_complete_email_rendering_with_custom_theme(self):
        """Test complete email rendering flow with custom theme."""
        from mails.notifications.common import get_email_layout

        # Custom branded theme
        custom_theme = {
            'brand_logo_url': 'https://mybrand.com/logo.svg',
            'brand_primary_color': '#ff6600',
            'brand_secondary_color': '#0066ff',
            'brand_accent_color': '#00ff66',
            'brand_font_family': 'Montserrat, Helvetica, sans-serif',
            'brand_background_color': '#f8f8f8',
            'brand_text_color': '#1a1a1a'
        }

        email_content = {
            'html': '''
                <h1>Welcome to Our Platform</h1>
                <p>We're excited to have you on board!</p>
                <a href="https://example.com/start" style="display: inline-block; padding: 12px 24px; background-color: {{ brand_primary_color }}; color: white; text-decoration: none; border-radius: 4px;">Get Started</a>
            ''',
            'text': 'Welcome to Our Platform\nWe\'re excited to have you on board!'
        }

        result = get_email_layout(email_content, theme=custom_theme)

        # Verify complete rendering
        html = result['html']

        # 1. Logo renders correctly
        self.assertIn('https://mybrand.com/logo.svg', html)

        # 2. Colors are applied
        self.assertIn('#ff6600', html)  # Primary in logo border
        self.assertIn('#f8f8f8', html)  # Background
        self.assertIn('#1a1a1a', html)  # Text color

        # 3. Font is applied
        self.assertIn('Montserrat, Helvetica, sans-serif', html)

        # 4. Structure is maintained
        self.assertIn('<html>', html)
        self.assertIn('</html>', html)
        self.assertIn('Welcome to Our Platform', html)

    def test_complete_email_rendering_with_default_theme(self):
        """Test complete email rendering flow with default theme."""
        from mails.notifications.common import get_email_layout, DEFAULT_THEME

        email_content = {
            'html': '<h1>Test Email</h1><p>This is a test.</p>',
            'text': 'Test Email\nThis is a test.'
        }

        result = get_email_layout(email_content)

        html = result['html']

        # Verify defaults are used
        self.assertIn(DEFAULT_THEME['brand_font_family'], html)
        self.assertIn(DEFAULT_THEME['brand_background_color'], html)
        self.assertIn(DEFAULT_THEME['brand_text_color'], html)
        self.assertIn(DEFAULT_THEME['brand_primary_color'], html)

        # No custom logo should appear
        self.assertNotIn('mybrand.com', html)

    def test_theme_context_preservation(self):
        """Test that original context is preserved after theme injection."""
        from mails.services import SimpleEmailService

        service = SimpleEmailService()

        mock_theme = MagicMock()
        mock_theme.is_active = True
        mock_theme.get_logo_url.return_value = 'https://example.com/logo.png'
        mock_theme.primary_color = '#ff0000'
        mock_theme.secondary_color = '#00ff00'
        mock_theme.accent_color = '#0000ff'
        mock_theme.font_family = 'Roboto'
        mock_theme.background_color = '#ffffff'
        mock_theme.text_color = '#333333'

        mock_org = MagicMock()
        mock_org.theme = mock_theme

        # Original context with user data
        original_context = {
            'user_name': 'John Doe',
            'verification_url': 'https://example.com/verify/abc123',
            'custom_field': 'custom_value'
        }

        result = service._inject_theme_context(original_context.copy(), mock_org)

        # Original context values should be preserved
        self.assertEqual(result['user_name'], 'John Doe')
        self.assertEqual(result['verification_url'], 'https://example.com/verify/abc123')
        self.assertEqual(result['custom_field'], 'custom_value')

        # Theme values should be added
        self.assertEqual(result['brand_logo_url'], 'https://example.com/logo.png')
        self.assertEqual(result['brand_primary_color'], '#ff0000')

    def test_multiple_emails_same_theme(self):
        """Test rendering multiple emails with the same theme maintains consistency."""
        from mails.notifications.common import get_email_layout

        custom_theme = {
            'brand_logo_url': 'https://brand.com/logo.png',
            'brand_primary_color': '#123456',
            'brand_font_family': 'CustomFont',
            'brand_background_color': '#fefefe',
            'brand_text_color': '#010101'
        }

        email1 = get_email_layout({'html': '<p>Email 1</p>', 'text': 'Email 1'}, theme=custom_theme)
        email2 = get_email_layout({'html': '<p>Email 2</p>', 'text': 'Email 2'}, theme=custom_theme)
        email3 = get_email_layout({'html': '<p>Email 3</p>', 'text': 'Email 3'}, theme=custom_theme)

        # All emails should have consistent branding
        for email in [email1, email2, email3]:
            self.assertIn('https://brand.com/logo.png', email['html'])
            self.assertIn('#123456', email['html'])
            self.assertIn('CustomFont', email['html'])
            self.assertIn('#fefefe', email['html'])
            self.assertIn('#010101', email['html'])
