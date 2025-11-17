from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

def get_main_keyboard():
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📋 Задания"), KeyboardButton(text="👤 Профиль")],
            [KeyboardButton(text="👥 Друзья"), KeyboardButton(text="💸 Обмен")]
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите действие..."
    )
    return keyboard

def get_tasks_keyboard(tasks):
    if not tasks:
        # Если заданий нет, возвращаем клавиатуру с одной кнопкой "Обновить"
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Обновить", callback_data="refresh_tasks")]
        ])
        return keyboard
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[])
    for task in tasks:
        keyboard.inline_keyboard.append([
            InlineKeyboardButton(
                text=f"{task.title} (+{task.reward} ⭐)",
                callback_data=f"task_{task.id}"
            )
        ])
    keyboard.inline_keyboard.append([
        InlineKeyboardButton(text="🔄 Обновить", callback_data="refresh_tasks")
    ])
    return keyboard

def get_task_detail_keyboard(task_id: int, channel_link: str):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="📢 Перейти в канал",
            url=channel_link
        )],
        [InlineKeyboardButton(
            text="✅ Проверить подписку",
            callback_data=f"check_sub_{task_id}"
        )],
        [InlineKeyboardButton(
            text="⬅️ Назад к заданиям",
            callback_data="back_to_tasks"
        )]
    ])
    return keyboard

def get_profile_keyboard():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="🔄 Обновить",
            callback_data="refresh_profile"
        )]
    ])
    return keyboard

def get_referral_keyboard(ref_link: str):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="📤 Поделиться ссылкой",
            url=f"https://t.me/share/url?url={ref_link}&text=Присоединяйся%20к%20этому%20крутому%20боту%20для%20заработка%20⭐!"
        )]
    ])
    return keyboard

def get_withdrawal_keyboard():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="💳 Вывести 10 ⭐",
            callback_data="withdraw_10"
        )],
        [InlineKeyboardButton(
            text="💳 Вывести 20 ⭐", 
            callback_data="withdraw_20"
        )],
        [InlineKeyboardButton(
            text="💳 Вывести 50 ⭐",
            callback_data="withdraw_50"
        )]
    ])
    return keyboard