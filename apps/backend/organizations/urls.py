from django.urls import path, include
from rest_framework.routers import DefaultRouter

from organizations.views import ThemeViewSet

router = DefaultRouter()
router.register(r'organizations/themes', ThemeViewSet, basename='theme')

urlpatterns = [
    path('', include(router.urls)),
]
