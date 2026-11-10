from django.conf import settings
from django.db import models


class Business(models.Model):
    RESTAURANT, CATERING, PROCESSING = "restaurant", "catering_kitchen", "food_processing"
    BUTCHERY, SLAUGHTERHOUSE = "butchery", "slaughterhouse"
    CATEGORIES = [
        (RESTAURANT, "Restaurant"),
        (CATERING, "Catering kitchen"),
        (PROCESSING, "Food processing"),
        (BUTCHERY, "Butchery"),
        (SLAUGHTERHOUSE, "Slaughterhouse"),
    ]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="businesses")
    category = models.CharField(max_length=30, choices=CATEGORIES)

    legal_name = models.CharField(max_length=200)
    trading_name = models.CharField(max_length=200, blank=True)
    business_status = models.CharField(max_length=50, blank=True)   # Ltd, partnership...
    registration_no = models.CharField(max_length=100, blank=True)  # licence no. for butchery
    kra_pin = models.CharField(max_length=30, blank=True)

    postal_address = models.CharField(max_length=200, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    physical_address = models.CharField(max_length=300)
    country = models.CharField(max_length=60, default="Kenya")

    phone = models.CharField(max_length=30, blank=True)
    mobile = models.CharField(max_length=30, blank=True)
    fax = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)

    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)