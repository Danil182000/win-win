from aiogram import Router, F
from aiogram.types import Message
import logging

from app.bot.keyboards import get_main_keyboard, get_tasks_keyboard, get_profile_keyboard, get_referral_keyboard, get_withdrawal_keyboard

router = Router()
logger = logging.getLogger(__name__)

# Временные данные
TASKS = [
    {'id': 1, 'title': 'Подписка на канал Новости', 'reward': 1},
    {'id': 2, 'title': 'Подписка на канал Технологии', 'reward': 1}
]

@router.message(F.text == "📋 Задания")
async def simple_show_tasks(message: Message):
    logger.info(f"✅ ПРОСТОЙ обработчик заданий вызван для {message.from_user.id}")
    
    tasks_text = "📋 <b>Доступные задания:</b>\n\n"
    for task in TASKS:
        tasks_text += f"• <b>{task['title']}</b> - {task['reward']} ⭐\n"
    
    await message.answer(tasks_text, reply_markup=get_tasks_keyboard(TASKS))
    logger.info("✅ Список заданий отправлен")

@router.message(F.text == "👤 Профиль")
async def simple_show_profile(message: Message):
    logger.info(f"✅ ПРОСТОЙ обработчик профиля вызван для {message.from_user.id}")
    
    profile_text = (
        f"👤 <b>Ваш профиль</b>\n\n"
        f"🆔 ID: <code>{message.from_user.id}</code>\n"
        f"👤 Имя: <b>{message.from_user.first_name}</b>\n"
        f"📧 Username: @{message.from_user.username or 'не указан'}\n\n"
        f"💎 <b>Баланс: 0 ⭐</b>\n"
        f"📊 Выполнено заданий: <b>0</b>\n"
        f"👥 Приведено друзей: <b>0</b>\n"
    )
    
    await message.answer(profile_text, reply_markup=get_profile_keyboard())
    logger.info("✅ Профиль отправлен")

@router.message(F.text == "👥 Друзья")
async def simple_show_referrals(message: Message):
    logger.info(f"✅ ПРОСТОЙ обработчик рефералов вызван для {message.from_user.id}")
    
    bot_username = (await message.bot.get_me()).username
    ref_link = f"https://t.me/{bot_username}?start=ref{message.from_user.id}"
    
    referral_text = (
        f"👥 <b>Реферальная программа</b>\n\n"
        f"💎 <b>Приглашайте друзей и получайте 1 ⭐ за каждого!</b>\n\n"
        f"🔗 <b>Ваша реферальная ссылка:</b>\n"
        f"<code>{ref_link}</code>\n"
    )
    
    await message.answer(referral_text, reply_markup=get_referral_keyboard(ref_link))
    logger.info("✅ Реферальная информация отправлена")

@router.message(F.text == "💸 Обмен")
async def simple_show_withdrawal(message: Message):
    logger.info(f"✅ ПРОСТОЙ обработчик вывода вызван для {message.from_user.id}")
    
    withdrawal_text = (
        f"💸 <b>Обмен ⭐</b>\n\n"
        f"💎 Ваш баланс: <b>0 ⭐</b>\n\n"
        f"📤 Для вывода средств обратитесь к администратору: @ilaylars"
    )
    
    await message.answer(withdrawal_text, reply_markup=get_withdrawal_keyboard())
    logger.info("✅ Информация о выводе отправлена")