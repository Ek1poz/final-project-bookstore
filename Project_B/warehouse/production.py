# Production settings: DJANGO_SETTINGS_MODULE=<project>.production
import os

from .settings import *  # noqa: F401,F403

DEBUG = False
SECRET_KEY = os.environ["SECRET_KEY"]

# Turn these on when the site is served over HTTPS.
SECURE_SSL_REDIRECT = (
    os.getenv("SECURE_SSL_REDIRECT", "false").lower() == "true"
)
SESSION_COOKIE_SECURE = SECURE_SSL_REDIRECT
CSRF_COOKIE_SECURE = SECURE_SSL_REDIRECT
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_CONTENT_TYPE_NOSNIFF = True

# Project A calls the warehouse API over the private network (plain HTTP).
SECURE_REDIRECT_EXEMPT = [r"^api/", r"^health/$"]
