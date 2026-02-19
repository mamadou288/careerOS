import logging
from django.http import JsonResponse
from django.core.cache import cache
from django.utils import timezone
from django.conf import settings
from rest_framework_simplejwt import authentication

logger = logging.getLogger('security')

# Routes that require Organization-ID header
ROUTES_REQUIRING_ORGANIZATION_ID = [
    '/api/files/',
    '/api/invitations/',
    '/api/users/',
    '/api/roles/',
    '/api/notifications/',
]


class OrganizationMiddleware:
    """
    Middleware for tenant resolution in multi-tenant architecture.

    Responsibilities:
    - Validates JWT authentication
    - Extracts Organization-ID from request headers
    - Validates organization exists and is active
    - Checks user access to organization
    - Caches organization objects and access checks
    - Updates user last_active timestamp
    - Checks account lockout status
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def _get_client_ip(self, request):
        """Extract client IP, handling X-Forwarded-For headers."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR')

    def _check_rate_limit(self, request):
        """Check if the request exceeds rate limits."""
        client_ip = self._get_client_ip(request)
        cache_key = f'ratelimit:{client_ip}'

        requests = cache.get(cache_key, 0)
        # Rate limit check can be configured in settings
        max_requests = getattr(settings, 'API_RATE_LIMIT_PER_MINUTE', 100)

        if requests >= max_requests:
            return False

        cache.set(cache_key, requests + 1, 60)  # Reset after 1 minute
        return True

    def _check_user_access(self, user, organization):
        """
        Check if user has access to organization with caching.

        Args:
            user: The user instance
            organization: The organization instance

        Returns:
            bool: True if user has access, False otherwise
        """
        cache_key = f'organization_access:{user.id}:{organization.id}'
        has_access = cache.get(cache_key)

        if has_access is None:
            # Check if user has any active role assignments in the organization
            from app_users.models.role_assignment import UserRoleAssignment
            has_access = UserRoleAssignment.objects.filter(
                user=user,
                organization=organization,
                is_active=True,
                start_date__lte=timezone.now()
            ).exclude(
                end_date__isnull=False,
                end_date__lte=timezone.now()
            ).exists()

            # Cache the result for 5 minutes
            cache.set(cache_key, has_access, 300)

        return has_access

    def _get_user_organizations(self, user):
        """
        Get all active organizations for a user.

        Args:
            user: The user instance

        Returns:
            QuerySet: Organizations the user has role assignments in
        """
        from organizations.models import Organization
        from app_users.models.role_assignment import UserRoleAssignment

        return Organization.objects.filter(
            user_role_assignments__user=user,
            user_role_assignments__is_active=True,
            user_role_assignments__start_date__lte=timezone.now(),
            is_active=True
        ).exclude(
            user_role_assignments__end_date__isnull=False,
            user_role_assignments__end_date__lte=timezone.now()
        ).distinct()

    def __call__(self, request):
        # Skip middleware if route doesn't require organization
        if not any(request.path.startswith(route) for route in ROUTES_REQUIRING_ORGANIZATION_ID):
            return self.get_response(request)

        # Check rate limit
        if not self._check_rate_limit(request):
            return JsonResponse(
                {"detail": "Rate limit exceeded. Please try again later."},
                status=429
            )

        # Authenticate the user via JWT
        try:
            auth_result = authentication.JWTAuthentication().authenticate(request)
            if auth_result:
                request.user = auth_result[0]
            else:
                return JsonResponse(
                    {"detail": "Authentication credentials were not provided."},
                    status=401
                )
        except Exception as e:
            logger.warning(f"Authentication failed: {str(e)}")
            return JsonResponse(
                {"detail": "Authentication failed."},
                status=401
            )

        user = request.user

        # Check if user is authenticated
        if not user.is_authenticated:
            return JsonResponse(
                {"detail": "Authentication credentials were not provided."},
                status=401
            )

        # Check if user account is locked
        if hasattr(user, 'is_account_locked') and user.is_account_locked():
            return JsonResponse(
                {"detail": "Account is temporarily locked. Please try again later."},
                status=403
            )

        # Get organization ID from header
        organization_id = request.headers.get('Organization-ID')

        # Smart default: if user has exactly one active organization, use it
        if not organization_id:
            user_orgs = self._get_user_organizations(user)
            if user_orgs.count() == 1:
                organization_id = str(user_orgs.first().id)
            else:
                return JsonResponse(
                    {"detail": "Organization-ID header is required."},
                    status=400
                )

        # Get organization from cache or database
        from organizations.models import Organization

        cache_key = f'organization:{organization_id}'
        organization = cache.get(cache_key)

        if organization is None:
            try:
                organization = Organization.objects.get(
                    pk=organization_id, is_active=True)
                cache.set(cache_key, organization, 300)  # Cache for 5 minutes
            except Organization.DoesNotExist:
                return JsonResponse(
                    {"detail": "Organization not found or inactive."},
                    status=404
                )
            except ValueError:
                return JsonResponse(
                    {"detail": "Invalid Organization-ID format."},
                    status=400
                )

        # Check user's access to the organization
        if not self._check_user_access(user, organization):
            return JsonResponse(
                {"detail": "You do not have access to this organization."},
                status=403
            )

        # Attach the validated organization to the request
        request.organization = organization

        # Update user's last active timestamp
        if hasattr(user, 'update_last_active'):
            user.update_last_active()

        return self.get_response(request)
