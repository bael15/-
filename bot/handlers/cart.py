from aiogram import Router, F
from aiogram.types import Message
from asgiref.sync import sync_to_async

from bot.models import CartItem, TelegramUser

router = Router()

@sync_to_async
def get_user(telegram_id: int):
    return TelegramUser.objects.filter(telegram_id=telegram_id).first()

@sync_to_async
def get_cart_items(user_id: int):
    return list(CartItem.objects.filter(user_id=user_id).select_related("product"))

# Обработчик команды "/cart"
@router.message(F.text.lower() == "/cart")
async def show_cart_command(message: Message):
    user = await get_user(message.from_user.id)
    if not user:
        return await message.answer("Вы ещё не зарегистрированы. Напишите /start.")

    items = await get_cart_items(user.id)
    if not items:
        return await message.answer("Ваша корзина пуста.")

    text = "🛒 <b>Ваша корзина:</b>\n\n"
    total = 0
    for item in items:
        subtotal = item.quantity * item.product.price
        total += subtotal
        text += f"📦 {item.product.title} — {item.quantity} × {item.product.price} = {subtotal} сом\n"

    text += f"\n<b>Итого:</b> {total} сом"

    await message.answer(text, parse_mode="HTML")
