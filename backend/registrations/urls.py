from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    AdminListView,
    AdminLoginView,
    AdminLookupView,
    ProceedView,
    RegisterView,
    WelcomePackView,
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("admin/login/", AdminLoginView.as_view(), name="admin-login"),
    path("admin/refresh/", TokenRefreshView.as_view(), name="admin-refresh"),
    path("admin/lookup/", AdminLookupView.as_view(), name="admin-lookup"),
    path("admin/registrations/", AdminListView.as_view(), name="admin-registrations"),
    path(
        "admin/registrations/<int:pk>/welcome-pack/",
        WelcomePackView.as_view(),
        name="admin-welcome-pack",
    ),
    path(
        "admin/registrations/<int:pk>/proceed/",
        ProceedView.as_view(),
        name="admin-proceed",
    ),
]
