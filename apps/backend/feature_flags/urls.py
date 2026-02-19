from django.urls import path
from feature_flags.views import (
    FeatureFlagListView,
    FeatureFlagCheckView,
)
from feature_flags.sample_views import (
    SampleFeatureFlagView,
    ConditionalEndpointView,
    MultiFeatureFlagView,
)

app_name = 'feature_flags'

urlpatterns = [
    # Feature flag list endpoint
    path('feature-flags/', FeatureFlagListView.as_view(), name='feature-flag-list'),

    # Sample endpoints demonstrating feature flag usage
    # NOTE: These must come BEFORE the dynamic <str:flag_name>/ catch-all route
    path('feature-flags/sample/', SampleFeatureFlagView.as_view(), name='sample-feature-flag'),
    path('feature-flags/sample/conditional/', ConditionalEndpointView.as_view(), name='sample-conditional'),
    path('feature-flags/sample/multi/', MultiFeatureFlagView.as_view(), name='sample-multi'),

    # Dynamic feature flag check endpoint (catch-all, must be last)
    path('feature-flags/<str:flag_name>/', FeatureFlagCheckView.as_view(), name='feature-flag-check'),
]
