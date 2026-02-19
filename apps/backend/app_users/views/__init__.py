from app_users.views.user_views import (
    UserProfileAPIView,
    UserListAPIView,
    UserDetailAPIView,
    UserRoleAssignAPIView,
    UserRoleRemoveAPIView,
    RegisterAPIView
)
from app_users.views.role_views import (
    RoleListAPIView,
    RoleDetailAPIView,
    ResourcePermissionListAPIView,
    ResourcePermissionDetailAPIView,
    CheckPermissionAPIView,
    CheckRoleAPIView
)
from app_users.views.dashboard_views import AdminDashboardAPIView
from app_users.views.invitation_views import (
    InvitationListCreateAPIView,
    InvitationDetailAPIView,
    InvitationVerifyAPIView,
    InvitationRevokeAPIView,
    InvitationResendAPIView
)
from app_users.views.auth_views import (
    PasswordResetRequestAPIView,
    PasswordResetConfirmAPIView,
    PasswordChangeAPIView,
    EmailConfirmationAPIView
)
from app_users.views.mobile import (
    MobileDeviceRegisterAPIView,
    MobileDeviceUnregisterAPIView,
    MobileDeviceListAPIView
)

__all__ = [
    'UserProfileAPIView',
    'UserListAPIView',
    'UserDetailAPIView',
    'UserRoleAssignAPIView',
    'UserRoleRemoveAPIView',
    'RegisterAPIView',
    'RoleListAPIView',
    'RoleDetailAPIView',
    'ResourcePermissionListAPIView',
    'ResourcePermissionDetailAPIView',
    'AdminDashboardAPIView',
    'InvitationListCreateAPIView',
    'InvitationDetailAPIView',
    'InvitationVerifyAPIView',
    'InvitationRevokeAPIView',
    'InvitationResendAPIView',
    'CheckPermissionAPIView',
    'CheckRoleAPIView',
    'PasswordResetRequestAPIView',
    'PasswordResetConfirmAPIView',
    'PasswordChangeAPIView',
    'EmailConfirmationAPIView',
    'MobileDeviceRegisterAPIView',
    'MobileDeviceUnregisterAPIView',
    'MobileDeviceListAPIView'
]
