from django.urls import path
from app_users.views import (
    PasswordResetRequestAPIView,
    PasswordResetConfirmAPIView,
    PasswordChangeAPIView,
    EmailConfirmationAPIView
)

urlpatterns = [
    # Authentication endpoints
    path('password/reset/', PasswordResetRequestAPIView.as_view(),
         name='password-reset-request'),
    path('password/reset/confirm/',
         PasswordResetConfirmAPIView.as_view(), name='password-reset-confirm'),
    path('password/change/', PasswordChangeAPIView.as_view(),
         name='password-change'),
    path('email/confirm/<str:uid>/<str:token>/',
         EmailConfirmationAPIView.as_view(), name='email-confirm'),
    path('email/verify/', EmailConfirmationAPIView.as_view(), name='email-verify'),
]
