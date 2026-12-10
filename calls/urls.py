from django.contrib.auth import views as auth_views
from django.urls import path

from .views import (
    DashboardDataView,
    DistrictListView,
    ForecastView,
    KpiSummaryView,
    dashboard_page,
)

urlpatterns = [
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="calls/login.html",
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("", dashboard_page, name="dashboard"),
    path("api/districts/", DistrictListView.as_view(), name="api-districts"),
    path("api/kpis/", KpiSummaryView.as_view(), name="api-kpis"),
    path("api/dashboard/", DashboardDataView.as_view(), name="api-dashboard"),
    path("api/forecast/", ForecastView.as_view(), name="api-forecast"),
]
