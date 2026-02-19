"""
API views for feature flags.

This module provides DRF API views for exposing feature flag states
to frontend consumers. All flags are evaluated in the context of the
current request (user, organization) before being returned.
"""
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from feature_flags.serializers import FeatureFlagSerializer
from feature_flags.utils import get_all_flags_for_request


class FeatureFlagListView(APIView):
    """
    API view for listing all active feature flags for the current request context.

    Returns a list of feature flags with their evaluated active state based on:
    - Organization-level targeting (if applicable)
    - User-level flag targeting
    - Percentage-based rollout
    - Global flag state (everyone setting)

    Endpoint: GET /api/feature-flags/
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        """
        List all feature flags with their active state for the current user.

        Returns:
            Response: JSON array of feature flags with name and is_active fields
            Example: [{"name": "new_dashboard", "is_active": true}, ...]
        """
        # Get all flags evaluated for the current request context
        flags_dict = get_all_flags_for_request(request)

        # Convert dictionary to list of flag objects
        flags_list = [
            {'name': name, 'is_active': is_active}
            for name, is_active in flags_dict.items()
        ]

        # Serialize and return
        serializer = FeatureFlagSerializer(flags_list, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class FeatureFlagCheckView(APIView):
    """
    API view for checking a specific feature flag's state.

    Endpoint: GET /api/feature-flags/<flag_name>/
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, flag_name):
        """
        Check if a specific feature flag is active for the current user.

        Args:
            flag_name: The name of the flag to check

        Returns:
            Response: JSON object with name and is_active fields
            Example: {"name": "new_dashboard", "is_active": true}
        """
        from feature_flags.utils import org_flag_is_active

        is_active = org_flag_is_active(request, flag_name)

        serializer = FeatureFlagSerializer({
            'name': flag_name,
            'is_active': is_active
        })
        return Response(serializer.data, status=status.HTTP_200_OK)
