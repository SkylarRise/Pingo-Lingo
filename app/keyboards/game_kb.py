from aiogram import types
from aiogram.utils.keyboard import InlineKeyboardBuilder


def game_kb():
    """Клавиатура во время игры: управление словом, результатом и выходом."""
    builder = InlineKeyboardBuilder()

    builder.row(
        types.InlineKeyboardButton(
            text="➡️ Следующее слово",
            callback_data="next_word",
        )
    )
    builder.row(
        types.InlineKeyboardButton(
            text="👀 Правильный ответ",
            callback_data="correct_answer",
        )
    )
    builder.add(
        types.InlineKeyboardButton(
            text="📊 Результат",
            callback_data="show_result",
        )
    )
    builder.add(
        types.InlineKeyboardButton(
            text="⬅️ Меню",
            callback_data="exit",
        )
    )

    return builder.as_markup()