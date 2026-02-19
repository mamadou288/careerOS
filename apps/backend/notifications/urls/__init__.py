from django.urls import include, path
from . import notifications

urlpatterns = [
    path('', include(notifications.urlpatterns)),
]
