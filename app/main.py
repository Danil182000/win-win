import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from app.config import settings
from app.database.middleware import DatabaseMiddleware
from app.database.init_db import init_db
from app.database.sample_data import create_sample_data

# Импортируем все роутеры
from app.bot.handlers.start import router as start_router
from app.bot.handlers.tasks import router as tasks_router
from app.bot.handlers.profile import router as profile_router
from app.bot.handlers.referrals import router as referrals_router
from app.bot.handlers.withdrawal import router as withdrawal_router

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def set_bot_commands(bot: Bot):
    """Устанавливаем команды бота"""
    commands = [
        BotCommand(command="start", description="Запустить бота"),
        BotCommand(command="profile", description="Мой профиль"),
        BotCommand(command="tasks", description="Доступные задания"),
    ]
    await bot.set_my_commands(commands)

async def main():
    """Основная функция запуска бота"""
    logger.info("Инициализация базы данных...")
    init_db()
    create_sample_data()
    
    logger.info("Запуск бота...")
    
    bot = Bot(token=settings.BOT_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # Регистрируем middleware ПЕРВЫМ делом
    dp.update.middleware(DatabaseMiddleware())
    
    # Регистрируем все роутеры
    dp.include_router(start_router)
    dp.include_router(tasks_router)
    dp.include_router(profile_router)
    dp.include_router(referrals_router)
    dp.include_router(withdrawal_router)
    
    # Устанавливаем команды бота
    await set_bot_commands(bot)
    
    # Запускаем бота
    await bot.delete_webhook(drop_pending_updates=True)
    logger.info("Бот запущен и готов к работе!")
    
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Ошибка при работе бота: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())