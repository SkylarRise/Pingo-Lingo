from aiogram import types
from aiogram.utils.keyboard import InlineKeyboardBuilder


def admin_kb():
    """Клавиатура админки: кнопка выхода обратно в меню."""
    builder = InlineKeyboardBuilder()
    builder.add(
        types.InlineKeyboardButton(
            text="⬅️ Меню",
            callback_data="exit_from_admin_panel",
        )
    )
    return builder.as_markup()