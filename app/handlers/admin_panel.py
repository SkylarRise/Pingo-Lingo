from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

from app.db.models import Dictionary, CategoryEnum
from app.db.session import Session
from app.handlers.actions import answer_callback, menu_text
from app.keyboards.admin_kb import admin_kb
from app.keyboards.menu_kb import menu_kb

router = Router()


@router.message(Command("admin"))
async def admin_menu(msg: Message):
    """Команда /admin: инструкция по загрузке слов в БД."""
    text_msg = (
        "<b>Панель администратора</b> — загрузка слов\n\n"
        "<b>Формат сообщения:</b>\n"
        "1 строка — категория:\n"
        "Прилагательные / Существительные / Глаголы / Предлоги\n\n"
        "Со 2 строки:\n"
        "english word, перевод\n"
    )
    await msg.answer(text_msg, reply_markup=admin_kb())


@router.message()
async def download_new_words(msg: Message):
    """Принимает список слов от админа и сохраняет их в БД."""
    lines = (msg.text or "").strip().split("\n")
    if len(lines) < 2:
        return

    try:
        category = CategoryEnum(lines[0])
    except ValueError:
        await msg.answer("❌ Неверная категория.", reply_markup=admin_kb())
        return

    objects: list[Dictionary] = []
    for line in lines[1:]:
        if "," not in line:
            continue
        eng, rus = line.split(",", 1)
        objects.append(
            Dictionary(
                category=category,
                eng_word=eng.strip(),
                rus_word=rus.strip(),
            )
        )

    if not objects:
        await msg.answer("❌ Не найдено слов для загрузки.", reply_markup=admin_kb())
        return

    with Session() as session:
        session.add_all(objects)
        session.commit()

    await msg.answer(f"✅ Загружено слов: <b>{len(objects)}</b>", reply_markup=menu_kb())


@router.callback_query(F.data == "exit_from_admin_panel")
@answer_callback
async def exit_admin_panel(callback: CallbackQuery):
    """Выход из админки обратно в обычное меню."""
    await callback.message.answer(menu_text(callback.from_user.full_name), reply_markup=menu_kb())