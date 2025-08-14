from aiogram import Bot
from django.conf import settings

bot = Bot(token=settings.BOT_TOKEN)

async def send_order_confirmation(order):
    user = order.user
    message = (
        f"✅ Ваш заказ №{order.id} подтвержден!\n"
        f"Сумма: {order.total_price} KGS\n"
        f"Спасибо за покупку!"
    )
    await bot.send_message(chat_id=user.telegram_id, text=message)
