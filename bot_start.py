import os
import logging
from dotenv import load_dotenv

# Загрузка переменных окружения
load_dotenv()
API_TOKEN = os.getenv("BOT_TOKEN")
if not API_TOKEN:
    raise ValueError("BOT_TOKEN не найден в .env")

# Django настройки (инициализация Django)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tg_shop.settings')
import django
django.setup()

# Импорты после инициализации Django
from bot.handlers import register, profile, catalog, cart, payment

# Настройка логгирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Импорты aiogram
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

# Инициализация бота и диспетчера
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Регистрация роутеров
dp.include_router(register.router)
dp.include_router(profile.router)
dp.include_router(catalog.router)
dp.include_router(cart.router)
dp.include_router(payment.router)

async def main():
    bot = Bot(token=API_TOKEN)
    logger.info("Бот запущен")
    await dp.start_polling(bot, skip_updates=True)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
