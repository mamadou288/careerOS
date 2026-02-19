import json
import logging
from urllib.parse import parse_qs
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import UntypedToken
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from jwt import decode as jwt_decode
from django.conf import settings

logger = logging.getLogger(__name__)
User = get_user_model()


class NotificationConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for real-time notifications.

    Handles:
    - User authentication via JWT token
    - Organization context validation
    - Real-time notification delivery
    - Unread count updates
    """

    async def connect(self):
        """Handle WebSocket connection."""
        # Parse query parameters
        query_string = self.scope.get('query_string', b'').decode()
        query_params = parse_qs(query_string)

        # Extract token and organization_id
        token_list = query_params.get('token', [])
        organization_id_list = query_params.get('organization_id', [])

        if not token_list or not organization_id_list:
            await self.close()
            return

        self.token = token_list[0]
        self.organization_id = organization_id_list[0]

        if not self.token or not self.organization_id:
            await self.close()
            return

        # Authenticate user
        try:
            user = await self.authenticate_user(self.token)
            if not user:
                await self.close()
                return
        except Exception as e:
            logger.error(f"Authentication error: {str(e)}")
            await self.close()
            return

        # Validate organization access
        try:
            organization = await self.validate_organization_access(user, self.organization_id)
            if not organization:
                await self.close()
                return
        except Exception as e:
            logger.error(f"Organization validation error: {str(e)}")
            await self.close()
            return

        # Set user and organization
        self.user = user
        self.organization = organization

        # Create channel group name
        self.channel_group_name = f"user_notifications_{user.id}_{organization.id}"

        # Join channel group
        await self.channel_layer.group_add(
            self.channel_group_name,
            self.channel_name
        )

        await self.accept()

        logger.info(
            f"WebSocket connected: user={user.id}, organization={organization.id}, "
            f"channel={self.channel_group_name}"
        )

        # Send initial unread count
        unread_count = await self.get_unread_count()
        await self.send(text_data=json.dumps({
            'type': 'unread_count_update',
            'count': unread_count,
        }))

    async def disconnect(self, close_code):
        """Handle WebSocket disconnection."""
        if hasattr(self, 'channel_group_name'):
            await self.channel_layer.group_discard(
                self.channel_group_name,
                self.channel_name
            )

        logger.info(
            f"WebSocket disconnected: user={getattr(self, 'user', None)}, "
            f"close_code={close_code}"
        )

    async def receive(self, text_data):
        """Handle messages received from WebSocket."""
        try:
            data = json.loads(text_data)
            message_type = data.get('type')

            if message_type == 'ping':
                # Respond to ping with pong
                await self.send(text_data=json.dumps({
                    'type': 'pong',
                }))
        except json.JSONDecodeError:
            logger.error("Invalid JSON received from WebSocket")
        except Exception as e:
            logger.error(f"Error handling WebSocket message: {str(e)}")

    async def notification_message(self, event):
        """Send notification message to WebSocket."""
        notification = event['notification']
        await self.send(text_data=json.dumps({
            'type': 'notification',
            'notification': notification,
        }))

    async def notification_update(self, event):
        """Send notification update to WebSocket."""
        notification = event['notification']
        await self.send(text_data=json.dumps({
            'type': 'notification_update',
            'notification': notification,
        }))

    async def unread_count_update(self, event):
        """Send unread count update to WebSocket."""
        count = event['count']
        await self.send(text_data=json.dumps({
            'type': 'unread_count_update',
            'count': count,
        }))

    @database_sync_to_async
    def authenticate_user(self, token):
        """Authenticate user from JWT token."""
        try:
            # Decode token
            UntypedToken(token)
            decoded_data = jwt_decode(
                token, settings.SECRET_KEY, algorithms=["HS256"])
            user_id = decoded_data.get('user_id')

            if not user_id:
                return None

            # Get user
            user = User.objects.get(id=user_id, is_active=True)
            return user
        except (InvalidToken, TokenError, User.DoesNotExist) as e:
            logger.error(f"Authentication failed: {str(e)}")
            return None

    @database_sync_to_async
    def validate_organization_access(self, user, organization_id):
        """Validate user has access to organization."""
        from organizations.models import Organization
        from app_users.models.role_assignment import UserRoleAssignment
        from django.utils import timezone

        try:
            organization = Organization.objects.get(
                id=organization_id,
                is_active=True
            )
        except Organization.DoesNotExist:
            return None

        # Check user has active role assignment in organization
        has_access = UserRoleAssignment.objects.filter(
            user=user,
            organization=organization,
            is_active=True,
            start_date__lte=timezone.now()
        ).exclude(
            end_date__isnull=False,
            end_date__lte=timezone.now()
        ).exists()

        return organization if has_access else None

    @database_sync_to_async
    def get_unread_count(self):
        """Get unread notification count for user."""
        from notifications.models import Notification

        if not hasattr(self, 'user') or not hasattr(self, 'organization'):
            return 0

        return Notification.objects.filter(
            organization=self.organization,
            recipient=self.user,
            is_read=False
        ).count()
