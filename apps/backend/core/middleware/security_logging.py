import logging
import time
from django.conf import settings

logger = logging.getLogger('security')

# Configuration
SECURITY_LOG_EXCLUDED_PATHS = getattr(
    settings,
    'SECURITY_LOG_EXCLUDED_PATHS',
    ['/api/health/', '/api/metrics/']
)
SECURITY_LOG_SENSITIVE_PATHS = getattr(
    settings,
    'SECURITY_LOG_SENSITIVE_PATHS',
    ['/api/auth/login/', '/api/auth/password/']
)
SECURITY_LOG_STATUS_CODES = getattr(
    settings, 'SECURITY_LOG_STATUS_CODES', True)
SECURITY_LOG_RESPONSE_TIME = getattr(
    settings, 'SECURITY_LOG_RESPONSE_TIME', True)
SECURITY_LOG_DEFAULT_LEVEL = getattr(
    settings, 'SECURITY_LOG_DEFAULT_LEVEL', 'INFO')


class SecurityLoggingMiddleware:
    """
    Middleware for logging security-related API requests.

    Logs:
    - Request path and method
    - Client IP (handles X-Forwarded-For headers)
    - User ID (if authenticated)
    - Organization ID (if available)
    - Response status codes
    - Response times
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def _get_client_ip(self, request):
        """Extract client IP, handling X-Forwarded-For headers."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR')

    def _should_log(self, path):
        """Check if the path should be logged."""
        # Skip excluded paths
        for excluded_path in SECURITY_LOG_EXCLUDED_PATHS:
            if path.startswith(excluded_path):
                return False
        return True

    def _get_log_level(self, path, status_code):
        """Determine the appropriate log level for the request."""
        # WARNING for sensitive paths or error responses
        if any(path.startswith(sensitive) for sensitive in SECURITY_LOG_SENSITIVE_PATHS):
            return 'WARNING'
        if status_code >= 400:
            return 'WARNING'
        return SECURITY_LOG_DEFAULT_LEVEL

    def __call__(self, request):
        # Skip logging for excluded paths
        if not self._should_log(request.path):
            return self.get_response(request)

        # Start timing
        start_time = time.time()

        # Process request
        response = self.get_response(request)

        # Calculate response time
        response_time = None
        if SECURITY_LOG_RESPONSE_TIME:
            response_time = (time.time() - start_time) * \
                1000  # Convert to milliseconds

        # Get client IP
        client_ip = self._get_client_ip(request)

        # Get user ID
        user_id = None
        if hasattr(request, 'user') and request.user.is_authenticated:
            user_id = str(request.user.id)

        # Get organization ID
        organization_id = None
        if hasattr(request, 'organization'):
            organization_id = str(request.organization.id)

        # Determine log level
        log_level = self._get_log_level(request.path, response.status_code)

        # Build log message
        log_data = {
            'path': request.path,
            'method': request.method,
            'ip': client_ip,
            'status_code': response.status_code if SECURITY_LOG_STATUS_CODES else None,
            'response_time_ms': response_time,
            'user_id': user_id,
            'organization_id': organization_id,
        }

        # Remove None values
        log_data = {k: v for k, v in log_data.items() if v is not None}

        # Log the request
        log_message = (
            f"{request.method} {request.path} | "
            f"IP: {client_ip} | "
            f"Status: {response.status_code} | "
        )
        if user_id:
            log_message += f"User: {user_id} | "
        if organization_id:
            log_message += f"Organization: {organization_id} | "
        if response_time:
            log_message += f"Time: {response_time:.2f}ms"

        if log_level == 'WARNING':
            logger.warning(log_message, extra=log_data)
        else:
            logger.info(log_message, extra=log_data)

        return response
