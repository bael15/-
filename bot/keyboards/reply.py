from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def get_main_menu():
    keyboard = [
        [KeyboardButton(text="🛍️ Каталог товаров"), KeyboardButton(text="🛒 Корзина")],
        [KeyboardButton(text="💳 Оплата"), KeyboardButton(text="👤 Профиль")],
        [KeyboardButton(text="📞 Контакты")]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)
