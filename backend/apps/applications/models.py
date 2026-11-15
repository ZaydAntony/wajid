from django.db import models
from apps.businesses.models import Business


class Application(models.Model):
    CATEGORIES = [
        ("food_processing", "Food processing"),
        ("restaurant", "Restaurant"),
        ("catering", "Catering kitchen"),
        ("butchery", "Butchery / Slaughterhouse"),
    ]
    STATUSES = [
        ("draft", "Draft"),
        ("submitted", "Submitted"),
        ("changes_requested", "Changes requested"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]

    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="applications")
    category = models.CharField(max_length=30, choices=CATEGORIES)
    status = models.CharField(max_length=20, choices=STATUSES, default="draft")
    form_data = models.JSONField(default=dict, blank=True)
    review_note = models.TextField(blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Document(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="documents")
    name = models.CharField(max_length=100)
    file = models.FileField(upload_to="applications/")
    uploaded_at = models.DateTimeField(auto_now_add=True)