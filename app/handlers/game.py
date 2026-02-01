from aiogram import Router
from aiogram.types import CallbackQuery, Message

from app.game import Game
from app.handlers.actions import (
    answer_callback,
    action_after_choice_category,
    action_after_choice_next_word,
    action_after_choice_show_result,
    action_after_choice_exit,
    action_after_choice_correct_answer,
    action_after_user_answer,
)

router = Router()
game_sessions: dict[int, Game] = {}


@router.callback_query()
@answer_callback
async def game_handler(callback: CallbackQuery):
    """Обрабатывает все callback-кнопки игры."""
    user_id = callback.from_user.id
    game = game_sessions.setdefault(user_id, Game(game_start=True))

    data = callback.data or ""

    match data:
        case _ if data.startswith("category_"):
            await action_after_choice_category(callback, game, data)
        case "next_word":
            await action_after_choice_next_word(callback, game)
        case "correct_answer":
            await action_after_choice_correct_answer(callback, game)
        case "show_result":
            await action_after_choice_show_result(callback, game)
        case "exit":
            await action_after_choice_exit(callback, game_sessions)
        case _:
            return


@router.message()
async def user_answer_handler(msg: Message):
    """Принимает текстовый ответ пользователя во время игры."""
    user_id = msg.from_user.id
    game = game_sessions.get(user_id)
    await action_after_user_answer(msg, game, msg.text or "")