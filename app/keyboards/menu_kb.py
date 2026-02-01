from aiogram import types
from aiogram.utils.keyboard import InlineKeyboardBuilder


def menu_kb():
    """Главное меню: выбор категории слов для игры."""
    builder = InlineKeyboardBuilder()

    categories = [
        ("🟢 Прилагательные", "Прилагательные"),
        ("🔵 Существительные", "Существительные"),
        ("🟣 Глаголы", "Глаголы"),
        ("🟡 Предлоги", "Предлоги"),
    ]

    for text, value in categories:
        builder.row(
            types.InlineKeyboardButton(
                text=text,
                callback_data=f"category_{value}",
            )
        )

    return builder.as_markup()