from django.utils.translation import gettext_lazy as _


# Notification type choices
NOTIFICATION_TYPE_CHOICES = [
    ('info', _('Information')),
    ('success', _('Success')),
    ('warning', _('Warning')),
    ('error', _('Error')),
    ('system', _('System')),
]
