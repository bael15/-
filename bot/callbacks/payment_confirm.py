from aiogram import Router
from aiogram.types import CallbackQuery
from database.models import Order

router = Router()

@router.callback_query(lambda c: c.data.startswith("paid_"))
async def handle_payment_confirm(callback: CallbackQuery):
    order_id = int(callback.data.split("_")[1])
    order = await Order.get(id=order_id).prefetch_related("user")

    order.status = "ожидает подтверждения"
    await order.save()

    await callback.message.edit_text("Спасибо за оплату! Ваш заказ ожидает подтверждения администратора.")
