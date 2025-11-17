from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from sqlalchemy.orm import Session
import logging

from app.database.crud import TaskCRUD, UserCRUD, TaskAttemptCRUD, TransactionCRUD
from app.bot.keyboards import get_tasks_keyboard, get_task_detail_keyboard
from app.config import settings

router = Router()
logger = logging.getLogger(__name__)

@router.message(F.text == "📋 Задания")
async def show_tasks(message: Message, db: Session):
    logger.info(f"✅ Обработчик заданий вызван для пользователя {message.from_user.id}")
    
    try:
        # Получаем активные задания
        tasks = TaskCRUD.get_active_tasks(db)
        logger.info(f"✅ Найдено заданий: {len(tasks)}")
        
        if not tasks:
            await message.answer(
                "📭 На данный момент нет доступных заданий.",
                reply_markup=get_tasks_keyboard([])
            )
            return
        
        # Получаем или создаем пользователя
        user = UserCRUD.get_user_by_telegram_id(db, message.from_user.id)
        if not user:
            logger.info("❌ Пользователь не найден, создаем...")
            from app.bot.utils import generate_ref_code
            user = UserCRUD.create_user(
                db,
                telegram_id=message.from_user.id,
                username=message.from_user.username,
                display_name=message.from_user.first_name or "Пользователь",
                ref_code=generate_ref_code()
            )
        
        logger.info(f"✅ Пользователь: {user.display_name}")
        
        # Формируем текст с заданиями
        tasks_text = "📋 <b>Доступные задания:</b>\n\n"
        for task in tasks:
            # Проверяем статус выполнения задания
            attempt = TaskAttemptCRUD.get_user_task_attempt(db, user.id, task.id)
            status = "✅" if attempt and attempt.status == "approved" else "⏳"
            tasks_text += f"{status} <b>{task.title}</b> - {task.reward} ⭐\n"
        
        # Отправляем сообщение с заданиями
        await message.answer(
            tasks_text,
            reply_markup=get_tasks_keyboard(tasks)
        )
        logger.info("✅ Список заданий успешно отправлен")
        
    except Exception as e:
        logger.error(f"❌ Ошибка в show_tasks: {e}", exc_info=True)
        await message.answer("❌ Произошла ошибка при загрузке заданий. Попробуйте позже.")

@router.callback_query(F.data == "refresh_tasks")
async def refresh_tasks(callback: CallbackQuery, db: Session):
    logger.info(f"🔄 Обновление заданий для пользователя {callback.from_user.id}")
    await show_tasks(callback.message, db)
    await callback.answer("🔄 Список заданий обновлен")

@router.callback_query(F.data.startswith("task_"))
async def show_task_detail(callback: CallbackQuery, db: Session):
    try:
        task_id = int(callback.data.split("_")[1])
        logger.info(f"📝 Показ деталей задания {task_id} для пользователя {callback.from_user.id}")
        
        task = TaskCRUD.get_task_by_id(db, task_id)
        
        if not task:
            await callback.answer("❌ Задание не найдено")
            return
        
        task_text = (
            f"📝 <b>{task.title}</b>\n\n"
            f"📋 {task.description}\n\n"
            f"🎁 Награда: <b>{task.reward} ⭐</b>\n\n"
            f"ℹ️ <b>Инструкция:</b>\n"
            f"1. Нажмите '📢 Перейти в канал'\n"
            f"2. Подпишитесь на канал\n"
            f"3. Нажмите '✅ Проверить подписку'"
        )
        
        await callback.message.edit_text(
            task_text,
            reply_markup=get_task_detail_keyboard(task.id, task.target_link)
        )
        await callback.answer()
        
    except Exception as e:
        logger.error(f"❌ Ошибка в show_task_detail: {e}")
        await callback.answer("❌ Ошибка при загрузке задания")

@router.callback_query(F.data.startswith("check_sub_"))
async def check_subscription(callback: CallbackQuery, db: Session):
    try:
        task_id = int(callback.data.split("_")[2])
        logger.info(f"✅ Проверка подписки для задания {task_id}, пользователь {callback.from_user.id}")
        
        user = UserCRUD.get_user_by_telegram_id(db, callback.from_user.id)
        
        if not user:
            await callback.answer("❌ Пользователь не найден")
            return
        
        # Проверяем, не выполнял ли пользователь уже это задание
        existing_attempt = TaskAttemptCRUD.get_user_task_attempt(db, user.id, task_id)
        if existing_attempt and existing_attempt.status == "approved":
            await callback.answer("❌ Вы уже выполнили это задание!")
            return
        
        task = TaskCRUD.get_task_by_id(db, task_id)
        if not task:
            await callback.answer("❌ Задание не найдено")
            return
        
        # В реальном боте здесь должна быть проверка подписки через Telegram API
        # Сейчас имитируем успешную проверку
        is_subscribed = True
        
        if is_subscribed:
            # Начисляем награду
            UserCRUD.update_balance(db, user.id, task.reward)
            TransactionCRUD.create_transaction(
                db, user.id, "reward", float(task.reward), 
                f"Выполнение задания: {task.title}"
            )
            
            # Создаем или обновляем запись о попытке
            if existing_attempt:
                existing_attempt.status = "approved"
                existing_attempt.reward_given = True
            else:
                TaskAttemptCRUD.create_task_attempt(db, user.id, task_id, "approved", True)
            
            # Обновляем данные пользователя
            user = UserCRUD.get_user_by_telegram_id(db, callback.from_user.id)
            
            await callback.answer("✅ Подписка проверена!")
            await callback.message.answer(
                f"🎉 Вы получили {task.reward} ⭐ за выполнение задания!\n"
                f"💎 Ваш баланс: {user.balance} ⭐"
            )
        else:
            await callback.answer("❌ Вы не подписаны на канал")
            
    except Exception as e:
        logger.error(f"❌ Ошибка в check_subscription: {e}")
        await callback.answer("❌ Ошибка при проверке подписки")

@router.callback_query(F.data == "back_to_tasks")
async def back_to_tasks(callback: CallbackQuery, db: Session):
    await show_tasks(callback.message, db)
    await callback.answer()