from functools import wraps

from aiogram.types import CallbackQuery, Message

from app.game import Game
from app.keyboards.game_kb import game_kb
from app.keyboards.menu_kb import menu_kb


def menu_text(name: str) -> str:
    """Текст приветствия/меню (используется при /start и выходе из игры)."""
    return (
        f"Добро пожаловать, <strong>{name}</strong>!\n"
        "Если хочешь потренироваться в знании английских слов, выбери раздел из команд ниже."
    )


def to_translate_text(for_translate: str) -> str:
    """Формирует сообщение со словом, которое нужно перевести."""
    return "Переведи слово:\n\n" f"📘 <b>{for_translate}</b>"


def answer_callback(func):
    """Декоратор: сразу закрывает 'часики' у callback-кнопок."""
    @wraps(func)
    async def wrap(callback: CallbackQuery, *args, **kwargs):
        await callback.answer()
        return await func(callback, *args, **kwargs)
    return wrap


async def _send_text(answer: CallbackQuery | Message, text: str, *, reply_markup=None) -> None:
    """Единая отправка сообщения для Message и CallbackQuery."""
    if isinstance(answer, Message):
        await answer.answer(text, reply_markup=reply_markup)
    else:
        await answer.message.answer(text, reply_markup=reply_markup)


async def _ensure_word_exists(answer: CallbackQuery | Message, game: Game) -> bool:
    """
    Проверяет, что игра начата и есть текущее слово.
    Если слов нет/игры нет — сообщает пользователю и возвращает False.
    """
    if not game:
        await _send_text(answer, "Сначала выбери категорию из меню 🙂", reply_markup=menu_kb())
        return False

    if not game.current_word_eng or not game.current_word_rus:
        word = game.random_word()
        if not word:
            await _send_text(answer, "Слова в этой категории закончились 😅 Выбери другую.", reply_markup=menu_kb())
            return False

    return True


async def new_or_current_word(answer: CallbackQuery | Message, game: Game) -> None:
    """Показывает текущее (или новое) слово и клавиатуру игры."""
    ok = await _ensure_word_exists(answer, game)
    if not ok:
        return
    await _send_text(answer, to_translate_text(game.current_word_eng), reply_markup=game_kb())


async def action_after_choice_category(callback: CallbackQuery, game: Game, data: str) -> None:
    """Обработчик выбора категории: загружает слова и показывает первое слово."""
    game.fill_in_list_by_category(data)
    word = game.random_word()

    if not word:
        await callback.message.answer("В этой категории пока нет слов. Выбери другую.", reply_markup=menu_kb())
        return

    await callback.message.answer(to_translate_text(word), reply_markup=game_kb())


async def action_after_choice_next_word(callback: CallbackQuery, game: Game) -> None:
    """Кнопка 'Следующее слово': берём новое слово из пула."""
    word = game.random_word()
    if not word:
        await callback.message.answer("Слова закончились 😅 Выбери другую категорию.", reply_markup=menu_kb())
        return
    await callback.message.answer(to_translate_text(word), reply_markup=game_kb())


async def action_after_choice_show_result(callback: CallbackQuery, game: Game) -> None:
    """Показывает текущий результат (баллы) и текущее слово."""
    if not game:
        await callback.message.answer("Сначала выбери категорию.", reply_markup=menu_kb())
        return

    if not game.current_word_eng:
        game.random_word()

    text_msg = (
        f"Ваш результат: <b>{game.counter_win}</b> баллов\n\n"
        f"Слово к переводу:\n"
        f"📘 <b>{game.current_word_eng or '—'}</b>"
    )
    await callback.message.answer(text_msg, reply_markup=game_kb())


async def action_after_choice_exit(callback: CallbackQuery, game_session: dict[int, Game]) -> None:
    """Выход из игры: очищает сессию пользователя и возвращает меню."""
    game_session.pop(callback.from_user.id, None)
    await callback.message.answer(menu_text(callback.from_user.full_name), reply_markup=menu_kb())


async def action_after_choice_correct_answer(callback: CallbackQuery, game: Game) -> None:
    """Показывает правильный ответ и переключает на следующее слово."""
    ok = await _ensure_word_exists(callback, game)
    if not ok:
        return

    text_msg = f"✅ Правильный ответ: <b>{game.current_word_rus}</b>\n\n"

    next_word = game.random_word()
    if not next_word:
        text_msg += "Слова закончились 😅 Выбери другую категорию."
        await callback.message.answer(text_msg, reply_markup=menu_kb())
        return

    text_msg += to_translate_text(next_word)
    await callback.message.answer(text_msg, reply_markup=game_kb())


async def action_after_user_answer(answer: CallbackQuery | Message, game: Game | None, data: str) -> None:
    """
    Обработка текстового ответа пользователя.
    При верном ответе увеличиваем счёт и показываем новое слово.
    При неверном — просим попробовать ещё раз (слово не меняем).
    """
    if not game:
        await _send_text(answer, "Сначала выбери категорию из меню 🙂", reply_markup=menu_kb())
        return

    ok = await _ensure_word_exists(answer, game)
    if not ok:
        return

    user_text = (data or "").strip().lower()
    correct = (game.current_word_rus or "").strip().lower()

    if user_text == correct:
        game.mark_win()
        await _send_text(answer, "✅ <b>Верно!</b>")
        game.random_word()
        await new_or_current_word(answer, game)
        return

    await _send_text(answer, "❌ <b>Неверно.</b> Попробуй ещё раз.")
    await new_or_current_word(answer, game)