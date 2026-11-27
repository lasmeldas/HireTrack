from django.contrib import admin
from django.contrib.auth import get_user_model

User = get_user_model()


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ["email", "username", "get_full_name", "target_role", "is_open_to_work", "date_joined"]
    list_filter = ["is_open_to_work", "is_staff", "is_active"]
    search_fields = ["email", "username", "first_name", "last_name"]
    readonly_fields = ["date_joined", "created_at", "updated_at", "last_login"]
    fieldsets = (
        ("Account", {"fields": ("email", "username", "password")}),
        ("Personal Info", {"fields": ("first_name", "last_name", "bio", "location")}),
        ("Links", {"fields": ("linkedin_url", "github_url")}),
        ("Job Preferences", {"fields": ("target_role", "target_salary_min", "target_salary_max", "is_open_to_work")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Timestamps", {"fields": ("date_joined", "last_login", "created_at", "updated_at")}),
    )
