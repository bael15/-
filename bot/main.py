from aiogram import Bot, Dispatcher
from bot.handlers import profile
import asyncio

bot = Bot(token="TOKEN")
dp = Dispatcher()
dp.include_router(profile.router)

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
