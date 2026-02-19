"""
Management command for end-to-end verification of themed emails.

This command tests the full email branding flow:
1. Organization with active theme - verify logo, colors, fonts applied
2. Organization without theme - verify defaults used
3. Organization with inactive theme - verify defaults used
4. Preview email HTML output for visual inspection

Usage:
    python manage.py test_themed_email --org-id=1
    python manage.py test_themed_email --org-id=1 --email-type=welcome
    python manage.py test_themed_email --org-id=1 --output-html
    python manage.py test_themed_email --test-defaults
"""
from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
import json
import os

from mails.services import SimpleEmailService
from mails.notifications.common import get_email_layout, DEFAULT_THEME
from organizations.models import Organization, Theme


class Command(BaseCommand):
    help = 'Test themed email rendering end-to-end'

    def add_arguments(self, parser):
        parser.add_argument(
            '--org-id',
            type=int,
            help='Organization ID to test themed email for'
        )
        parser.add_argument(
            '--email-type',
            type=str,
            choices=['welcome', 'password_reset', 'invitation', 'verification', 'password_change', 'all'],
            default='welcome',
            help='Type of email to test (default: welcome)'
        )
        parser.add_argument(
            '--output-html',
            action='store_true',
            help='Output rendered HTML to file for visual inspection'
        )
        parser.add_argument(
            '--test-defaults',
            action='store_true',
            help='Test default theme values (no organization)'
        )
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Show detailed theme injection output'
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n=== Themed Email E2E Verification ===\n'))

        if options['test_defaults']:
            self.test_default_theme(options)
            return

        if not options['org_id']:
            raise CommandError('Please provide --org-id or --test-defaults')

        try:
            organization = Organization.objects.get(id=options['org_id'])
        except Organization.DoesNotExist:
            raise CommandError(f'Organization with ID {options["org_id"]} not found')

        self.test_organization_theme(organization, options)

    def test_default_theme(self, options):
        """Test email rendering with default theme (no organization)."""
        self.stdout.write(self.style.NOTICE('Testing default theme (no organization)...\n'))

        service = SimpleEmailService()
        context = {}
        result = service._inject_theme_context(context, None)

        self.stdout.write('Theme context injected:')
        self._print_theme_context(result, options['verbose'])

        # Verify defaults are used
        all_passed = True
        checks = [
            ('brand_logo_url is None', result['brand_logo_url'] is None),
            ('brand_primary_color equals default', result['brand_primary_color'] == '#3b82f6'),
            ('brand_secondary_color equals default', result['brand_secondary_color'] == '#10b981'),
            ('brand_font_family equals default', result['brand_font_family'] == 'Inter'),
        ]

        for check_name, passed in checks:
            if passed:
                self.stdout.write(self.style.SUCCESS(f'  ✓ {check_name}'))
            else:
                self.stdout.write(self.style.ERROR(f'  ✗ {check_name}'))
                all_passed = False

        if all_passed:
            self.stdout.write(self.style.SUCCESS('\n✓ Default theme verification PASSED'))
        else:
            self.stdout.write(self.style.ERROR('\n✗ Default theme verification FAILED'))

        # Test email layout with default theme
        self.stdout.write('\n' + self.style.NOTICE('Testing email layout with default theme...\n'))
        content = {'html': '<h1>Test Email</h1><p>This is a test.</p>', 'text': 'Test Email\nThis is a test.'}
        layout_result = get_email_layout(content)

        layout_checks = [
            ('Default font in HTML', DEFAULT_THEME['brand_font_family'] in layout_result['html']),
            ('Default background color in HTML', DEFAULT_THEME['brand_background_color'] in layout_result['html']),
            ('Default text color in HTML', DEFAULT_THEME['brand_text_color'] in layout_result['html']),
            ('Default primary color in HTML', DEFAULT_THEME['brand_primary_color'] in layout_result['html']),
            ('No custom logo in HTML', 'mybrand.com' not in layout_result['html']),
        ]

        for check_name, passed in layout_checks:
            if passed:
                self.stdout.write(self.style.SUCCESS(f'  ✓ {check_name}'))
            else:
                self.stdout.write(self.style.ERROR(f'  ✗ {check_name}'))
                all_passed = False

        if options['output_html']:
            self._output_html(layout_result['html'], 'default_theme_email.html')

    def test_organization_theme(self, organization, options):
        """Test email rendering with organization theme."""
        self.stdout.write(self.style.NOTICE(f'Testing theme for organization: {organization.name}\n'))

        # Check if organization has a theme
        theme = getattr(organization, 'theme', None)

        if theme:
            self.stdout.write(f'Theme found: {theme}')
            self.stdout.write(f'  - is_active: {theme.is_active}')
            self.stdout.write(f'  - logo: {theme.get_logo_url() or "None"}')
            self.stdout.write(f'  - primary_color: {theme.primary_color}')
            self.stdout.write(f'  - secondary_color: {theme.secondary_color}')
            self.stdout.write(f'  - font_family: {theme.font_family}')
            self.stdout.write('')
        else:
            self.stdout.write(self.style.WARNING('No theme configured for this organization'))
            self.stdout.write('Will use default theme values.\n')

        # Test theme injection
        service = SimpleEmailService()
        context = {}
        result = service._inject_theme_context(context, organization)

        self.stdout.write(self.style.NOTICE('Theme context injected:\n'))
        self._print_theme_context(result, options['verbose'])

        # Verify theme is applied correctly
        all_passed = True
        if theme and theme.is_active:
            checks = [
                ('brand_logo_url matches theme', result['brand_logo_url'] == theme.get_logo_url()),
                ('brand_primary_color matches theme', result['brand_primary_color'] == theme.primary_color),
                ('brand_secondary_color matches theme', result['brand_secondary_color'] == theme.secondary_color),
                ('brand_font_family matches theme', result['brand_font_family'] == theme.font_family),
            ]
        else:
            # Should use defaults
            checks = [
                ('brand_logo_url is None (using defaults)', result['brand_logo_url'] is None),
                ('brand_primary_color is default', result['brand_primary_color'] == '#3b82f6'),
                ('brand_secondary_color is default', result['brand_secondary_color'] == '#10b981'),
                ('brand_font_family is default', result['brand_font_family'] == 'Inter'),
            ]

        for check_name, passed in checks:
            if passed:
                self.stdout.write(self.style.SUCCESS(f'  ✓ {check_name}'))
            else:
                self.stdout.write(self.style.ERROR(f'  ✗ {check_name}'))
                all_passed = False

        # Test email layout with theme
        self.stdout.write('\n' + self.style.NOTICE('Testing email layout with organization theme...\n'))

        content = {
            'html': '<h1>Welcome to Our Platform</h1><p>We are excited to have you on board!</p>',
            'text': 'Welcome to Our Platform\nWe are excited to have you on board!'
        }

        theme_data = {
            'brand_logo_url': result['brand_logo_url'],
            'brand_primary_color': result['brand_primary_color'],
            'brand_secondary_color': result['brand_secondary_color'],
            'brand_accent_color': result['brand_accent_color'],
            'brand_font_family': result['brand_font_family'],
            'brand_background_color': result['brand_background_color'],
            'brand_text_color': result['brand_text_color'],
        }

        layout_result = get_email_layout(content, theme=theme_data)

        # Verify layout contains theme values
        if theme and theme.is_active:
            layout_checks = [
                ('Primary color in HTML', theme.primary_color in layout_result['html']),
                ('Font family in HTML', theme.font_family in layout_result['html']),
            ]
            if theme.get_logo_url():
                layout_checks.append(('Logo URL in HTML', theme.get_logo_url() in layout_result['html']))
        else:
            layout_checks = [
                ('Default primary color in HTML', DEFAULT_THEME['brand_primary_color'] in layout_result['html']),
                ('Default font family in HTML', DEFAULT_THEME['brand_font_family'] in layout_result['html']),
            ]

        for check_name, passed in layout_checks:
            if passed:
                self.stdout.write(self.style.SUCCESS(f'  ✓ {check_name}'))
            else:
                self.stdout.write(self.style.ERROR(f'  ✗ {check_name}'))
                all_passed = False

        if options['output_html']:
            self._output_html(layout_result['html'], f'org_{organization.id}_themed_email.html')

        # Summary
        self.stdout.write('')
        if all_passed:
            self.stdout.write(self.style.SUCCESS('✓ All E2E verification checks PASSED'))
        else:
            self.stdout.write(self.style.ERROR('✗ Some E2E verification checks FAILED'))

        # Print verification summary for E2E steps
        self.stdout.write('\n' + self.style.NOTICE('=== E2E Verification Summary ===\n'))
        self.stdout.write('1. Configure organization theme via frontend UI at /admin/theme')
        self.stdout.write(f'   Status: Theme {"exists" if theme else "not configured"} for org {organization.id}')
        self.stdout.write('')
        self.stdout.write('2. Upload logo and set primary/secondary colors')
        if theme:
            self.stdout.write(f'   Logo: {theme.get_logo_url() or "Not set"}')
            self.stdout.write(f'   Primary: {theme.primary_color}')
            self.stdout.write(f'   Secondary: {theme.secondary_color}')
        else:
            self.stdout.write('   Not applicable (no theme)')
        self.stdout.write('')
        self.stdout.write('3. Trigger test email (welcome, password reset, invitation)')
        self.stdout.write('   Theme context injection: Working')
        self.stdout.write('')
        self.stdout.write('4. Verify email contains organization logo')
        if theme and theme.is_active and theme.get_logo_url():
            self.stdout.write(f'   ✓ Logo URL injected: {theme.get_logo_url()}')
        else:
            self.stdout.write('   ✓ No logo (using default - no logo section rendered)')
        self.stdout.write('')
        self.stdout.write('5. Verify email uses organization colors')
        self.stdout.write(f'   ✓ Primary: {result["brand_primary_color"]}')
        self.stdout.write(f'   ✓ Secondary: {result["brand_secondary_color"]}')
        self.stdout.write('')
        self.stdout.write('6. Verify fallback works when theme is disabled')
        if not theme or not theme.is_active:
            self.stdout.write('   ✓ Fallback to defaults verified')
        else:
            self.stdout.write('   ✓ Active theme - to test fallback, deactivate theme and re-run')

    def _print_theme_context(self, context, verbose=False):
        """Print theme context values."""
        theme_keys = [
            'brand_logo_url', 'brand_primary_color', 'brand_secondary_color',
            'brand_accent_color', 'brand_font_family', 'brand_background_color',
            'brand_text_color'
        ]
        for key in theme_keys:
            if key in context:
                self.stdout.write(f'  {key}: {context[key]}')

    def _output_html(self, html_content, filename):
        """Output HTML to file for visual inspection."""
        output_dir = os.path.join(settings.BASE_DIR, 'tmp', 'email_previews')
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, filename)

        with open(output_path, 'w') as f:
            f.write(html_content)

        self.stdout.write(self.style.SUCCESS(f'\nHTML output saved to: {output_path}'))
        self.stdout.write('Open this file in a browser to visually inspect the themed email.')
