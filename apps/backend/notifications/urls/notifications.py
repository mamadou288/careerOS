from django.urls import path
from notifications.views import (
    NotificationListAPIView,
    NotificationRetrieveUpdateDestroyAPIView,
    NotificationMarkReadAPIView,
    NotificationMarkUnreadAPIView,
    NotificationUnreadCountAPIView,
)

urlpatterns = [
    # List and create notifications
    path('notifications/', NotificationListAPIView.as_view(),
         name='notification-list'),

    # Retrieve, update, delete notification
    path('notifications/<uuid:pk>/',
         NotificationRetrieveUpdateDestroyAPIView.as_view(), name='notification-detail'),

    # Mark notification as read
    path('notifications/<uuid:pk>/mark-read/',
         NotificationMarkReadAPIView.as_view(), name='notification-mark-read'),

    # Mark notification as unread
    path('notifications/<uuid:pk>/mark-unread/',
         NotificationMarkUnreadAPIView.as_view(), name='notification-mark-unread'),

    # Get unread count
    path('notifications/unread-count/', NotificationUnreadCountAPIView.as_view(),
         name='notification-unread-count'),
]
