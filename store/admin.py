from django.contrib import admin

from .models import Order, OrderItem, Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "stock")
    search_fields = ("name",)
    # the slug is filled automatically while typing the name
    prepopulated_fields = {"slug": ("name",)}


class OrderItemInline(admin.TabularInline):
    """Shows the items of an order inside the order page (read only)."""

    model = OrderItem
    extra = 0
    readonly_fields = ("product", "name", "price", "quantity")
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "total", "status", "created")
    list_filter = ("status",)
    inlines = [OrderItemInline]
