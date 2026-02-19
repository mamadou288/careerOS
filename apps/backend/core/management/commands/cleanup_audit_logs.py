"""
Management command to clean up old audit log entries.

Usage:
    python manage.py cleanup_audit_logs --days=365

This command deletes LogEntry records older than the specified number of days,
implementing the log retention policy for compliance and storage management.

Examples:
    # Delete logs older than 365 days (default)
    python manage.py cleanup_audit_logs

    # Delete logs older than 90 days
    python manage.py cleanup_audit_logs --days=90

    # Dry run - show what would be deleted without actually deleting
    python manage.py cleanup_audit_logs --days=365 --dry-run

Run via Docker:
    docker-compose exec backend python manage.py cleanup_audit_logs --days=365
"""

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone
from auditlog.models import LogEntry


class Command(BaseCommand):
    help = 'Deletes audit log entries older than the specified number of days'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=365,
            help='Delete log entries older than this many days (default: 365)',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be deleted without actually deleting',
        )

    def handle(self, *args, **options):
        days = options['days']
        dry_run = options['dry_run']

        if days < 1:
            self.stdout.write(self.style.ERROR(
                '--days must be a positive integer'))
            return

        # Calculate the cutoff date
        cutoff_date = timezone.now() - timedelta(days=days)

        # Get the count of entries to be deleted
        entries_to_delete = LogEntry.objects.filter(timestamp__lt=cutoff_date)
        count = entries_to_delete.count()

        if dry_run:
            self.stdout.write(
                f'[DRY RUN] Would delete {count} audit log entries '
                f'older than {days} days (before {cutoff_date.date()})')
            return

        if count == 0:
            self.stdout.write(
                f'No audit log entries found older than {days} days')
            return

        self.stdout.write(
            f'Deleting {count} audit log entries older than {days} days '
            f'(before {cutoff_date.date()})...')

        # Delete the entries
        deleted_count, _ = entries_to_delete.delete()

        self.stdout.write(self.style.SUCCESS(
            f'Deleted {deleted_count} audit log entries'))
