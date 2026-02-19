from rest_framework import permissions
from app_users.utils.permissions import check_user_permission


class DynamicResourcePermission(permissions.BasePermission):
    """
    Permission class that automatically maps HTTP methods to permission types
    and checks if the user has the required permission for the resource type.

    Usage:
        class MyViewSet(viewsets.ModelViewSet):
            permission_classes = [IsAuthenticated, DynamicResourcePermission]
            resource_type = MyModel  # Must specify the model class
    """

    method_permission_map = {
        'GET': 'view',
        'POST': 'create',
        'PUT': 'edit',
        'PATCH': 'edit',
        'DELETE': 'delete',
    }

    def has_permission(self, request, view):
        # Superusers always have all permissions
        if request.user.is_superuser:
            return True

        # Anonymous users are denied
        if not request.user.is_authenticated:
            return False

        # Check if view has resource_type attribute
        if not hasattr(view, 'resource_type'):
            # If no resource_type is specified, deny access
            return False

        # Get permission type from HTTP method
        permission_type = self.method_permission_map.get(request.method)
        if not permission_type:
            # Unknown method, deny access
            return False

        # Get organization from request (set by middleware)
        if not hasattr(request, 'organization'):
            # If organization is not set, deny access
            return False

        organization = request.organization

        # Get resource type
        resource_type = view.resource_type

        # Get resource ID if available (for detail views)
        resource_id = None
        if hasattr(view, 'get_object'):
            try:
                obj = view.get_object()
                if obj:
                    resource_id = obj.pk
            except:
                pass

        # Check permission
        return check_user_permission(
            user=request.user,
            organization=organization,
            permission_type=permission_type,
            resource_type=resource_type,
            resource_id=resource_id
        )

    def has_object_permission(self, request, view, obj):
        """
        Check permission for a specific object instance.
        This is called by DRF for detail views.
        """
        # Superusers always have all permissions
        if request.user.is_superuser:
            return True

        # Anonymous users are denied
        if not request.user.is_authenticated:
            return False

        # Check if view has resource_type attribute
        if not hasattr(view, 'resource_type'):
            return False

        # Get permission type from HTTP method
        permission_type = self.method_permission_map.get(request.method)
        if not permission_type:
            return False

        # Get organization from request
        if not hasattr(request, 'organization'):
            return False

        organization = request.organization
        resource_type = view.resource_type

        # Check permission for this specific object
        return check_user_permission(
            user=request.user,
            organization=organization,
            permission_type=permission_type,
            resource_type=resource_type,
            resource_id=obj.pk
        )


class HasPermission(permissions.BasePermission):
    """
    Custom permission to check if the user has a specific permission.
    The permission required should be set as an attribute on the view.

    NOTE: This requires organization context from the request (set by OrganizationMiddleware).
    For resource-based permissions, prefer using DynamicResourcePermission.
    """

    def has_permission(self, request, view):
        # Superusers have all permissions
        if request.user.is_superuser:
            return True

        # Anonymous users are denied
        if not request.user.is_authenticated:
            return False

        # Check if the view has a permission_required attribute
        if not hasattr(view, 'permission_required'):
            return False

        # Get organization from request (set by middleware)
        organization = getattr(request, 'organization', None)
        if not organization:
            # Organization context is required for multi-tenant permissions
            return False

        try:
            return request.user.has_permission(
                view.permission_required,
                organization=organization
            )
        except ValueError:
            # If has_permission raises ValueError (missing organization), deny access
            return False


class HasRole(permissions.BasePermission):
    """
    Custom permission to check if the user has a specific role.
    The role required should be set as an attribute on the view.

    NOTE: This requires organization context from the request (set by OrganizationMiddleware).
    """

    def has_permission(self, request, view):
        # Superusers have all roles
        if request.user.is_superuser:
            return True

        # Anonymous users are denied
        if not request.user.is_authenticated:
            return False

        # Check if the view has a role_required attribute
        if not hasattr(view, 'role_required'):
            return False

        # Get organization from request (set by middleware)
        # Organization is optional for role checks (backward compatibility)
        organization = getattr(request, 'organization', None)

        return request.user.has_role(view.role_required, organization=organization)


class IsSuperUser(permissions.BasePermission):
    """
    Custom permission to check if the user is a superuser.
    This is a simple utility class for views that require superuser access.
    """

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_superuser
