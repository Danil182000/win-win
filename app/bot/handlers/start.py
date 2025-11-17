from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command, CommandStart
from sqlalchemy.orm import Session
import logging

from app.database.crud import UserCRUD, ReferralCRUD, TransactionCRUD
from app.bot.keyboards import get_main_keyboard
from app.bot.utils import generate_ref_code
from app.config import settings

router = Router()
logger = logging.getLogger(__name__)

@router.message(CommandStart())
async def cmd_start(message: Message, db: Session):
    logger.info(f"✅ Обработчик /start вызван для пользователя {message.from_user.id}")
    
    user = UserCRUD.get_user_by_telegram_id(db, message.from_user.id)
    
    ref_code = None
    if len(message.text.split()) > 1:
        ref_code = message.text.split()[1]

    if not user:
        user_ref_code = generate_ref_code()
        user = UserCRUD.create_user(
            db,
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            display_name=message.from_user.first_name or "Пользователь",
            ref_code=user_ref_code
        )
        
        # Обрабатываем реферальную ссылку
        if ref_code and ref_code.startswith('ref'):
            try:
                referrer_id = int(ref_code[3:])
                referrer = UserCRUD.get_user_by_telegram_id(db, referrer_id)
                if referrer and referrer.id != user.id:
                    ReferralCRUD.create_referral(db, referrer.id, user.id)
                    UserCRUD.update_balance(db, referrer.id, settings.REFERRAL_REWARD)
                    TransactionCRUD.create_transaction(
                        db, referrer.id, "referral", float(settings.REFERRAL_REWARD), 
                        f"Реферальный бонус за {user.display_name}"
                    )
            except (ValueError, IndexError):
                pass
    
    welcome_text = (
        "👋 Добро пожаловать в <b>XStars Task Bot</b>!\n\n"
        "💎 <b>Зарабатывайте ⭐ выполняя задания:</b>\n"
        "• Подписки на каналы\n"
        "• Просмотр контента\n\n"
        "👥 <b>Приглашайте друзей</b> и получайте бонусы\n"
        "💸 <b>Выводите заработанные ⭐</b> удобным способом\n\n"
        "🚀 <b>Начните зарабатывать прямо сейчас!</b>"
    )
    
    await message.answer(welcome_text, reply_markup=get_main_keyboard())
    logger.info("✅ Приветственное сообщение отправлено")

@router.message(Command("profile"))
async def cmd_profile(message: Message, db: Session):
    logger.info(f"✅ Обработчик /profile вызван для пользователя {message.from_user.id}")
    from app.bot.handlers.profile import show_profile
    await show_profile(message, db)

@router.message(Command("tasks"))
async def cmd_tasks(message: Message, db: Session):
    logger.info(f"✅ Обработчик /tasks вызван для пользователя {message.from_user.id}")
    from app.bot.handlers.tasks import show_tasks
    await show_tasks(message, db)