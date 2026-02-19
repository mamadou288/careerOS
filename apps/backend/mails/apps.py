from django.apps import AppConfig


class MailsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'mails'
    verbose_name = 'Email Management'

    def ready(self):
        """
        Initialize any app-specific settings or signals.
        """
        try:
            # Import signals
            from . import signals
        except ImportError:
            pass
