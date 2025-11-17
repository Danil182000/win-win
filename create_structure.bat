@echo off
chcp 65001
echo Создание структуры проекта XStars Bot...

:: Создаем папки
echo Создание папок...
mkdir app 2>nul
mkdir app\bot 2>nul
mkdir app\bot\handlers 2>nul
mkdir app\database 2>nul
mkdir app\services 2>nul

:: Создаем пустые __init__.py файлы
echo Создание __init__.py файлов...
type nul > app\__init__.py
type nul > app\bot\__init__.py
type nul > app\bot\handlers\__init__.py
type nul > app\database\__init__.py
type nul > app\services\__init__.py

:: Создаем основные файлы
echo Создание основных файлов...

:: .env
echo BOT_TOKEN=8104433013:AAHzacX8dLLEVFiCJqbD2BNQjqZmxGXBqzE > .env
echo DATABASE_URL=sqlite:///./bot.db >> .env
echo ADMIN_TELEGRAM_ID=7702125291 >> .env
echo ADMIN_USERNAME_TG=ilaylars >> .env

:: requirements.txt
echo aiogram==3.2.0 > requirements.txt
echo sqlalchemy==2.0.23 >> requirements.txt
echo python-dotenv==1.0.0 >> requirements.txt
echo aiosqlite==0.19.0 >> requirements.txt
echo aiohttp==3.8.4 >> requirements.txt

:: run.py
echo import asyncio > run.py
echo import logging >> run.py
echo import sys >> run.py
echo import os >> run.py
echo. >> run.py
echo sys.path.append(os.path.dirname(os.path.abspath(__file__))) >> run.py
echo. >> run.py
echo from app.main import main >> run.py
echo. >> run.py
echo if __name__ == "__main__": >> run.py
echo     logging.basicConfig( >> run.py
echo         level=logging.INFO, >> run.py
echo         format='%%(asctime)s - %%(name)s - %%(levelname)s - %%(message)s' >> run.py
echo     ) >> run.py
echo. >> run.py
echo     try: >> run.py
echo         asyncio.run(main()) >> run.py
echo     except KeyboardInterrupt: >> run.py
echo         print("\nБот остановлен") >> run.py

:: app\main.py
echo import asyncio > app\main.py
echo import logging >> app\main.py
echo from aiogram import Bot, Dispatcher >> app\main.py
echo from aiogram.fsm.storage.memory import MemoryStorage >> app\main.py
echo. >> app\main.py
echo from app.config import settings >> app\main.py
echo from app.bot.handlers.start import router as start_router >> app\main.py
echo from app.bot.handlers.tasks import router as tasks_router >> app\main.py
echo from app.bot.handlers.profile import router as profile_router >> app\main.py
echo from app.bot.handlers.referrals import router as referrals_router >> app\main.py
echo from app.bot.handlers.withdrawal import router as withdrawal_router >> app\main.py
echo. >> app\main.py
echo logging.basicConfig(level=logging.INFO) >> app\main.py
echo logger = logging.getLogger(__name__) >> app\main.py
echo. >> app\main.py
echo bot = Bot(token=settings.BOT_TOKEN) >> app\main.py
echo storage = MemoryStorage() >> app\main.py
echo dp = Dispatcher(storage=storage) >> app\main.py
echo. >> app\main.py
echo dp.include_router(start_router) >> app\main.py
echo dp.include_router(tasks_router) >> app\main.py
echo dp.include_router(profile_router) >> app\main.py
echo dp.include_router(referrals_router) >> app\main.py
echo dp.include_router(withdrawal_router) >> app\main.py
echo. >> app\main.py
echo async def main(): >> app\main.py
echo     logger.info("Запуск бота...") >> app\main.py
echo     await bot.delete_webhook(drop_pending_updates=True) >> app\main.py
echo     logger.info("Бот запущен!") >> app\main.py
echo     await dp.start_polling(bot) >> app\main.py
echo. >> app\main.py
echo if __name__ == "__main__": >> app\main.py
echo     asyncio.run(main()) >> app\main.py

:: app\config.py
echo import os > app\config.py
echo from dotenv import load_dotenv >> app\config.py
echo. >> app\config.py
echo load_dotenv() >> app\config.py
echo. >> app\config.py
echo class Settings: >> app\config.py
echo     BOT_TOKEN = os.getenv("BOT_TOKEN") >> app\config.py
echo     DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./bot.db") >> app\config.py
echo     ADMIN_TELEGRAM_ID = int(os.getenv("ADMIN_TELEGRAM_ID", "7702125291")) >> app\config.py
echo     ADMIN_USERNAME_TG = os.getenv("ADMIN_USERNAME_TG", "ilaylars") >> app\config.py
echo     REFERRAL_REWARD = 1 >> app\config.py
echo     TASK_REWARD = 1 >> app\config.py
echo. >> app\config.py
echo settings = Settings() >> app\config.py

echo Структура проекта создана успешно!
echo.
echo Для установки зависимостей выполните:
echo pip install -r requirements.txt
echo.
echo Для запуска бота выполните:
echo python run.py
pause