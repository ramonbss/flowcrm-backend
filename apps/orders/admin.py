from django.contrib import admin
from .models import Order, LineItem


class LineItemInline(admin.TabularInline):
    model = LineItem
    extra = 1


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("public_id", "contact", "status", "total_amount", "created_at")
    list_filter = ("status",)
    search_fields = ("contact__first_name", "contact__last_name", "contact__email")
    readonly_fields = ("public_id", "created_at", "updated_at")
    inlines = [LineItemInline]


@admin.register(LineItem)
class LineItemAdmin(admin.ModelAdmin):
    list_display = ("public_id", "order", "description", "quantity", "unit_price")
    search_fields = ("description", "order__public_id")
    readonly_fields = ("public_id", "created_at", "updated_at")
