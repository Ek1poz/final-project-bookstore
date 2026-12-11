from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)

from .api import ProfileAPIView, RegisterAPIView

urlpatterns = [
    path("register-api/", RegisterAPIView.as_view(), name="register-api"),
    path("profile/", ProfileAPIView.as_view(), name="profile-api"),
    path("token/", TokenObtainPairView.as_view(), name="token"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("token/verify/", TokenVerifyView.as_view(), name="token_verify"),
]
