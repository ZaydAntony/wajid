from django.conf import settings
from django.db import models


class StatusEvent(models.Model):
    entity_type = models.CharField(max_length=30)  # "application" | "certificate"
    entity_id = models.PositiveBigIntegerField()
    from_status = models.CharField(max_length=30, blank=True)
    to_status = models.CharField(max_length=30)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)