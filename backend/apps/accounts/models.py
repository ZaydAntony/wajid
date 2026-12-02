from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    BUSINESS = "business"
    INSPECTOR = "inspector"
    ADMIN = "admin"
    ROLES = [(BUSINESS, "Business"), (INSPECTOR, "Inspector"), (ADMIN, "Admin")]
    role = models.CharField(max_length=20, choices=ROLES, default=BUSINESS)
    phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.username