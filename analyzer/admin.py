from django.contrib import admin
from .models import CustomUser, Job


@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ("email", "role", "is_verified", "is_staff")
    list_filter = ("role", "is_verified")
    search_fields = ("email",)


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ("title", "recruiter", "created_at")
    search_fields = ("title", "skills")
    list_filter = ("created_at",)
