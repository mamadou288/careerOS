import logging
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from notifications.serializers import NotificationSerializer

logger = logging.getLogger(__name__)


class NotificationService:
    """Service for handling notification business logic and WebSocket communication."""

    def __init__(self):
        self.channel_layer = get_channel_layer()

    def send_notification(self, notification):
        """
        Send a notification via WebSocket to the recipient.

        Args:
            notification: Notification instance to send
        """
        if not self.channel_layer:
            logger.warning(
                "Channel layer not configured. Notification not sent via WebSocket.")
            return

        try:
            # Serialize notification
            serializer = NotificationSerializer(notification)
            notification_data = serializer.data

            # Send to user's notification channel
            channel_name = f"user_notifications_{notification.recipient.id}_{notification.organization.id}"

            async_to_sync(self.channel_layer.group_send)(
                channel_name,
                {
                    'type': 'notification_message',
                    'notification': notification_data,
                }
            )

            # Also send unread count update
            unread_count = self._get_unread_count(
                notification.recipient, notification.organization)
            self.send_unread_count_update(
                notification.recipient, notification.organization, unread_count)

            logger.info(
                f"Notification sent via WebSocket to user {notification.recipient.id} "
                f"in organization {notification.organization.id}"
            )
        except Exception as e:
            logger.error(f"Error sending notification via WebSocket: {str(e)}")

    def _get_unread_count(self, user, organization):
        """Get unread notification count for user."""
        from notifications.models import Notification
        return Notification.objects.filter(
            organization=organization,
            recipient=user,
            is_read=False
        ).count()

    def send_notification_update(self, notification):
        """
        Send a notification update via WebSocket to the recipient.

        Args:
            notification: Notification instance that was updated
        """
        if not self.channel_layer:
            logger.warning(
                "Channel layer not configured. Notification update not sent via WebSocket.")
            return

        try:
            # Serialize notification
            serializer = NotificationSerializer(notification)
            notification_data = serializer.data

            # Send to user's notification channel
            channel_name = f"user_notifications_{notification.recipient.id}_{notification.organization.id}"

            async_to_sync(self.channel_layer.group_send)(
                channel_name,
                {
                    'type': 'notification_update',
                    'notification': notification_data,
                }
            )

            # Also send unread count update if read status changed
            unread_count = self._get_unread_count(
                notification.recipient, notification.organization)
            self.send_unread_count_update(
                notification.recipient, notification.organization, unread_count)

            logger.info(
                f"Notification update sent via WebSocket to user {notification.recipient.id} "
                f"in organization {notification.organization.id}"
            )
        except Exception as e:
            logger.error(
                f"Error sending notification update via WebSocket: {str(e)}")

    def send_unread_count_update(self, user, organization, count):
        """
        Send unread notification count update via WebSocket.

        Args:
            user: User instance
            organization: Organization instance
            count: Unread notification count
        """
        if not self.channel_layer:
            logger.warning(
                "Channel layer not configured. Unread count update not sent via WebSocket.")
            return

        try:
            channel_name = f"user_notifications_{user.id}_{organization.id}"

            async_to_sync(self.channel_layer.group_send)(
                channel_name,
                {
                    'type': 'unread_count_update',
                    'count': count,
                }
            )

            logger.info(
                f"Unread count update sent via WebSocket to user {user.id} "
                f"in organization {organization.id}: {count}"
            )
        except Exception as e:
            logger.error(
                f"Error sending unread count update via WebSocket: {str(e)}")
