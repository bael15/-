import os
import django
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from asgiref.sync import sync_to_async 


os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tg_shop.settings")  
django.setup()

from bot.models import TelegramUser
from bot.keyboards.reply import get_main_menu

router = Router()


# --- Профиль ---
@router.message(F.text == "👤 Профиль")
async def show_profile(message: Message):
    telegram_id = message.from_user.id
    user = await sync_to_async(TelegramUser.objects.filter(telegram_id=telegram_id).first)()


    if not user:
        await message.answer("Вы ещё не зарегистрированы. Напишите /start для начала.")
        return

    text = (
        f"<b>Ваш профиль</b>\n\n"
        f"👤 Имя: {user.first_name or 'Не указано'} {user.last_name or ''}\n"
        f"📱 Телефон: {user.phone or 'Не указано'}\n"
        f"🏠 Адрес: {user.address or 'Не указано'}\n"
    )
    await message.answer(text, parse_mode="HTML", reply_markup=get_main_menu())


# --- Контакты ---
@router.message(F.text == "📞 Контакты")
async def show_contacts(message: Message):
    text = (
        "<b>Контакты</b>\n\n"
        "📞 Телефон: +996 777 777 777\n"
        "📧 Email: supp@tgshop.kg\n"
        "📍 Адрес: г. Бишкек, ул. Айтматова 10"
    )
    await message.answer(text, parse_mode="HTML", reply_markup=get_main_menu())
