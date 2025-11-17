import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./bot.db")
    ADMIN_TELEGRAM_ID = int(os.getenv("ADMIN_TELEGRAM_ID", "7702125291"))
    ADMIN_USERNAME_TG = os.getenv("ADMIN_USERNAME_TG", "ilaylars")
    REFERRAL_REWARD = 1
    TASK_REWARD = 1

settings = Settings()