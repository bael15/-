from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from asgiref.sync import sync_to_async

from bot.models import TelegramUser, CartItem, Order, OrderItem
from bot.keyboards.reply import get_main_menu  # Если у тебя есть клавиатура

router = Router()

# Асинхронная обёртка для получения пользователя
@sync_to_async
def get_user_by_telegram_id(tg_id):
    return TelegramUser.objects.filter(telegram_id=tg_id).first()

@sync_to_async
def get_cart_items(user):
    return list(CartItem.objects.filter(user=user).select_related("product"))

@sync_to_async
def create_order(user):
    return Order.objects.create(user=user, total=0, status="ожидает оплаты")

@sync_to_async
def create_order_item(order, product, quantity):
    return OrderItem.objects.create(order=order, product=product, quantity=quantity)

@sync_to_async
def save_order(order):
    order.save()

@sync_to_async
def clear_cart(user):
    CartItem.objects.filter(user=user).delete()

@router.message(F.text.lower() == "💳 оплата")
async def checkout(message: Message, state: FSMContext):
    tg_id = message.from_user.id
    user = await get_user_by_telegram_id(tg_id)

    if not user:
        return await message.answer("❗️Вы не зарегистрированы. Пожалуйста, начните с /start.")

    items = await get_cart_items(user)

    if not items:
        return await message.answer("🛒 Ваша корзина пуста.", reply_markup=get_main_menu())

    total = 0
    order = await create_order(user)

    for item in items:
        await create_order_item(order, item.product, item.quantity)
        total += item.product.price * item.quantity

    order.total = total
    await save_order(order)
    await clear_cart(user)

    pay_button = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Я оплатил", callback_data=f"paid_{order.id}")]
    ])

    await message.answer(
        f"💳 Сумма к оплате: {total} сом\n"
        f"Номер для перевода: 0504435771 \n\n"
        "После оплаты нажмите кнопку ниже:",
        reply_markup=pay_button
    )
