from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    AppUser,
    Category,
    Manufacturer,
    Order,
    OrderItem,
    PickupPoint,
    Product,
    ProductStock,
    Role,
    Size,
    Supplier,
)


@admin.register(AppUser)
class AppUserAdmin(UserAdmin):
    model = AppUser
    list_display = ("login", "full_name", "role", "is_staff", "is_active")
    list_filter = ("role", "is_staff", "is_active")
    ordering = ("login",)
    search_fields = ("login", "full_name")
    fieldsets = (
        (None, {"fields": ("login", "password")}),
        ("Личные данные", {"fields": ("full_name", "role")}),
        (
            "Права",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Даты", {"fields": ("last_login",)}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "login",
                    "full_name",
                    "role",
                    "password1",
                    "password2",
                    "is_staff",
                    "is_superuser",
                    "is_active",
                ),
            },
        ),
    )


class ProductStockInline(admin.TabularInline):
    model = ProductStock
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("article", "name", "category", "supplier", "price", "discount")
    list_filter = ("category", "supplier", "manufacturer")
    search_fields = ("article", "name", "description")
    inlines = [ProductStockInline]


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "point", "order_date", "delivery_date", "status")
    list_filter = ("status", "order_date")
    search_fields = ("user__full_name", "user__login", "pickup_code")
    inlines = [OrderItemInline]


admin.site.register(Role)
admin.site.register(Supplier)
admin.site.register(Manufacturer)
admin.site.register(Category)
admin.site.register(Size)
admin.site.register(PickupPoint)
