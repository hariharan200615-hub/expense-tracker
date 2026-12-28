from django.contrib.auth import views as auth
from django.urls import path
from tracker import views

urlpatterns = [
    path("", views.landing, name="landing"),
    path("dashboard/", views.home, name="home"),
    path("delete/<int:pk>/", views.delete, name="delete"),
    path("settings/", views.preferences, name="settings"),
    path("password/", auth.PasswordChangeView.as_view(template_name="password.html", success_url="/settings/"), name="password"),
    path("about/", views.about, name="about"),
    path("bills/", views.bills, name="bills"),
    path("bills/<int:pk>/pay/", views.pay, name="pay"),
    path("report/", views.report, name="report"),
    path("diagrams/", views.diagrams, name="diagrams"),
    path("export/", views.export, name="export"),
    path("signup/", views.signup, name="signup"),
    path("login/", auth.LoginView.as_view(), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
]
