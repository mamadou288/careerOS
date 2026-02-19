from django.urls import path
from app_users.views.mobile import (
    MobileDeviceRegisterAPIView,
    MobileDeviceUnregisterAPIView,
    MobileDeviceListAPIView
)

urlpatterns = [
    # Mobile device registration endpoints
    path('mobile/register-device/', MobileDeviceRegisterAPIView.as_view(),
         name='mobile-device-register'),
    path('mobile/unregister-device/', MobileDeviceUnregisterAPIView.as_view(),
         name='mobile-device-unregister'),
    path('mobile/devices/', MobileDeviceListAPIView.as_view(),
         name='mobile-device-list'),
]
