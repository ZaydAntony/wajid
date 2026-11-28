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

    ACCURACY_CHOICES = [
        ("pinned", "Pinned on map"),
        ("street", "Street match"),
        ("area", "Area only"),
        ("none", "No location"),
    ]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="businesses"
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

    # Address typed by the owner
    street = models.CharField(max_length=200, blank=True)
    building = models.CharField(max_length=200, blank=True)
    area = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    county = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=60, default="Kenya")
    location_description = models.TextField(blank=True)

    # Built from the address parts when saving
    physical_address = models.CharField(max_length=400, blank=True, editable=False)

    # Filled in by the server, never typed by the owner
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    location_accuracy = models.CharField(max_length=10, choices=ACCURACY_CHOICES, default="none")

    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        parts = [self.building, self.street, self.area, self.city, self.county, self.country]
        unique_parts = []
        for part in parts:
            if part and part not in unique_parts:   # skip blanks and repeats
                unique_parts.append(part)
        self.physical_address = ", ".join(unique_parts)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.trading_name 