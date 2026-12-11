from django.contrib.auth.models import AbstractUser
from django.db import models


class WarehouseUser(AbstractUser):
    employee_code = models.CharField(max_length=32, unique=True, blank=True)
    department = models.CharField(max_length=64, blank=True)
