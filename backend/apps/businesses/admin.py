from django.contrib import admin

from .geo import get_coordinates
from .models import Business


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    list_display = ("trading_name", "category", "business_status", "owner", "physical_address", "latitude", "longitude")
    list_editable = ("business_status",)
    list_filter = ("category", "business_status")
    list_select_related = ("owner",)
    search_fields = ("trading_name", "physical_address", "registration_no", "kra_pin")
    readonly_fields = ("latitude", "longitude", "created_at")

    def save_model(self, request, obj, form, change):
        if not change or "physical_address" in form.changed_data:
            coords = get_coordinates(obj.physical_address)
            if coords:
                obj.latitude, obj.longitude = coords
        super().save_model(request, obj, form, change)