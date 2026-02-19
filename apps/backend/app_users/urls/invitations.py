from django.urls import path
from app_users.views import (
    InvitationListCreateAPIView,
    InvitationDetailAPIView,
    InvitationVerifyAPIView,
    InvitationRevokeAPIView,
    InvitationResendAPIView
)

urlpatterns = [
    # Invitation endpoints
    path('invitations/', InvitationListCreateAPIView.as_view(),
         name='invitation-list-create'),
    path('invitations/<uuid:pk>/',
         InvitationDetailAPIView.as_view(), name='invitation-detail'),
    path('invitations/verify/',
         InvitationVerifyAPIView.as_view(), name='invitation-verify'),
    path('invitations/<uuid:pk>/revoke/',
         InvitationRevokeAPIView.as_view(), name='invitation-revoke'),
    path('invitations/<uuid:pk>/resend/',
         InvitationResendAPIView.as_view(), name='invitation-resend'),
]
