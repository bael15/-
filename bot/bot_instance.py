from aiogram import Bot
from aiogram.client.bot import DefaultBotProperties
from aiogram import Dispatcher
import os
from dotenv import load_dotenv

# Загружаем переменные окружения из .env
load_dotenv()

API_TOKEN = os.getenv("BOT_TOKEN")
if not API_TOKEN:
    raise ValueError("BOT_TOKEN не задан! Пожалуйста, задайте переменную окружения BOT_TOKEN.")

# Настройка свойств бота
default_properties = DefaultBotProperties(parse_mode="HTML")
bot = Bot(token=API_TOKEN, default=default_properties)

# Создаем экземпляр Dispatcher
dp = Dispatcher()

