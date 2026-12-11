from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .views import ReaderRegistrationView

app_name = "members"

urlpatterns = [
    path("register/", ReaderRegistrationView.as_view(), name="register"),
    path(
        "login/",
        LoginView.as_view(template_name="members/login.html"),
        name="login",
    ),
    path("logout/", LogoutView.as_view(), name="logout"),
]
