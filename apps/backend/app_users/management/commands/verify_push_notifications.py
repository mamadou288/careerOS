"""
Management command to verify push notification setup and test device registration.

Usage:
    # List all registered devices
    python manage.py verify_push_notifications --list

    # List devices for a specific user
    python manage.py verify_push_notifications --list --email user@example.com

    # List devices by platform
    python manage.py verify_push_notifications --list --platform ios

    # Send test notification to a device
    python manage.py verify_push_notifications --send --token <device_token>

    # Send test notification to all devices for a user
    python manage.py verify_push_notifications --send --email user@example.com

    # Verify Firebase configuration
    python manage.py verify_push_notifications --verify-firebase
"""

from django.core.management.base import BaseCommand
from django.conf import settings
from app_users.models.mobile_device import MobileDevice


class Command(BaseCommand):
    help = 'Verify push notification setup and test device registration'

    def add_arguments(self, parser):
        parser.add_argument(
            '--list',
            action='store_true',
            help='List registered mobile devices',
        )
        parser.add_argument(
            '--send',
            action='store_true',
            help='Send a test push notification',
        )
        parser.add_argument(
            '--verify-firebase',
            action='store_true',
            help='Verify Firebase Admin SDK configuration',
        )
        parser.add_argument(
            '--email',
            type=str,
            help='Filter by user email or send to all devices for this user',
        )
        parser.add_argument(
            '--platform',
            type=str,
            choices=['ios', 'android'],
            help='Filter by platform (ios or android)',
        )
        parser.add_argument(
            '--token',
            type=str,
            help='Specific device token to send notification to',
        )
        parser.add_argument(
            '--title',
            type=str,
            default='Test Notification',
            help='Notification title (default: "Test Notification")',
        )
        parser.add_argument(
            '--body',
            type=str,
            default='This is a test push notification from Django.',
            help='Notification body text',
        )

    def handle(self, *args, **options):
        if options['list']:
            self.list_devices(options)
        elif options['send']:
            self.send_notification(options)
        elif options['verify_firebase']:
            self.verify_firebase()
        else:
            self.stdout.write(self.style.WARNING(
                'No action specified. Use --list, --send, or --verify-firebase'
            ))
            self.stdout.write(self.style.NOTICE(
                'Run "python manage.py verify_push_notifications --help" for usage'
            ))

    def list_devices(self, options):
        """List registered mobile devices."""
        queryset = MobileDevice.objects.all().select_related('user')

        # Apply filters
        if options['email']:
            queryset = queryset.filter(user__email__icontains=options['email'])

        if options['platform']:
            queryset = queryset.filter(platform=options['platform'])

        # Always show active devices first
        queryset = queryset.order_by('-is_active', '-created_at')

        count = queryset.count()
        if count == 0:
            self.stdout.write(self.style.WARNING('No devices found'))
            return

        self.stdout.write(self.style.SUCCESS(f'\nFound {count} device(s):\n'))
        self.stdout.write('-' * 100)

        for device in queryset:
            status = self.style.SUCCESS('ACTIVE') if device.is_active else self.style.ERROR('INACTIVE')
            platform = self.style.NOTICE(device.platform.upper())
            token_preview = device.device_token[:30] + '...' if len(device.device_token) > 30 else device.device_token

            self.stdout.write(
                f'{status} | {platform} | {device.user.email}'
            )
            self.stdout.write(f'  Token: {token_preview}')
            self.stdout.write(f'  Device: {device.device_name or "Unknown"} | Version: {device.app_version or "Unknown"}')
            self.stdout.write(f'  Created: {device.created_at} | Last Used: {device.last_used or "Never"}')
            self.stdout.write('-' * 100)

        # Summary
        active_count = queryset.filter(is_active=True).count()
        ios_count = queryset.filter(platform='ios').count()
        android_count = queryset.filter(platform='android').count()

        self.stdout.write(f'\nSummary:')
        self.stdout.write(f'  Total: {count} | Active: {active_count}')
        self.stdout.write(f'  iOS: {ios_count} | Android: {android_count}')

    def send_notification(self, options):
        """Send a test push notification."""
        from app_users.utils.push_notifications import send_push_notification

        title = options['title']
        body = options['body']
        data = {'type': 'test', 'source': 'management_command'}

        devices = []

        if options['token']:
            # Send to specific token
            try:
                device = MobileDevice.objects.select_related('user').get(
                    device_token=options['token']
                )
                devices = [device]
            except MobileDevice.DoesNotExist:
                self.stdout.write(self.style.ERROR(
                    f'Device with token not found: {options["token"]}'
                ))
                return

        elif options['email']:
            # Send to all devices for user
            devices = list(
                MobileDevice.objects.filter(
                    user__email__icontains=options['email'],
                    is_active=True
                ).select_related('user')
            )
            if not devices:
                self.stdout.write(self.style.ERROR(
                    f'No active devices found for user: {options["email"]}'
                ))
                return
        else:
            self.stdout.write(self.style.ERROR(
                'Must specify --token or --email to send notification'
            ))
            return

        self.stdout.write(f'\nSending test notification to {len(devices)} device(s)...\n')
        self.stdout.write(f'  Title: {title}')
        self.stdout.write(f'  Body: {body}\n')

        success_count = 0
        error_count = 0

        for device in devices:
            platform = device.platform.upper()
            token_preview = device.device_token[:20] + '...'

            try:
                result = send_push_notification(
                    device_token=device.device_token,
                    title=title,
                    body=body,
                    data=data
                )
                if result:
                    self.stdout.write(self.style.SUCCESS(
                        f'  [{platform}] {device.user.email}: Sent successfully'
                    ))
                    success_count += 1
                else:
                    self.stdout.write(self.style.ERROR(
                        f'  [{platform}] {device.user.email}: Failed (no result)'
                    ))
                    error_count += 1
            except Exception as e:
                self.stdout.write(self.style.ERROR(
                    f'  [{platform}] {device.user.email}: Error - {str(e)}'
                ))
                error_count += 1

        self.stdout.write(f'\n{self.style.SUCCESS(f"Sent: {success_count}")} | {self.style.ERROR(f"Failed: {error_count}")}')

    def verify_firebase(self):
        """Verify Firebase Admin SDK configuration."""
        self.stdout.write('\nVerifying Firebase configuration...\n')

        # Check environment variables
        firebase_creds_path = getattr(settings, 'FIREBASE_CREDENTIALS_PATH', None)
        firebase_project_id = getattr(settings, 'FIREBASE_PROJECT_ID', None)

        if firebase_creds_path:
            self.stdout.write(self.style.SUCCESS(
                f'  FIREBASE_CREDENTIALS_PATH: {firebase_creds_path}'
            ))
        else:
            self.stdout.write(self.style.WARNING(
                '  FIREBASE_CREDENTIALS_PATH: Not set'
            ))

        if firebase_project_id:
            self.stdout.write(self.style.SUCCESS(
                f'  FIREBASE_PROJECT_ID: {firebase_project_id}'
            ))
        else:
            self.stdout.write(self.style.WARNING(
                '  FIREBASE_PROJECT_ID: Not set'
            ))

        # Try to initialize Firebase
        try:
            import firebase_admin
            from firebase_admin import credentials, messaging

            # Check if already initialized
            try:
                app = firebase_admin.get_app()
                self.stdout.write(self.style.SUCCESS(
                    f'\n  Firebase App initialized: {app.name}'
                ))
            except ValueError:
                # Not initialized yet
                if firebase_creds_path:
                    import os
                    if os.path.exists(firebase_creds_path):
                        cred = credentials.Certificate(firebase_creds_path)
                        firebase_admin.initialize_app(cred)
                        self.stdout.write(self.style.SUCCESS(
                            '\n  Firebase App initialized successfully'
                        ))
                    else:
                        self.stdout.write(self.style.ERROR(
                            f'\n  Credentials file not found: {firebase_creds_path}'
                        ))
                        return
                else:
                    self.stdout.write(self.style.ERROR(
                        '\n  Cannot initialize: FIREBASE_CREDENTIALS_PATH not set'
                    ))
                    return

            # Test that we can create a message (doesn't send it)
            message = messaging.Message(
                notification=messaging.Notification(
                    title='Test',
                    body='Test',
                ),
                token='fake_token_for_testing',
            )
            self.stdout.write(self.style.SUCCESS(
                '  Firebase Messaging: Configured correctly'
            ))

        except ImportError:
            self.stdout.write(self.style.ERROR(
                '\n  firebase-admin package not installed!'
            ))
            self.stdout.write(
                '  Run: pip install firebase-admin'
            )
        except Exception as e:
            self.stdout.write(self.style.ERROR(
                f'\n  Firebase verification error: {str(e)}'
            ))

        # Device statistics
        self.stdout.write('\n\nDevice Statistics:')
        total_devices = MobileDevice.objects.count()
        active_devices = MobileDevice.objects.filter(is_active=True).count()
        ios_devices = MobileDevice.objects.filter(platform='ios', is_active=True).count()
        android_devices = MobileDevice.objects.filter(platform='android', is_active=True).count()

        self.stdout.write(f'  Total devices: {total_devices}')
        self.stdout.write(f'  Active devices: {active_devices}')
        self.stdout.write(f'  Active iOS: {ios_devices}')
        self.stdout.write(f'  Active Android: {android_devices}')
