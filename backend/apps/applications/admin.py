from django.contrib import admin
from .models import Application, Document


class DocumentInline(admin.TabularInline):
    model = Document
    extra = 0
    readonly_fields = ["uploaded_at"]


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ["id", "business", "category", "status", "submitted_at", "created_at"]
    list_filter = ["status", "category"]
    search_fields = ["business__name"]
    readonly_fields = ["submitted_at", "created_at"]
    inlines = [DocumentInline]