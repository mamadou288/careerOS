"""
Push notification utilities using Firebase Admin SDK.

This module provides functions for sending push notifications to mobile devices
using Firebase Cloud Messaging (FCM).
"""

import logging
from typing import Optional, Dict, Any, List

from django.conf import settings

logger = logging.getLogger(__name__)

# Firebase Admin SDK singleton
_firebase_app = None


def _get_firebase_app():
    """
    Initialize and return Firebase Admin SDK app instance.

    Uses a singleton pattern to avoid re-initializing the app.
    Returns None if Firebase is not configured.
    """
    global _firebase_app

    if _firebase_app is not None:
        return _firebase_app

    credentials_path = getattr(settings, 'FIREBASE_CREDENTIALS_PATH', '')
    project_id = getattr(settings, 'FIREBASE_PROJECT_ID', '')

    if not credentials_path:
        logger.warning('Firebase credentials path not configured')
        return None

    try:
        import firebase_admin
        from firebase_admin import credentials

        # Check if already initialized
        try:
            _firebase_app = firebase_admin.get_app()
            return _firebase_app
        except ValueError:
            # App not initialized yet
            pass

        cred = credentials.Certificate(credentials_path)
        _firebase_app = firebase_admin.initialize_app(
            cred,
            {'projectId': project_id} if project_id else None
        )
        logger.info('Firebase Admin SDK initialized successfully')
        return _firebase_app

    except ImportError:
        logger.error('firebase-admin package not installed')
        return None
    except Exception as e:
        logger.error(f'Failed to initialize Firebase Admin SDK: {e}')
        return None


def send_push_notification(
    token: str,
    title: str,
    body: str,
    data: Optional[Dict[str, str]] = None,
    image: Optional[str] = None,
) -> Optional[str]:
    """
    Send a push notification to a single device.

    Args:
        token: The FCM device token
        title: Notification title
        body: Notification body text
        data: Optional dictionary of custom data to send
        image: Optional URL of an image to display

    Returns:
        Message ID if successful, None otherwise
    """
    app = _get_firebase_app()
    if not app:
        logger.warning('Firebase not initialized, skipping push notification')
        return None

    try:
        from firebase_admin import messaging

        notification = messaging.Notification(
            title=title,
            body=body,
            image=image,
        )

        message = messaging.Message(
            notification=notification,
            data=data or {},
            token=token,
        )

        response = messaging.send(message)
        logger.info(f'Push notification sent successfully: {response}')
        return response

    except Exception as e:
        logger.error(f'Failed to send push notification: {e}')
        return None


def send_push_notification_batch(
    tokens: List[str],
    title: str,
    body: str,
    data: Optional[Dict[str, str]] = None,
    image: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Send push notifications to multiple devices.

    Args:
        tokens: List of FCM device tokens
        title: Notification title
        body: Notification body text
        data: Optional dictionary of custom data to send
        image: Optional URL of an image to display

    Returns:
        Dictionary with 'success_count', 'failure_count', and 'responses'
    """
    result = {
        'success_count': 0,
        'failure_count': 0,
        'responses': [],
    }

    app = _get_firebase_app()
    if not app:
        logger.warning('Firebase not initialized, skipping batch push notification')
        result['failure_count'] = len(tokens)
        return result

    if not tokens:
        return result

    try:
        from firebase_admin import messaging

        notification = messaging.Notification(
            title=title,
            body=body,
            image=image,
        )

        messages = [
            messaging.Message(
                notification=notification,
                data=data or {},
                token=token,
            )
            for token in tokens
        ]

        response = messaging.send_each(messages)
        result['success_count'] = response.success_count
        result['failure_count'] = response.failure_count
        result['responses'] = [
            {
                'success': r.success,
                'message_id': r.message_id if r.success else None,
                'error': str(r.exception) if not r.success else None,
            }
            for r in response.responses
        ]

        logger.info(
            f'Batch push notification sent: '
            f'{response.success_count} success, {response.failure_count} failures'
        )
        return result

    except Exception as e:
        logger.error(f'Failed to send batch push notification: {e}')
        result['failure_count'] = len(tokens)
        return result


def send_topic_notification(
    topic: str,
    title: str,
    body: str,
    data: Optional[Dict[str, str]] = None,
    image: Optional[str] = None,
) -> Optional[str]:
    """
    Send a push notification to all devices subscribed to a topic.

    Args:
        topic: The topic name (e.g., 'news', 'updates')
        title: Notification title
        body: Notification body text
        data: Optional dictionary of custom data to send
        image: Optional URL of an image to display

    Returns:
        Message ID if successful, None otherwise
    """
    app = _get_firebase_app()
    if not app:
        logger.warning('Firebase not initialized, skipping topic notification')
        return None

    try:
        from firebase_admin import messaging

        notification = messaging.Notification(
            title=title,
            body=body,
            image=image,
        )

        message = messaging.Message(
            notification=notification,
            data=data or {},
            topic=topic,
        )

        response = messaging.send(message)
        logger.info(f'Topic notification sent to "{topic}": {response}')
        return response

    except Exception as e:
        logger.error(f'Failed to send topic notification: {e}')
        return None
