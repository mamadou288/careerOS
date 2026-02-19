"""
URL configuration for app project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)

# Social authentication views
from django.conf import settings
from django.shortcuts import redirect
from django.views import View
from dj_rest_auth.registration.views import SocialLoginView
from allauth.socialaccount.providers.google.views import GoogleOAuth2Adapter
from allauth.socialaccount.providers.github.views import GitHubOAuth2Adapter
from allauth.socialaccount.providers.microsoft.views import MicrosoftGraphOAuth2Adapter
from allauth.socialaccount.providers.oauth2.client import OAuth2Client


class SocialLoginRedirectView(View):
    """
    Base view for social login that handles both flows:
    - GET: Redirects to allauth OAuth initiation URL (backend-initiated flow)
    - POST: Accepts access_token for direct authentication (frontend-initiated flow)
    """
    provider = None
    adapter_class = None
    callback_url = None
    client_class = OAuth2Client

    def get(self, request, *args, **kwargs):
        """Redirect to allauth OAuth initiation URL."""
        return redirect(f'/accounts/{self.provider}/login/')

    def post(self, request, *args, **kwargs):
        """Handle POST with access_token for frontend-initiated OAuth."""
        # Create a SocialLoginView instance and delegate to it
        view = type(
            'DynamicSocialLoginView',
            (SocialLoginView,),
            {
                'adapter_class': self.adapter_class,
                'callback_url': self.callback_url,
                'client_class': self.client_class,
            }
        )
        return view.as_view()(request, *args, **kwargs)


class GoogleLogin(SocialLoginRedirectView):
    """Google OAuth2 login view for REST API."""
    provider = 'google'
    adapter_class = GoogleOAuth2Adapter
    callback_url = getattr(
        settings,
        'SOCIALACCOUNT_GOOGLE_CALLBACK_URL',
        'http://localhost:8000/accounts/google/login/callback/'
    )


class GitHubLogin(SocialLoginRedirectView):
    """GitHub OAuth2 login view for REST API."""
    provider = 'github'
    adapter_class = GitHubOAuth2Adapter
    callback_url = getattr(
        settings,
        'SOCIALACCOUNT_GITHUB_CALLBACK_URL',
        'http://localhost:8000/accounts/github/login/callback/'
    )


class MicrosoftLogin(SocialLoginRedirectView):
    """Microsoft OAuth2 login view for REST API."""
    provider = 'microsoft'
    adapter_class = MicrosoftGraphOAuth2Adapter
    callback_url = getattr(
        settings,
        'SOCIALACCOUNT_MICROSOFT_CALLBACK_URL',
        'http://localhost:8000/accounts/microsoft/login/callback/'
    )


urlpatterns = [
    path('admin/', admin.site.urls),

    # JWT Authentication
    path('api/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/token/verify/', TokenVerifyView.as_view(), name='token_verify'),

    # Allauth URLs (required for OAuth callbacks)
    path('accounts/', include('allauth.urls')),

    # dj-rest-auth endpoints (provides REST API for auth)
    path('dj-rest-auth/', include('dj_rest_auth.urls')),
    path('dj-rest-auth/registration/', include('dj_rest_auth.registration.urls')),

    # Social authentication endpoints
    path('dj-rest-auth/google/', GoogleLogin.as_view(), name='google_login'),
    path('dj-rest-auth/github/', GitHubLogin.as_view(), name='github_login'),
    path('dj-rest-auth/microsoft/', MicrosoftLogin.as_view(), name='microsoft_login'),

    # App URLs
    path('api/', include('app_users.urls')),
    path('api/', include('organizations.urls')),
    path('api/', include('files.urls')),
    path('api/', include('notifications.urls')),
    path('api/', include('core.urls')),
    path('api/', include('feature_flags.urls')),

    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]