from django.contrib import admin
from .models import Contact


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ("first_name", "last_name", "email", "public_id", "created_at")
    search_fields = ("first_name", "last_name", "email")
    readonly_fields = ("public_id", "created_at", "updated_at")
