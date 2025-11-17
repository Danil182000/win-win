import os
import logging
from aiogram import Bot, Dispatcher, types, executor

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "ВАШ_ТОКЕН_ЗДЕСЬ")
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot)

ADMIN_ID = 7702125291
ADMIN_USERNAME = "ilaylars"  # без @

# попытка импортировать функцию получения задач из вашего файла
try:
    from check_tasks import check_tasks as get_tasks
except Exception as e:
    get_tasks = None
    logging.warning("Не удалось импортировать check_tasks: %s", e)

def admin_keyboard():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("📋 Просмотр заданий", callback_data="admin_view_tasks"))
    kb.add(types.InlineKeyboardButton("⚙️ Управление пользователями", callback_data="admin_manage_users"))
    kb.add(types.InlineKeyboardButton("🔄 Обновить", callback_data="admin_refresh"))
    return kb

def is_admin(user: types.User) -> bool:
    return (user.id == ADMIN_ID) and ((user.username or "").lower() == ADMIN_USERNAME.lower())

@dp.message_handler(commands=["start", "admin"])
async def cmd_start(message: types.Message):
    if is_admin(message.from_user):
        await message.answer("Добро пожаловать, админ. Вот панель управления:", reply_markup=admin_keyboard())
    else:
        await message.answer("Привет! Это обычный режим бота.")

@dp.callback_query_handler(lambda c: c.data and c.data.startswith("admin_"))
async def process_admin_callbacks(cb: types.CallbackQuery):
    user = cb.from_user
    if not is_admin(user):
        await cb.answer("Доступ запрещён", show_alert=True)
        return

    if cb.data == "admin_view_tasks":
        await cb.answer("Загрузка списка заданий...", show_alert=False)
        if get_tasks is None:
            await cb.message.answer("Функция получения задач не найдена на сервере.")
            return
        try:
            tasks = get_tasks()
            if not tasks:
                await cb.message.answer("Заданий не найдено.")
                return
            lines = []
            for t in tasks:
                title = getattr(t, "title", "<без названия>")
                reward = getattr(t, "reward", "")
                tid = getattr(t, "id", "N/A")
                lines.append(f"ID: {tid} | {title} | Награда: {reward}")
            text = "\n".join(lines)
            for chunk in [text[i:i+4000] for i in range(0, len(text), 4000)]:
                await cb.message.answer(chunk)
        except Exception as e:
            logging.exception("Ошибка при получении задач")
            await cb.message.answer(f"Ошибка при получении задач: {e}")
    elif cb.data == "admin_manage_users":
        await cb.answer()
        await cb.message.answer("Управление пользователями (реализуйте логику).")
    elif cb.data == "admin_refresh":
        await cb.answer("Обновлено")
        await cb.message.edit_reply_markup(reply_markup=admin_keyboard())

if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)