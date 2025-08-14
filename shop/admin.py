import asyncio
from django.contrib import admin
from bot.models import TelegramUser, Product, CartItem, Order, OrderItem
from bot.bot_instance import bot  
from asgiref.sync import async_to_sync



@admin.register(TelegramUser)
class TelegramUserAdmin(admin.ModelAdmin):
    list_display = ("telegram_id", "get_full_name", "phone", "address")
    search_fields = ("telegram_id", "phone")

    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name or ''}".strip()
    get_full_name.short_description = "Имя"


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('title', 'price', 'description')  


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ("user", "product", "quantity")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "get_total", "status", "created_at")
    list_filter = ("status",)
    actions = ["confirm_orders"]

    def get_total(self, obj):
        return sum(item.product.price * item.quantity for item in obj.items.all())
    get_total.short_description = "Сумма"

@admin.action(description="Подтвердить выбранные заказы")
def confirm_orders(self, request, queryset):
    for order in queryset:
        order.status = "подтвержден"
        order.save()

        async_to_sync(bot.send_message)(
            order.user.telegram_id,
            f"✅ Ваш заказ #{order.id} подтвержден и будет доставлен в ближайшее время!"
        )

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("order", "product", "quantity")
