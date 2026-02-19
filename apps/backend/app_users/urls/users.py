from django.urls import path
from app_users.views import (
    UserListAPIView,
    UserDetailAPIView,
    UserRoleAssignAPIView,
    UserRoleRemoveAPIView,
    UserProfileAPIView,
    RegisterAPIView
)

urlpatterns = [
    # User endpoints
    path('users/', UserListAPIView.as_view(), name='user-list'),
    path('users/<uuid:pk>/', UserDetailAPIView.as_view(), name='user-detail'),
    path('users/<uuid:pk>/assign-role/',
         UserRoleAssignAPIView.as_view(), name='user-assign-role'),
    path('users/<uuid:pk>/remove-role/',
         UserRoleRemoveAPIView.as_view(), name='user-remove-role'),

    # User registration and profile
    path('register/', RegisterAPIView.as_view(), name='register'),
    path('profile/', UserProfileAPIView.as_view(), name='user-profile'),
]
