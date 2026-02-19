from django.core.management.base import BaseCommand
from organizations.models import Organization
from core.utils.role_setup import update_organization_permissions, create_roles, create_resource_permissions


class Command(BaseCommand):
    help = 'Initializes roles and permissions for an organization'

    def add_arguments(self, parser):
        parser.add_argument(
            '--organization-id',
            type=str,
            help='UUID of the organization to initialize',
        )
        parser.add_argument(
            '--organization-code',
            type=str,
            help='Code of the organization to initialize',
        )

    def handle(self, *args, **options):
        organization_id = options.get('organization_id')
        organization_code = options.get('organization_code')

        if not organization_id and not organization_code:
            self.stdout.write(self.style.ERROR(
                'Either --organization-id or --organization-code must be provided'))
            return

        # Get organization
        try:
            if organization_id:
                organization = Organization.objects.get(
                    pk=organization_id, is_active=True)
            else:
                organization = Organization.objects.get(
                    code=organization_code, is_active=True)
        except Organization.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'Organization not found'))
            return

        self.stdout.write(
            f'Initializing roles and permissions for organization: {organization.name}')

        # Ensure roles and permissions exist
        self.stdout.write('Creating resource permissions...')
        create_resource_permissions(stdout=self.stdout)

        self.stdout.write('Creating roles...')
        create_roles(stdout=self.stdout)

        # Assign permissions to roles for this organization
        self.stdout.write(
            f'Assigning permissions to roles for {organization.name}...')
        update_organization_permissions(organization, stdout=self.stdout)

        self.stdout.write(self.style.SUCCESS(
            f'Successfully initialized roles and permissions for {organization.name}'
        ))
