from django.contrib import admin
from .models import Company


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ["name", "owner", "industry", "size", "location", "is_favourite", "application_count"]
    list_filter = ["size", "is_favourite", "industry"]
    search_fields = ["name", "industry", "location"]
    readonly_fields = ["created_at", "updated_at"]
