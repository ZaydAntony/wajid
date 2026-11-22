from django.conf import settings
from django.db import models


class Business(models.Model):

    CATEGORY_CHOICES = [
        ("restaurant", "Restaurant"),
        ("catering_kitchen", "Catering Kitchen"),
        ("food_processing", "Food Processing"),
        ("butchery", "Butchery"),
        ("slaughterhouse", "Slaughterhouse"),
    ]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="businesses"
    )

    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)

    trading_name = models.CharField(max_length=200, blank=True)
    business_status = models.CharField(max_length=50, blank=True)
    registration_no = models.CharField(max_length=100, blank=True)
    kra_pin = models.CharField(max_length=30, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    postal_address = models.CharField(max_length=200, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    physical_address = models.CharField(max_length=300)
    country = models.CharField(max_length=60, default="Kenya")

    # Filled automatically from physical_address
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.trading_name 