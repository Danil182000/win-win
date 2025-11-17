from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from sqlalchemy.orm import Session
import logging

from app.database.crud import UserCRUD, WithdrawCRUD, TransactionCRUD
from app.bot.keyboards import get_withdrawal_keyboard
from app.bot.utils import format_balance

router = Router()
logger = logging.getLogger(__name__)

@router.message(F.text == "💸 Обмен")
async def show_withdrawal(message: Message, db: Session):
    logger.info(f"Обработчик вывода вызван для пользователя {message.from_user.id}")
    
    try:
        user = UserCRUD.get_user_by_telegram_id(db, message.from_user.id)
        
        if not user:
            await message.answer("❌ Пользователь не найден. Напишите /start")
            return
        
        withdrawal_text = (
            f"💸 <b>Обмен ⭐</b>\n\n"
            f"💎 Ваш баланс: <b>{format_balance(user.balance)} ⭐</b>\n\n"
            f"📤 <b>Доступные методы вывода:</b>\n"
            f"• 💳 Банковская карта\n"
            f"• 📱 Электронные кошельки\n\n"
            f"⚠️ <b>Условия вывода:</b>\n"
            f"• Минимальная сумма: 10 ⭐\n"
            f"• Время обработки: до 24 часов\n\n"
            f"Выберите сумму для вывода:"
        )
        
        await message.answer(withdrawal_text, reply_markup=get_withdrawal_keyboard())
        logger.info("Информация о выводе отправлена успешно")
        
    except Exception as e:
        logger.error(f"Ошибка в show_withdrawal: {e}")
        await message.answer("❌ Произошла ошибка при загрузке информации о выводе")

@router.callback_query(F.data.startswith("withdraw_"))
async def process_withdrawal(callback: CallbackQuery, db: Session):
    try:
        amount = int(callback.data.replace("withdraw_", ""))
        user = UserCRUD.get_user_by_telegram_id(db, callback.from_user.id)
        
        if not user:
            await callback.answer("❌ Пользователь не найден")
            return
        
        if amount < 10:
            await callback.answer("❌ Минимальная сумма вывода: 10 ⭐")
            return
            
        if float(user.balance or 0) < amount:
            await callback.answer("❌ Недостаточно средств")
            return
        
        # Создаем заявку на вывод
        withdraw_request = WithdrawCRUD.create_withdraw_request(
            db, user.id, amount, "bank_card"
        )
        
        # Списываем средства
        UserCRUD.update_balance(db, user.id, -amount)
        
        # Создаем транзакцию
        TransactionCRUD.create_transaction(
            db, user.id, "withdraw", -amount,
            f"Заявка на вывод #{withdraw_request.id}"
        )
        
        # Обновляем данные пользователя
        user = UserCRUD.get_user_by_telegram_id(db, callback.from_user.id)
        
        await callback.answer(f"✅ Заявка на вывод {amount} ⭐ создана!")
        await callback.message.answer(
            f"📋 <b>Заявка на вывод создана!</b>\n\n"
            f"💎 Сумма: <b>{amount} ⭐</b>\n"
            f"📊 Статус: <b>В обработке</b>\n"
            f"⏰ Обработка: до 24 часов\n\n"
            f"💎 Новый баланс: <b>{format_balance(user.balance)} ⭐</b>\n\n"
            f"📞 По вопросам: @ilaylars"
        )
        
    except Exception as e:
        logger.error(f"Ошибка в process_withdrawal: {e}")
        await callback.answer("❌ Ошибка при создании заявки на вывод")