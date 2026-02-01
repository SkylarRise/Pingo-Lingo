import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from decouple import config

from app.handlers.menu import router as menu_handler
from app.handlers.game import router as game_handler
from app.handlers.admin_panel import router as admin_panel_handler


async def main() -> None:
    """Точка входа: инициализация бота и запуск polling."""
    bot = Bot(
        token=config("TOKEN"),
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    dp = Dispatcher()
    dp.include_router(menu_handler)
    dp.include_router(game_handler)
    dp.include_router(admin_panel_handler)

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    """Запуск приложения."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    asyncio.run(main())