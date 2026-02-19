import os
from django.core.management.base import BaseCommand
from django.conf import settings
from allauth.socialaccount.models import SocialApp
from django.contrib.sites.models import Site


# OAuth provider configurations
# Credentials should be configured via environment variables or Django admin
OAUTH_PROVIDERS = [
    {
        'provider': 'google',
        'name': 'Google',
        'client_id_env': 'GOOGLE_OAUTH_CLIENT_ID',
        'secret_env': 'GOOGLE_OAUTH_CLIENT_SECRET',
    },
    {
        'provider': 'github',
        'name': 'GitHub',
        'client_id_env': 'GITHUB_OAUTH_CLIENT_ID',
        'secret_env': 'GITHUB_OAUTH_CLIENT_SECRET',
    },
    {
        'provider': 'microsoft',
        'name': 'Microsoft',
        'client_id_env': 'MICROSOFT_OAUTH_CLIENT_ID',
        'secret_env': 'MICROSOFT_OAUTH_CLIENT_SECRET',
    },
]


class Command(BaseCommand):
    help = 'Set up OAuth provider SocialApp instances for Google, GitHub, and Microsoft'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force update existing SocialApp instances with values from environment variables',
        )

    def handle(self, *args, **options):
        force_update = options.get('force', False)

        self.stdout.write('Setting up OAuth providers...')

        # Get the site to associate with SocialApps
        try:
            site = Site.objects.get(id=getattr(settings, 'SITE_ID', 1))
            self.stdout.write(f'Using site: {site.domain}')
        except Site.DoesNotExist:
            self.stdout.write(self.style.ERROR(
                'Site does not exist. Please run migrations first.'))
            return

        created_count = 0
        updated_count = 0
        skipped_count = 0

        for provider_config in OAUTH_PROVIDERS:
            provider = provider_config['provider']
            name = provider_config['name']
            client_id_env = provider_config['client_id_env']
            secret_env = provider_config['secret_env']

            # Get credentials from environment variables
            client_id = os.getenv(client_id_env, '')
            client_secret = os.getenv(secret_env, '')

            # Check if SocialApp already exists
            existing_app = SocialApp.objects.filter(provider=provider).first()

            if existing_app:
                if force_update and (client_id or client_secret):
                    # Update existing app with new credentials if provided
                    if client_id:
                        existing_app.client_id = client_id
                    if client_secret:
                        existing_app.secret = client_secret
                    existing_app.save()

                    # Ensure site is associated
                    if site not in existing_app.sites.all():
                        existing_app.sites.add(site)

                    self.stdout.write(self.style.WARNING(
                        f'Updated existing SocialApp for {name}'))
                    updated_count += 1
                else:
                    # Ensure site is associated even if not updating credentials
                    if site not in existing_app.sites.all():
                        existing_app.sites.add(site)
                        self.stdout.write(
                            f'Associated site with existing SocialApp for {name}')
                    else:
                        self.stdout.write(
                            f'SocialApp for {name} already exists, skipping (use --force to update)')
                    skipped_count += 1
            else:
                # Create new SocialApp
                # Use placeholder if no environment variable is set
                if not client_id:
                    client_id = f'placeholder-{provider}-client-id'
                if not client_secret:
                    client_secret = f'placeholder-{provider}-secret'

                social_app = SocialApp.objects.create(
                    provider=provider,
                    name=name,
                    client_id=client_id,
                    secret=client_secret,
                )
                social_app.sites.add(site)

                if 'placeholder' in client_id:
                    self.stdout.write(self.style.WARNING(
                        f'Created SocialApp for {name} with placeholder credentials. '
                        f'Update via Django admin or set {client_id_env} and {secret_env} environment variables.'))
                else:
                    self.stdout.write(self.style.SUCCESS(
                        f'Created SocialApp for {name} with credentials from environment'))

                created_count += 1

        # Summary
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS(
            f'OAuth provider setup complete: '
            f'{created_count} created, {updated_count} updated, {skipped_count} skipped'))

        # Show current SocialApp count
        total_apps = SocialApp.objects.count()
        self.stdout.write(f'Total SocialApps: {total_apps}')

        # Show instructions for updating placeholder credentials
        placeholder_apps = SocialApp.objects.filter(
            client_id__startswith='placeholder-')
        if placeholder_apps.exists():
            self.stdout.write('')
            self.stdout.write(self.style.WARNING(
                'The following providers have placeholder credentials and need to be configured:'))
            for app in placeholder_apps:
                self.stdout.write(f'  - {app.name} ({app.provider})')
            self.stdout.write('')
            self.stdout.write('To configure OAuth credentials:')
            self.stdout.write('  1. Via Django Admin: Navigate to /admin/socialaccount/socialapp/')
            self.stdout.write('  2. Via environment variables and run this command with --force:')
            for provider_config in OAUTH_PROVIDERS:
                self.stdout.write(
                    f'     - {provider_config["name"]}: '
                    f'{provider_config["client_id_env"]}, {provider_config["secret_env"]}')
