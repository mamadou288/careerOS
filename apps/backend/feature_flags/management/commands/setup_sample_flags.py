"""
Management command to set up sample feature flags for testing and development.

This command creates sample feature flags that can be used to test the feature
flags system end-to-end. The command is idempotent and can be run multiple times.

Usage:
    python manage.py setup_sample_flags
    python manage.py setup_sample_flags --reset  # Reset existing flags to defaults
"""
from django.core.management.base import BaseCommand

from waffle import get_waffle_flag_model


# Sample flags to create
SAMPLE_FLAGS = [
    {
        'name': 'sample_feature',
        'note': 'Sample feature flag for testing the feature flags system.',
        'everyone': True,
        'superusers': False,
        'staff': False,
        'authenticated': False,
        'percent': None,
        'rollout': False,
        'testing': True,
    },
    {
        'name': 'beta_access',
        'note': 'Grant access to beta features. Enable for specific users or groups.',
        'everyone': None,
        'superusers': True,
        'staff': True,
        'authenticated': False,
        'percent': None,
        'rollout': False,
        'testing': True,
    },
    {
        'name': 'new_dashboard',
        'note': 'New dashboard UI. Use for gradual rollout to users.',
        'everyone': None,
        'superusers': True,
        'staff': False,
        'authenticated': False,
        'percent': 0,
        'rollout': True,
        'testing': True,
    },
    {
        'name': 'experimental_api',
        'note': 'Experimental API features. Disabled by default.',
        'everyone': False,
        'superusers': True,
        'staff': False,
        'authenticated': False,
        'percent': None,
        'rollout': False,
        'testing': True,
    },
    {
        'name': 'premium_features',
        'note': 'Premium features for paid users. Configure per-organization targeting.',
        'everyone': None,
        'superusers': False,
        'staff': False,
        'authenticated': True,
        'percent': None,
        'rollout': False,
        'testing': True,
    },
]


class Command(BaseCommand):
    help = 'Creates sample feature flags for testing and development'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            default=False,
            help='Reset existing sample flags to their default values',
        )
        parser.add_argument(
            '--list',
            action='store_true',
            dest='list_flags',
            default=False,
            help='List all existing feature flags',
        )

    def handle(self, *args, **options):
        Flag = get_waffle_flag_model()

        # List existing flags
        if options['list_flags']:
            self._list_flags(Flag)
            return

        reset = options['reset']

        self.stdout.write('Setting up sample feature flags...\n')

        created_count = 0
        updated_count = 0
        skipped_count = 0

        for flag_config in SAMPLE_FLAGS:
            flag_name = flag_config['name']
            flag, created = Flag.objects.get_or_create(
                name=flag_name,
                defaults={
                    'note': flag_config['note'],
                    'everyone': flag_config['everyone'],
                    'superusers': flag_config['superusers'],
                    'staff': flag_config['staff'],
                    'authenticated': flag_config['authenticated'],
                    'percent': flag_config['percent'],
                    'rollout': flag_config['rollout'],
                    'testing': flag_config['testing'],
                }
            )

            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'  Created flag: {flag_name}')
                )
                created_count += 1
            elif reset:
                # Update existing flag with default values
                flag.note = flag_config['note']
                flag.everyone = flag_config['everyone']
                flag.superusers = flag_config['superusers']
                flag.staff = flag_config['staff']
                flag.authenticated = flag_config['authenticated']
                flag.percent = flag_config['percent']
                flag.rollout = flag_config['rollout']
                flag.testing = flag_config['testing']
                flag.save()
                self.stdout.write(
                    self.style.WARNING(f'  Reset flag: {flag_name}')
                )
                updated_count += 1
            else:
                self.stdout.write(f'  Skipped (exists): {flag_name}')
                skipped_count += 1

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS(
            f'Summary: {created_count} created, {updated_count} reset, '
            f'{skipped_count} skipped'
        ))
        self.stdout.write('')
        self.stdout.write('Sample flags are now available:')
        self.stdout.write('  - sample_feature: Enabled for everyone (testing)')
        self.stdout.write('  - beta_access: Enabled for superusers and staff')
        self.stdout.write('  - new_dashboard: Rollout mode with 0% (increase via admin)')
        self.stdout.write('  - experimental_api: Disabled for everyone (opt-in via admin)')
        self.stdout.write('  - premium_features: Enabled for authenticated users')
        self.stdout.write('')
        self.stdout.write('Manage flags at: /admin/waffle/flag/')

    def _list_flags(self, Flag):
        """List all existing feature flags."""
        flags = Flag.objects.all()

        if not flags.exists():
            self.stdout.write('No feature flags found.')
            return

        self.stdout.write('Existing feature flags:\n')
        for flag in flags:
            self.stdout.write(f'\nNAME: {flag.name}')
            self.stdout.write(f'  Note: {flag.note or "(none)"}')
            self.stdout.write(f'  Everyone: {flag.everyone}')
            self.stdout.write(f'  Superusers: {flag.superusers}')
            self.stdout.write(f'  Staff: {flag.staff}')
            self.stdout.write(f'  Authenticated: {flag.authenticated}')
            self.stdout.write(f'  Percent: {flag.percent}')
            self.stdout.write(f'  Rollout: {flag.rollout}')
            self.stdout.write(f'  Testing: {flag.testing}')
            self.stdout.write(f'  Created: {flag.created}')
            self.stdout.write(f'  Modified: {flag.modified}')
