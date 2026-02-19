from django.urls import include, path
from . import auth, users, roles, invitations, admin, mobile

urlpatterns = [
    path('', include(auth.urlpatterns)),
    path('', include(users.urlpatterns)),
    path('', include(roles.urlpatterns)),
    path('', include(invitations.urlpatterns)),
    path('', include(admin.urlpatterns)),
    path('', include(mobile.urlpatterns)),
]
