import asyncio
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from app.handlers import router
from app.middlewares import LoggingMiddleware
from app.database.models import init_db
async def main():
    
    await init_db()
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.update.middleware(LoggingMiddleware())
    dp.include_router(router)
    print("Бот успішно запущений! Для зупинки натисніть Ctrl+C")
    await dp.start_polling(bot)
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бота зупинено.")
