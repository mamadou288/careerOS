# Generated data migration for configuring Django Sites framework

from django.db import migrations


def configure_site(apps, schema_editor):
    """Configure the default Site instance with the correct domain for OAuth callbacks."""
    Site = apps.get_model('sites', 'Site')

    # Update or create the site with id=1 (matches SITE_ID in settings)
    site, created = Site.objects.update_or_create(
        id=1,
        defaults={
            'domain': 'localhost:8000',
            'name': 'Django Backend',
        }
    )
    if created:
        print(f'Created Site: {site.domain}')
    else:
        print(f'Updated Site: {site.domain}')


def reverse_configure_site(apps, schema_editor):
    """Reverse the site configuration to Django's default."""
    Site = apps.get_model('sites', 'Site')

    try:
        site = Site.objects.get(id=1)
        site.domain = 'example.com'
        site.name = 'example.com'
        site.save()
    except Site.DoesNotExist:
        pass


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('sites', '0002_alter_domain_unique'),  # Ensure sites app is migrated
    ]

    operations = [
        migrations.RunPython(configure_site, reverse_configure_site),
    ]
