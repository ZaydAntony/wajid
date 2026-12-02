from django.contrib import admin
from .models import Finding, Inspection


class FindingInline(admin.TabularInline):
    model = Finding
    extra = 0
    readonly_fields = ["created_at"]


@admin.register(Inspection)
class InspectionAdmin(admin.ModelAdmin):
    list_display = ["id", "application", "inspection_type", "status", "result", "scheduled_date"]
    list_filter = ["status", "result", "inspection_type"]
    search_fields = ["application__business__name"]
    filter_horizontal = ["inspectors"]
    readonly_fields = ["completed_at", "created_at"]
    inlines = [FindingInline]