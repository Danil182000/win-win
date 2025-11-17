from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from sqlalchemy.orm import Session
import logging

from app.database.crud import UserCRUD, TaskAttemptCRUD, ReferralCRUD
from app.bot.keyboards import get_profile_keyboard
from app.bot.utils import format_balance

router = Router()
logger = logging.getLogger(__name__)

@router.message(F.text == "👤 Профиль")
async def show_profile(message: Message, db: Session):
    logger.info(f"Обработчик профиля вызван для пользователя {message.from_user.id}")
    await send_profile_message(message, db)

@router.callback_query(F.data == "refresh_profile")
async def refresh_profile(callback: CallbackQuery, db: Session):
    logger.info(f"Обновление профиля для пользователя {callback.from_user.id}")
    await send_profile_message(callback.message, db)
    await callback.answer("✅ Профиль обновлен")

async def send_profile_message(message, db: Session):
    try:
        user = UserCRUD.get_user_by_telegram_id(db, message.from_user.id)
        logger.info(f"Пользователь для профиля: {user}")
        
        if not user:
            await message.answer("❌ Пользователь не найден. Напишите /start")
            return
        
        # Получаем статистику
        completed_tasks = TaskAttemptCRUD.get_completed_tasks_count(db, user.id)
        total_refs, rewarded_refs = ReferralCRUD.get_referral_stats(db, user.id)
        
        profile_text = (
            f"👤 <b>Ваш профиль</b>\n\n"
            f"🆔 ID: <code>{user.telegram_id}</code>\n"
            f"👤 Имя: <b>{user.display_name}</b>\n"
            f"📧 Username: @{user.username or 'не указан'}\n\n"
            f"💎 <b>Баланс: {format_balance(user.balance)} ⭐</b>\n"
            f"📊 Выполнено заданий: <b>{completed_tasks}</b>\n"
            f"👥 Приведено друзей: <b>{total_refs}</b>\n"
            f"🎁 Начислено за рефералов: <b>{rewarded_refs} ⭐</b>\n\n"
            f"📅 Регистрация: <b>{user.created_at.strftime('%d.%m.%Y')}</b>"
        )
        
        await message.answer(profile_text, reply_markup=get_profile_keyboard())
        logger.info("Профиль отправлен успешно")
        
    except Exception as e:
        logger.error(f"Ошибка в send_profile_message: {e}")
        await message.answer("❌ Произошла ошибка при загрузке профиля")