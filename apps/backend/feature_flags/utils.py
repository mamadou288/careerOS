"""
Utilities for feature flag evaluation with organization-level targeting.

This module provides wrapper functions around django-waffle to support
multi-tenant organization-level flag targeting in addition to the built-in
user-level and percentage-based targeting.

Precedence order (highest to lowest):
1. Organization-level explicit override
2. User-level flag targeting (waffle default)
3. Percentage-based rollout (waffle default)
4. Global flag state (everyone setting)
"""
from typing import Optional
import logging

from django.http import HttpRequest
from waffle import flag_is_active, get_waffle_flag_model


logger = logging.getLogger(__name__)


def get_user_organization(request: HttpRequest):
    """
    Get the organization from the request.

    Returns the organization object if available, None otherwise.
    Organization is typically set by the OrganizationMiddleware.
    """
    # First check if organization is set on the request by middleware
    if hasattr(request, 'organization') and request.organization:
        return request.organization

    # Fallback: get from authenticated user's role assignments
    if hasattr(request, 'user') and request.user.is_authenticated:
        user = request.user
        # Check for active role assignment
        if hasattr(user, 'role_assignments'):
            active_assignment = user.role_assignments.filter(
                is_active=True
            ).first()
            if active_assignment:
                return active_assignment.organization

    return None


def org_flag_is_active(request: HttpRequest, flag_name: str) -> bool:
    """
    Check if a feature flag is active for the current request with
    organization-level targeting support.

    This function wraps waffle's flag_is_active() to add organization-level
    targeting capabilities for multi-tenant applications.

    Args:
        request: The HTTP request object (required for waffle context)
        flag_name: The name of the flag to check

    Returns:
        bool: True if the flag is active, False otherwise

    Precedence (highest to lowest):
    1. Organization-level explicit override (via flag notes/metadata)
    2. User-level flag targeting (waffle built-in)
    3. Percentage-based rollout (waffle built-in)
    4. Global flag state (everyone setting)

    Example:
        >>> from feature_flags.utils import org_flag_is_active
        >>> if org_flag_is_active(request, 'new_dashboard'):
        ...     # Show new dashboard
        ...     pass
    """
    try:
        # Get the flag model
        Flag = get_waffle_flag_model()

        # Check if flag exists
        try:
            flag = Flag.objects.get(name=flag_name)
        except Flag.DoesNotExist:
            # Flag doesn't exist, return False (graceful degradation)
            logger.debug(f"Feature flag '{flag_name}' does not exist, returning False")
            return False

        # Check organization-level override
        organization = get_user_organization(request)
        if organization:
            # Check for organization-specific targeting
            # We use the flag's groups to support organization targeting
            # Organizations can be added to waffle groups for bulk targeting
            org_override = _check_organization_override(flag, organization)
            if org_override is not None:
                return org_override

        # Fall back to waffle's built-in flag evaluation
        # This handles: user targeting, percentage rollout, everyone setting
        return flag_is_active(request, flag_name)

    except Exception as e:
        logger.warning(
            f"Error checking feature flag '{flag_name}': {e}. "
            "Returning False for safety."
        )
        return False


def _check_organization_override(flag, organization) -> Optional[bool]:
    """
    Check for organization-specific flag overrides.

    This function checks if the organization has an explicit override
    for the given flag. Organizations can be targeted via waffle groups.

    Args:
        flag: The waffle Flag instance
        organization: The Organization instance

    Returns:
        bool | None: True/False if override exists, None if no override
    """
    # Check if organization belongs to any groups that have this flag
    # Waffle supports group-based targeting out of the box
    if hasattr(organization, 'waffle_groups'):
        org_groups = organization.waffle_groups.all()
        if flag.groups.filter(pk__in=org_groups.values_list('pk', flat=True)).exists():
            return True

    # Check flag notes for organization-specific targeting
    # Format in notes: "org:<org_id>:enabled" or "org:<org_id>:disabled"
    if flag.note:
        org_target = f"org:{organization.id}:"
        if org_target in flag.note:
            if f"{org_target}enabled" in flag.note:
                return True
            elif f"{org_target}disabled" in flag.note:
                return False

    # No organization-specific override found
    return None


def flag_is_active_for_user(user, flag_name: str) -> bool:
    """
    Check if a feature flag is active for a specific user.

    This is useful for background tasks or contexts where you don't have
    a request object but do have a user.

    Args:
        user: The user object to check the flag for
        flag_name: The name of the flag to check

    Returns:
        bool: True if the flag is active for the user, False otherwise
    """
    try:
        Flag = get_waffle_flag_model()

        try:
            flag = Flag.objects.get(name=flag_name)
        except Flag.DoesNotExist:
            logger.debug(f"Feature flag '{flag_name}' does not exist, returning False")
            return False

        # Check if user is explicitly in the flag's users
        if flag.users.filter(pk=user.pk).exists():
            return True

        # Check if user belongs to any groups with this flag
        if hasattr(user, 'groups'):
            user_groups = user.groups.all()
            if flag.groups.filter(pk__in=user_groups.values_list('pk', flat=True)).exists():
                return True

        # Check 'everyone' setting
        if flag.everyone is True:
            return True
        if flag.everyone is False:
            return False

        # Check percentage (requires user pk for consistent hashing)
        if flag.percent is not None and flag.percent > 0:
            # Calculate if user is in percentage
            # Waffle uses user pk for consistent assignment
            if user.pk:
                import hashlib
                hasher = hashlib.md5()
                hasher.update(f"{flag_name}:{user.pk}".encode('utf-8'))
                value = int(hasher.hexdigest()[:8], 16)
                if value % 100 < flag.percent:
                    return True

        return False

    except Exception as e:
        logger.warning(
            f"Error checking feature flag '{flag_name}' for user: {e}. "
            "Returning False for safety."
        )
        return False


def get_all_flags_for_request(request: HttpRequest) -> dict:
    """
    Get all feature flags and their states for the current request.

    This is useful for the API endpoint that returns all flags to the frontend.

    Args:
        request: The HTTP request object

    Returns:
        dict: A dictionary mapping flag names to their active state
    """
    Flag = get_waffle_flag_model()
    flags = Flag.objects.filter(superusers=False)  # Exclude superuser-only flags

    result = {}
    for flag in flags:
        result[flag.name] = org_flag_is_active(request, flag.name)

    return result
