from django.contrib import admin

from .models import Business


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    list_display = ("trading_name", "category", "area", "city", "location_accuracy", "owner")
    list_filter = ("category", "location_accuracy")
    search_fields = ("trading_name", "street", "area", "city")
    readonly_fields = ("physical_address", "created_at")