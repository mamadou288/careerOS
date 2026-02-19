"""
Management command to verify django-auditlog is working correctly.

Usage:
    python manage.py verify_auditlog

This command:
1. Verifies auditlog is properly configured
2. Creates a test Profile record and checks for LogEntry creation
3. Updates the test record and verifies change tracking
4. Cleans up the test record

Run via Docker:
    docker-compose exec backend python manage.py verify_auditlog
"""

from django.core.management.base import BaseCommand
from django.contrib.contenttypes.models import ContentType
from auditlog.models import LogEntry
from auditlog.registry import auditlog

from app_users.models import AppUser, Profile


class Command(BaseCommand):
    help = 'Verifies django-auditlog is properly configured and creating log entries'

    def handle(self, *args, **options):
        self.stdout.write('=' * 60)
        self.stdout.write('Verifying django-auditlog Configuration')
        self.stdout.write('=' * 60)

        # Step 1: Check registered models
        self.stdout.write('\n1. Checking registered models...')
        registered_models = list(auditlog.get_models())
        self.stdout.write(f'   Found {len(registered_models)} registered models:')
        for model in registered_models:
            self.stdout.write(f'   - {model.__name__}')

        if not registered_models:
            self.stdout.write(self.style.ERROR(
                '   ERROR: No models registered with auditlog!'))
            return

        # Step 2: Check if AppUser and Profile are registered
        self.stdout.write('\n2. Verifying expected models are registered...')
        expected_models = ['AppUser', 'Profile']
        for model_name in expected_models:
            found = any(m.__name__ == model_name for m in registered_models)
            if found:
                self.stdout.write(self.style.SUCCESS(
                    f'   {model_name}: Registered'))
            else:
                self.stdout.write(self.style.WARNING(
                    f'   {model_name}: NOT Registered'))

        # Step 3: Get initial LogEntry count
        self.stdout.write('\n3. Getting initial LogEntry count...')
        initial_count = LogEntry.objects.count()
        self.stdout.write(f'   Initial LogEntry count: {initial_count}')

        # Step 4: Create a test user and profile
        self.stdout.write('\n4. Creating test AppUser and Profile...')
        try:
            # Create test user
            test_email = 'auditlog_test_user@example.com'

            # Clean up any existing test user first
            AppUser.objects.filter(email=test_email).delete()

            test_user = AppUser.objects.create_user(
                email=test_email,
                password='TestPass123!@#',
                is_active=False  # Mark inactive so it's clearly a test user
            )
            self.stdout.write(f'   Created test user: {test_user.email}')

            # Create profile
            test_profile = Profile.objects.create(
                user=test_user,
                first_name='Audit',
                last_name='Test'
            )
            self.stdout.write(f'   Created test profile: {test_profile}')

        except Exception as e:
            self.stdout.write(self.style.ERROR(
                f'   ERROR creating test records: {e}'))
            return

        # Step 5: Check if LogEntry was created for the user
        self.stdout.write('\n5. Checking LogEntry records...')
        user_content_type = ContentType.objects.get_for_model(AppUser)
        profile_content_type = ContentType.objects.get_for_model(Profile)

        user_logs = LogEntry.objects.filter(
            content_type=user_content_type,
            object_pk=str(test_user.pk)
        )
        profile_logs = LogEntry.objects.filter(
            content_type=profile_content_type,
            object_pk=str(test_profile.pk)
        )

        self.stdout.write(f'   AppUser LogEntry count: {user_logs.count()}')
        self.stdout.write(f'   Profile LogEntry count: {profile_logs.count()}')

        if user_logs.exists():
            self.stdout.write(self.style.SUCCESS(
                '   AppUser creation logged successfully!'))
            for log in user_logs:
                self.stdout.write(f'      - Action: {log.get_action_display()}, '
                                  f'Timestamp: {log.timestamp}')
        else:
            self.stdout.write(self.style.ERROR(
                '   ERROR: No LogEntry found for AppUser creation!'))

        if profile_logs.exists():
            self.stdout.write(self.style.SUCCESS(
                '   Profile creation logged successfully!'))
            for log in profile_logs:
                self.stdout.write(f'      - Action: {log.get_action_display()}, '
                                  f'Timestamp: {log.timestamp}')
        else:
            self.stdout.write(self.style.ERROR(
                '   ERROR: No LogEntry found for Profile creation!'))

        # Step 6: Update the profile and verify change tracking
        self.stdout.write('\n6. Testing update change tracking...')
        old_first_name = test_profile.first_name
        test_profile.first_name = 'UpdatedAudit'
        test_profile.save()
        self.stdout.write(f'   Updated profile first_name: {old_first_name} -> {test_profile.first_name}')

        # Check for update log
        update_logs = LogEntry.objects.filter(
            content_type=profile_content_type,
            object_pk=str(test_profile.pk),
            action=LogEntry.Action.UPDATE
        )

        if update_logs.exists():
            self.stdout.write(self.style.SUCCESS(
                '   Profile update logged successfully!'))
            latest_update = update_logs.order_by('-timestamp').first()
            if latest_update.changes:
                self.stdout.write(f'      - Changes recorded: {latest_update.changes}')
        else:
            self.stdout.write(self.style.ERROR(
                '   ERROR: No LogEntry found for Profile update!'))

        # Step 7: Clean up test records
        self.stdout.write('\n7. Cleaning up test records...')
        test_user.delete()
        self.stdout.write('   Deleted test user and profile')

        # Check for delete log
        delete_logs = LogEntry.objects.filter(
            content_type=user_content_type,
            object_pk=str(test_user.pk),
            action=LogEntry.Action.DELETE
        )

        if delete_logs.exists():
            self.stdout.write(self.style.SUCCESS(
                '   User deletion logged successfully!'))
        else:
            self.stdout.write(self.style.WARNING(
                '   WARNING: No LogEntry found for User deletion'))

        # Step 8: Final summary
        self.stdout.write('\n' + '=' * 60)
        final_count = LogEntry.objects.count()
        new_entries = final_count - initial_count

        self.stdout.write(f'Final LogEntry count: {final_count}')
        self.stdout.write(f'New entries created during verification: {new_entries}')

        if new_entries > 0:
            self.stdout.write(self.style.SUCCESS(
                '\nAudit logging is working correctly!'))
        else:
            self.stdout.write(self.style.ERROR(
                '\nERROR: No audit log entries were created!'))

        self.stdout.write('=' * 60)
