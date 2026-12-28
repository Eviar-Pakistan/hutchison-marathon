from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .ops_views import (
    OpsCertificatePreviewView,
    OpsCertificateStartView,
    OpsJobDetailView,
    OpsJobRetryFailedView,
    OpsReminderPreviewView,
    OpsReminderStartView,
    OpsSummaryView,
)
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
    path("ops/summary/", OpsSummaryView.as_view(), name="ops-summary"),
    path(
        "ops/reminders/start/",
        OpsReminderStartView.as_view(),
        name="ops-reminders-start",
    ),
    path(
        "ops/reminders/preview/",
        OpsReminderPreviewView.as_view(),
        name="ops-reminders-preview",
    ),
    path(
        "ops/certificates/start/",
        OpsCertificateStartView.as_view(),
        name="ops-certificates-start",
    ),
    path(
        "ops/certificates/preview/",
        OpsCertificatePreviewView.as_view(),
        name="ops-certificates-preview",
    ),
    path("ops/jobs/<int:job_id>/", OpsJobDetailView.as_view(), name="ops-job-detail"),
    path(
        "ops/jobs/<int:job_id>/retry-failed/",
        OpsJobRetryFailedView.as_view(),
        name="ops-job-retry-failed",
    ),
]
