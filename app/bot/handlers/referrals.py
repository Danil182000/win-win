from aiogram import Router, F
from aiogram.types import Message
from sqlalchemy.orm import Session
import logging

from app.database.crud import UserCRUD, ReferralCRUD
from app.bot.keyboards import get_referral_keyboard

router = Router()
logger = logging.getLogger(__name__)

@router.message(F.text == "👥 Друзья")
async def show_referrals(message: Message, db: Session):
    logger.info(f"Обработчик рефералов вызван для пользователя {message.from_user.id}")
    
    try:
        user = UserCRUD.get_user_by_telegram_id(db, message.from_user.id)
        
        if not user:
            await message.answer("❌ Пользователь не найден. Напишите /start")
            return
        
        total_refs, rewarded_refs = await ReferralCRUD.get_referral_stats(db, user.id)
        
        bot_username = (await message.bot.get_me()).username
        ref_link = f"https://t.me/{bot_username}?start=ref{user.telegram_id}"
        
        referral_text = (
            f"👥 <b>Реферальная программа</b>\n\n"
            f"💎 <b>Приглашайте друзей и получайте 1 ⭐ за каждого!</b>\n\n"
            f"📊 <b>Ваша статистика:</b>\n"
            f"• Всего приглашено: <b>{total_refs}</b>\n"
            f"• Начислено бонусов: <b>{rewarded_refs} ⭐</b>\n"
            f"• Доступно к начислению: <b>{total_refs - rewarded_refs} ⭐</b>\n\n"
            f"🔗 <b>Ваша реферальная ссылка:</b>\n"
            f"<code>{ref_link}</code>\n\n"
            f"📢 <b>Как приглашать:</b>\n"
            f"1. Поделитесь ссылкой с друзьями\n"
            f"2. Друг должен перейти по ссылке\n"
            f"3. Вы получите 1 ⭐ после регистрации друга\n"
            f"4. Друг также получит бонус при регистрации!"
        )
        
        await message.answer(
            referral_text,
            reply_markup=get_referral_keyboard(ref_link)
        )
        logger.info("Реферальная информация отправлена успешно")
        
    except Exception as e:
        logger.error(f"Ошибка в show_referrals: {e}")
        await message.answer("❌ Произошла ошибка при загрузке реферальной информации")