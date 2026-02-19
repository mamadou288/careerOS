from django.core.cache import cache
from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.utils import timezone


PERMISSION_CACHE_TIMEOUT = getattr(
    settings, 'PERMISSION_CACHE_TIMEOUT', 300)  # 5 minutes


def check_user_permission(user, organization, permission_type, resource_type, resource_id=None):
    """
    Check if a user has a specific permission in an organization context.

    Args:
        user: The user instance
        organization: The organization instance
        permission_type: Type of permission (view, create, edit, delete, manage)
        resource_type: The model class or ContentType
        resource_id: Optional specific resource instance ID

    Returns:
        bool: True if user has permission, False otherwise
    """
    # Superusers always have all permissions
    if user.is_superuser:
        return True

    # Build cache key
    if isinstance(resource_type, type):
        resource_name = resource_type.__name__.lower()
        content_type = ContentType.objects.get_for_model(resource_type)
    else:
        resource_name = resource_type.model.lower()
        content_type = resource_type

    cache_key_parts = [
        'perm',
        str(user.id),
        str(organization.id),
        permission_type,
        resource_name,
    ]
    if resource_id:
        cache_key_parts.append(str(resource_id))

    cache_key = ':'.join(cache_key_parts)

    # Check cache
    cached_result = cache.get(cache_key)
    if cached_result is not None:
        return cached_result

    # Check for 'manage' permission first (grants all permissions)
    has_manage = _check_permission_internal(
        user, organization, 'manage', content_type, resource_id
    )
    if has_manage:
        cache.set(cache_key, True, PERMISSION_CACHE_TIMEOUT)
        return True

    # Check specific permission type
    has_permission = _check_permission_internal(
        user, organization, permission_type, content_type, resource_id
    )

    # Cache the result
    cache.set(cache_key, has_permission, PERMISSION_CACHE_TIMEOUT)

    return has_permission


def _check_permission_internal(user, organization, permission_type, content_type, resource_id=None):
    """
    Internal function to check permissions without caching.

    Checks:
    1. User's role assignments in the organization
    2. Role permissions (including parent role permissions)
    3. Resource-specific permissions if resource_id is provided
    """
    from app_users.models.role_assignment import UserRoleAssignment
    from app_users.models.permission import ResourcePermission, RolePermission

    # Get active role assignments for user in organization
    role_assignments = UserRoleAssignment.objects.filter(
        user=user,
        organization=organization,
        is_active=True,
        start_date__lte=timezone.now()
    ).exclude(
        end_date__isnull=False,
        end_date__lte=timezone.now()
    ).select_related('role')

    if not role_assignments.exists():
        return False

    # Get all roles (including parent roles)
    roles = set()
    for assignment in role_assignments:
        roles.add(assignment.role)
        # Add parent roles recursively
        current_role = assignment.role
        while current_role.parent_role:
            roles.add(current_role.parent_role)
            current_role = current_role.parent_role

    # Check for matching permissions
    permission_codename = f"{permission_type}_{content_type.model.lower()}s"

    # First check for general permissions (resource_id is None)
    general_permissions = RolePermission.objects.filter(
        role__in=roles,
        permission__permission_type=permission_type,
        permission__content_type=content_type,
        permission__resource_id__isnull=True,
        organization=organization,
        is_active=True
    ).exclude(
        expires_at__isnull=False,
        expires_at__lte=timezone.now()
    )

    if general_permissions.exists():
        return True

    # If resource_id is provided, check for resource-specific permissions
    if resource_id:
        specific_permissions = RolePermission.objects.filter(
            role__in=roles,
            permission__permission_type=permission_type,
            permission__content_type=content_type,
            permission__resource_id=resource_id,
            organization=organization,
            is_active=True
        ).exclude(
            expires_at__isnull=False,
            expires_at__lte=timezone.now()
        )

        if specific_permissions.exists():
            return True

    return False


def clear_user_permission_cache(user, organization=None):
    """
    Clear permission cache for a user.

    Args:
        user: The user instance
        organization: Optional organization instance (clears all if None)
    """
    if organization:
        # Clear cache for specific organization
        cache_pattern = f'perm:{user.id}:{organization.id}:*'
        # Note: Django cache doesn't support pattern deletion directly
        # This would need to be implemented with Redis or similar
        # For now, we'll clear common permission types
        from django.contrib.contenttypes.models import ContentType
        for ct in ContentType.objects.all():
            for perm_type in ['view', 'create', 'edit', 'delete', 'manage']:
                cache_key = f'perm:{user.id}:{organization.id}:{perm_type}:{ct.model.lower()}s'
                cache.delete(cache_key)
    else:
        # Clear all permission caches for user (less efficient)
        # This would require iterating through all organizations
        pass
