from django.urls import path
from app_users.views import (
    RoleListAPIView,
    RoleDetailAPIView,
    ResourcePermissionListAPIView,
    ResourcePermissionDetailAPIView,
    CheckPermissionAPIView,
    CheckRoleAPIView
)

urlpatterns = [
    # Role endpoints - read-only
    path('roles/', RoleListAPIView.as_view(), name='role-list'),
    path('roles/<uuid:pk>/', RoleDetailAPIView.as_view(), name='role-detail'),

    # Resource Permission endpoints - read-only
    path('resource-permissions/', ResourcePermissionListAPIView.as_view(),
         name='resource-permission-list'),
    path('resource-permissions/<uuid:pk>/',
         ResourcePermissionDetailAPIView.as_view(), name='resource-permission-detail'),

    # Permission and role checking
    path('check-permission/', CheckPermissionAPIView.as_view(),
         name='check-permission'),
    path('check-role/', CheckRoleAPIView.as_view(), name='check-role'),
]
