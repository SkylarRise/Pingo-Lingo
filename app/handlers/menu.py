from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from app.keyboards.menu_kb import menu_kb

router = Router()


@router.message(Command("start"))
async def menu_handler(msg: Message):
    """Команда /start: показывает меню выбора категории."""
    text_msg = (
        f"Добро пожаловать, <strong>{msg.from_user.full_name}</strong>!\n"
        "Если хочешь потренироваться в знании английских слов, выбери раздел из команд ниже."
    )
    await msg.answer(text_msg, reply_markup=menu_kb())