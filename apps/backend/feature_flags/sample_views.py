"""
Sample views demonstrating feature flag usage in Django views.

This module provides example implementations showing how to use feature flags
to conditionally enable features in API endpoints. These patterns can be
copied and adapted for your own feature flag implementations.
"""
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from feature_flags.utils import org_flag_is_active


class SampleFeatureFlagView(APIView):
    """
    Sample API view demonstrating feature flag usage.

    This view shows how to check a feature flag and return different
    responses based on whether the flag is enabled for the current user
    and/or organization.

    Endpoint: GET /api/feature-flags/sample/
    """
    permission_classes = [permissions.IsAuthenticated]

    # The name of the feature flag this view uses
    SAMPLE_FLAG_NAME = 'sample_feature'

    def get(self, request):
        """
        Get sample data with feature flag demonstration.

        This endpoint demonstrates:
        1. Checking if a feature flag is active
        2. Returning different responses based on flag state
        3. Including flag state in the response for debugging

        Returns:
            Response: JSON object with feature state and conditional data
        """
        # Check if the sample feature flag is active for this request
        # This evaluates organization-level, user-level, and global flag settings
        is_feature_enabled = org_flag_is_active(request, self.SAMPLE_FLAG_NAME)

        # Base response data
        response_data = {
            'message': 'Feature flag sample endpoint',
            'feature_flag': self.SAMPLE_FLAG_NAME,
            'is_enabled': is_feature_enabled,
        }

        # Conditionally add data based on feature flag state
        if is_feature_enabled:
            # New feature behavior when flag is enabled
            response_data['feature_data'] = {
                'version': 'v2',
                'new_field': 'This data is only available when the feature flag is enabled',
                'enhanced_mode': True,
            }
        else:
            # Original behavior when flag is disabled
            response_data['feature_data'] = {
                'version': 'v1',
                'enhanced_mode': False,
            }

        return Response(response_data, status=status.HTTP_200_OK)


class ConditionalEndpointView(APIView):
    """
    Sample view that gates access based on a feature flag.

    This pattern is useful when you want to completely block access
    to an endpoint until a feature is ready for release.

    Endpoint: GET /api/feature-flags/sample/conditional/
    """
    permission_classes = [permissions.IsAuthenticated]

    REQUIRED_FLAG_NAME = 'beta_access'

    def get(self, request):
        """
        Get beta feature data if flag is enabled.

        Returns 403 Forbidden if the feature flag is not enabled for the user.

        Returns:
            Response: JSON object with beta feature data or error
        """
        # Check if user has access to this beta feature
        if not org_flag_is_active(request, self.REQUIRED_FLAG_NAME):
            return Response(
                {
                    'error': 'Feature not available',
                    'message': 'This feature is not yet available for your account.',
                    'feature_flag': self.REQUIRED_FLAG_NAME,
                },
                status=status.HTTP_403_FORBIDDEN
            )

        # Return beta feature data
        return Response({
            'message': 'Welcome to the beta!',
            'beta_features': [
                'Enhanced dashboard',
                'Advanced analytics',
                'Custom reports',
            ],
        }, status=status.HTTP_200_OK)


class MultiFeatureFlagView(APIView):
    """
    Sample view demonstrating multiple feature flag checks.

    This pattern shows how to check multiple flags and combine
    their states to create complex feature conditions.

    Endpoint: GET /api/feature-flags/sample/multi/
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        """
        Get data with multiple feature flags evaluated.

        Demonstrates checking several flags and building a response
        based on their combined states.

        Returns:
            Response: JSON object with multiple feature states
        """
        # Check multiple feature flags
        feature_states = {
            'new_dashboard': org_flag_is_active(request, 'new_dashboard'),
            'advanced_analytics': org_flag_is_active(request, 'advanced_analytics'),
            'dark_mode': org_flag_is_active(request, 'dark_mode'),
            'beta_access': org_flag_is_active(request, 'beta_access'),
        }

        # Build response based on feature states
        available_features = [
            name for name, enabled in feature_states.items() if enabled
        ]

        return Response({
            'user': request.user.email if hasattr(request.user, 'email') else str(request.user),
            'feature_states': feature_states,
            'available_features': available_features,
            'total_enabled': len(available_features),
        }, status=status.HTTP_200_OK)
