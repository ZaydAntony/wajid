from django.conf import settings
from django.db import models
from apps.applications.models import Application

class Inspection(models.Model):
    TYPES = [
        ("initial", "Initial"),
        ("follow_up", "Follow-up"),
        ("annual", "Annual"),
    ]
    STATUSES = [
        ("scheduled", "Scheduled"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]
    RESULTS = [
        ("pending", "Pending"),
        ("compliant", "Compliant"),
        ("non_compliant", "Non-compliant"),
    ]
    
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="inspections")
    inspection_type = models.CharField(max_length=20, choices=TYPES, default="initial")
    status = models.CharField(max_length=20, choices=STATUSES, default="scheduled")
    scheduled_date = models.DateField()
    inspectors = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="inspections")
    result = models.CharField(max_length=20, choices=RESULTS, default="pending")
    report_notes = models.TextField(blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.application

class Finding(models.Model):
    SEVERITIES = [("minor", "Minor"), ("major", "Major")]
    inspection = models.ForeignKey(Inspection, on_delete=models.CASCADE, related_name="findings")
    description = models.TextField()
    severity = models.CharField(max_length=10, choices=SEVERITIES)
    created_at = models.DateTimeField(auto_now_add=True)