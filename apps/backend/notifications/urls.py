from django.urls import include, path
from .urls import notifications

urlpatterns = [
    path('', include(notifications.urlpatterns)),
]
