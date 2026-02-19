from django.core.management.base import BaseCommand
from core.utils.role_setup import create_roles, create_resource_permissions


class Command(BaseCommand):
    help = 'Creates default roles and resource permissions for the application'

    def handle(self, *args, **options):
        self.stdout.write('Creating default resource permissions...')
        create_resource_permissions(stdout=self.stdout)

        self.stdout.write('Creating default roles...')
        create_roles(stdout=self.stdout)

        self.stdout.write(self.style.SUCCESS(
            'Successfully created default roles and permissions'))
