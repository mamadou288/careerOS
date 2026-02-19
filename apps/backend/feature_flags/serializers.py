"""
Serializers for feature flags API responses.

This module provides DRF serializers for exposing feature flag states
to the frontend API consumers.
"""
from rest_framework import serializers


class FeatureFlagSerializer(serializers.Serializer):
    """
    Serializer for feature flag responses.

    This serializer represents the evaluated state of a feature flag
    for a specific request/user context. It does not map directly to
    the waffle Flag model, but rather to the computed active state.

    Attributes:
        name: The unique identifier/name of the feature flag
        is_active: Whether the flag is active for the current context
    """
    name = serializers.CharField(
        help_text="The unique name of the feature flag"
    )
    is_active = serializers.BooleanField(
        help_text="Whether the flag is active for the current user/organization"
    )


class FeatureFlagListSerializer(serializers.Serializer):
    """
    Serializer for a list of feature flags.

    Used when returning all available feature flags for the current context.
    """
    flags = FeatureFlagSerializer(many=True)
